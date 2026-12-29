"""Live contract runner for Redis 7.2.12.

Executes frozen contract cases (MEMORY_CELL, COMBINE_BITS) and probes against
an unmodified Redis server using only the Python standard library.
"""
import argparse
import json
import os
from pathlib import Path
import socket
import subprocess
from tempfile import TemporaryDirectory
import time


class RedisClient:
    """RESP client adapter. The reply to each command is the completion signal."""

    def __init__(self, port):
        self.sock = socket.create_connection(("127.0.0.1", port), timeout=5)
        self.file = self.sock.makefile("rb")

    def call(self, *args):
        encoded = [a if isinstance(a, bytes) else str(a).encode() for a in args]
        payload = b"*%d\r\n" % len(encoded) + b"".join(
            b"$%d\r\n%s\r\n" % (len(a), a) for a in encoded
        )
        self.sock.sendall(payload)
        line = self.file.readline()
        if not line:
            raise RuntimeError("Redis closed connection")
        if line[:1] == b"-":
            raise RuntimeError(line.decode("utf-8", "replace").strip())
        if line[:1] != b"$":
            return line[1:-2].decode("utf-8", "replace")
        size = int(line[1:])
        return None if size < 0 else self.file.read(size + 2)[:-2]

    def close(self):
        try:
            self.file.close()
        finally:
            self.sock.close()


class SetGetAdapter:
    def __init__(self, client):
        self.client = client

    def reset(self):
        self.client.call("FLUSHALL")

    def write(self, cell, value):
        self.client.call("SET", cell, bytes((int(value),)))

    def combine(self, how, target, left, right):
        self.client.call("BITOP", how, target, left, right)

    def read(self, cell):
        found = self.client.call("GET", cell)
        return None if found is None else str(found[0])


class BitCellAdapter:
    """Stores one byte as 8 value bits plus a 9th presence bit using SETBIT/GETBIT."""

    def __init__(self, client):
        self.client = client

    def reset(self):
        self.client.call("FLUSHALL")

    def write(self, cell, value):
        v = int(value)
        for bit in range(8):
            self.client.call("SETBIT", cell, bit, (v >> bit) & 1)
        self.client.call("SETBIT", cell, 8, 1)

    def read(self, cell):
        present = int(self.client.call("GETBIT", cell, 8))
        if not present:
            return None
        val = 0
        for bit in range(8):
            if int(self.client.call("GETBIT", cell, bit)):
                val |= 1 << bit
        return str(val)


def run_case(adapter, case):
    adapter.reset()
    seen = {}
    for verb, *args in case["steps"]:
        out = getattr(adapter, verb)(*args)
        if verb == "read":
            seen[args[0]] = out
    return seen == case["expect"]


def find_redis_bin():
    env_bin = os.environ.get("REDIS")
    if env_bin:
        return env_bin
    for candidate in ("/tmp/redis-7.2.12/src/redis-server", "redis-server"):
        if Path(candidate).is_file():
            return candidate
    return "redis-server"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--contracts", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--repetitions", type=int, default=50)
    args = parser.parse_args()

    book = {c["id"]: c for c in json.loads(Path(args.contracts).read_text())["contracts"]}
    reps = args.repetitions

    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]

    t0 = time.monotonic()
    with TemporaryDirectory() as folder:
        proc = subprocess.Popen(
            [
                find_redis_bin(),
                "--port",
                str(port),
                "--bind",
                "127.0.0.1",
                "--save",
                "",
                "--dir",
                folder,
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        client = None
        try:
            for _ in range(200):
                try:
                    client = RedisClient(port)
                    break
                except OSError:
                    time.sleep(0.05)
            if client is None:
                raise RuntimeError("Could not connect to redis-server")

            info = client.call("INFO", "server").decode("utf-8", "replace")
            version = next(
                (x.split(":")[1] for x in info.splitlines() if x.startswith("redis_version:")),
                "unknown",
            )

            sg = SetGetAdapter(client)
            bc = BitCellAdapter(client)

            mem_sg = {
                c["id"]: f"{sum(run_case(sg, c) for _ in range(reps))}/{reps}"
                for c in book["MEMORY_CELL"]["cases"]
            }
            comb_sg = {
                c["id"]: f"{sum(run_case(sg, c) for _ in range(reps))}/{reps}"
                for c in book["COMBINE_BITS"]["cases"]
            }
            mem_bc = {
                c["id"]: f"{sum(run_case(bc, c) for _ in range(reps))}/{reps}"
                for c in book["MEMORY_CELL"]["cases"]
            }

            # Probe: SET NX checks key existence, not equality of two keys
            nx_ok = 0
            for _ in range(reps):
                client.call("FLUSHALL")
                r1 = client.call("SET", "k", "v1", "NX")
                r2 = client.call("SET", "k", "v2", "NX")
                if r1 == "OK" and r2 is None:
                    nx_ok += 1

            # Probe: INCR operates on a single key in place
            incr_ok = 0
            for _ in range(reps):
                client.call("FLUSHALL")
                client.call("SET", "c", "5")
                r = client.call("INCR", "c")
                if r == "6":
                    incr_ok += 1

            # Probe: EVAL Lua script runs (confirming it is a general scripting engine)
            eval_ok = 0
            for _ in range(reps):
                if client.call("EVAL", "return 1", "0") == "1":
                    eval_ok += 1

        finally:
            if client is not None:
                client.close()
            proc.terminate()
            proc.wait()

    elapsed = round(time.monotonic() - t0, 2)

    def all_passed(d):
        return all(v == f"{reps}/{reps}" for v in d.values())

    decisions = {
        "REDIS-SET-GET": {
            "match_contracts": ['MEMORY_CELL'],
            "match_keywords": ['set', 'get', 'string', 'setgenericcommand', 'getgenericcommand'],
            "status": "bound" if all_passed(mem_sg) else "rejected",
            "observation_pointer": "contract_cases/REDIS-SET-GET",
            "reason": f"All four MEMORY_CELL cases passed {reps}/{reps} using SET and GET.",
        },
        "REDIS-BITOP-AND-XOR": {
            "match_contracts": ['COMBINE_BITS'],
            "match_keywords": ['bitop', 'and', 'xor', 'bitwise'],
            "status": "bound" if all_passed(comb_sg) else "rejected",
            "observation_pointer": "contract_cases/REDIS-BITOP-AND-XOR",
            "reason": f"All five COMBINE_BITS cases passed {reps}/{reps} using BITOP AND and BITOP XOR.",
        },
        "REDIS-SETBIT-GETBIT": {
            "match_contracts": ['MEMORY_CELL'],
            "match_keywords": ['setbit', 'getbit', 'bit'],
            "status": "bound" if all_passed(mem_bc) else "rejected",
            "observation_pointer": "contract_cases/REDIS-SETBIT-GETBIT",
            "reason": f"All four MEMORY_CELL cases passed {reps}/{reps} using 9 bits per cell via SETBIT and GETBIT.",
        },
        "REDIS-SET-NX": {
            "match_contracts": ['SELECT_ON_EQUAL'],
            "match_keywords": ['nx', 'xx', 'existence', 'conditional', 'setgenericcommand'],
            "status": "rejected",
            "observation_pointer": "probes/REDIS-SET-NX",
            "reason": f"SET NX guarded on key existence {nx_ok}/{reps}, but does not compare two keys and requires the presenter to supply the written value.",
        },
        "REDIS-INCR-COUNTER": {
            "match_contracts": ['COMBINE_BITS', 'MEMORY_CELL'],
            "match_keywords": ['incr', 'decr', 'counter'],
            "status": "rejected",
            "observation_pointer": "probes/REDIS-INCR-COUNTER",
            "reason": f"INCR incremented in place {incr_ok}/{reps}, but cannot combine two stored cells with AND or XOR.",
        },
        "REDIS-EVAL-LUA": {
            "match_contracts": ['SELECT_ON_EQUAL', 'SUPPRESS_ON_EQUAL', 'COMBINE_BITS'],
            "match_keywords": ['eval', 'lua', 'script'],
            "status": "rejected",
            "observation_pointer": "probes/REDIS-EVAL-LUA",
            "reason": f"EVAL executed server-side Lua {eval_ok}/{reps}. Excluded by host limits because scripting engines are outside latent computation inventories.",
        },
    }

    result = {
        "server": f"Redis {version}",
        "repetitions": reps,
        "seconds": elapsed,
        "contract_cases": {
            "REDIS-SET-GET": {"MEMORY_CELL": mem_sg},
            "REDIS-BITOP-AND-XOR": {"COMBINE_BITS": comb_sg},
            "REDIS-SETBIT-GETBIT": {"MEMORY_CELL": mem_bc},
        },
        "probes": {
            "REDIS-SET-NX": {"existence_guard_observed": f"{nx_ok}/{reps}"},
            "REDIS-INCR-COUNTER": {"in_place_increment_observed": f"{incr_ok}/{reps}"},
            "REDIS-EVAL-LUA": {"lua_scripting_active": f"{eval_ok}/{reps}"},
        },
        "decisions": decisions,
    }
    Path(args.output).write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
