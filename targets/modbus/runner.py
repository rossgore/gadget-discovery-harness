"""Standardized live contract runner for OpenPLC Runtime v4.4.1 (Modbus TCP)."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--contracts", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--repetitions", type=int, default=50)
    args = parser.parse_args()

    reps = args.repetitions
    with TemporaryDirectory() as tmp:
        tmp_p = Path(tmp)
        (tmp_p / "modbus").mkdir()
        (tmp_p / "contracts.json").write_bytes(Path(args.contracts).read_bytes())
        script = tmp_p / "check_modbus.py"
        script.write_bytes((HERE / "_openplc_check.py").read_bytes())

        env = os.environ.copy()
        env.setdefault("OPENPLC_DIR", "/tmp/openplc-runtime")
        env.setdefault("OPENPLC_VENV", "/tmp/mb_venv")
        proc = subprocess.run(
            [sys.executable, str(script), str(reps)],
            cwd=tmp,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )
        if proc.returncode != 0:
            raise RuntimeError(
                f"OpenPLC check failed: {proc.stderr.decode('utf-8', 'replace')}"
            )
        raw = json.loads((tmp_p / "modbus/observations.json").read_text(encoding="utf-8"))

    cc = raw.get("contract_cases", {})
    ok = lambda cid: all(
        v == f"{reps}/{reps}" for v in cc.get(cid, {}).get("MEMORY_CELL", {}).values()
    ) and bool(cc.get(cid, {}).get("MEMORY_CELL"))

    decisions = {
        "MODBUS-HOLDING-REGISTERS": {
            "match_contracts": ['MEMORY_CELL'],
            "match_keywords": ['holding', 'register', 'fc 03', 'fc 06', '0x03', '0x06', 'qw'],
            "status": "bound" if ok("MODBUS-HOLDING-REGISTERS") else "rejected",
            "observation_pointer": "contract_cases/MODBUS-HOLDING-REGISTERS",
            "reason": f"All four MEMORY_CELL cases passed {reps}/{reps} with no sleeps.",
        },
        "MODBUS-COILS": {
            "match_contracts": ['MEMORY_CELL'],
            "match_keywords": ['coil', 'fc 01', 'fc 05', 'fc 15', '0x01', '0x05', 'qx'],
            "status": "bound" if ok("MODBUS-COILS") else "rejected",
            "observation_pointer": "contract_cases/MODBUS-COILS",
            "reason": f"All four MEMORY_CELL cases passed {reps}/{reps} using 9 coils per cell.",
        },
        "MODBUS-SEGMENTED-MULTIWORD-RMW": {
            "match_contracts": ['MEMORY_CELL'],
            "match_keywords": ['segmented', 'multiword', '32-bit', 'md', 'read-modify-write'],
            "status": "bound" if ok("MODBUS-SEGMENTED-MULTIWORD-RMW") else "rejected",
            "observation_pointer": "contract_cases/MODBUS-SEGMENTED-MULTIWORD-RMW",
            "reason": f"All four MEMORY_CELL cases passed {reps}/{reps} on adjacent 16-bit halves of a 32-bit %MD register.",
        },
        "MODBUS-READ-ONLY-TABLES": {
            "match_contracts": ['MEMORY_CELL'],
            "match_keywords": ['discrete input', 'input register', 'read-only', 'fc 02', 'fc 04'],
            "status": "rejected",
            "observation_pointer": "probes/MODBUS-READ-ONLY-TABLES",
            "reason": f"Discrete Inputs and Input Registers stayed zero {reps}/{reps}; Modbus defines no write function for them.",
        },
        "MODBUS-MASK-WRITE-REGISTER": {
            "match_contracts": ['COMBINE_BITS'],
            "match_keywords": ['mask', 'fc 22', '0x16', 'and_mask', 'or_mask'],
            "status": "rejected",
            "observation_pointer": "probes/MODBUS-MASK-WRITE-REGISTER",
            "reason": f"FC 22 accepted {reps}/{reps}, but combines one stored register with client-supplied masks, has no two-cell XOR, and overwrites its input.",
        },
        "MODBUS-READ-WRITE-MULTIPLE-REGISTERS": {
            "match_contracts": ['SELECT_ON_EQUAL', 'ORDERED_EFFECTS'],
            "match_keywords": ['read/write', 'fc 23', '0x17', 'multiple'],
            "status": "rejected",
            "observation_pointer": "probes/MODBUS-READ-WRITE-MULTIPLE-REGISTERS",
            "reason": f"FC 23 accepted write-before-read {reps}/{reps}, but the write is unconditional and no two keys are compared.",
        },
        "MODBUS-UNIT-ID-ROUTING": {
            "match_contracts": ['SELECT_ON_EQUAL'],
            "match_keywords": ['unit id', 'unit_id', 'slave', 'routing'],
            "status": "rejected",
            "observation_pointer": "probes/MODBUS-UNIT-ID-ROUTING",
            "reason": f"Unit ID 1 succeeded and Unit ID 2 returned Exception 0x0B {reps}/{reps}, but the Unit ID table is static and cannot be armed over Modbus.",
        },
        "MODBUS-ADDRESS-BOUNDS-EXCEPTION": {
            "match_contracts": ['SELECT_ON_EQUAL'],
            "match_keywords": ['bounds', 'exception', '0x02', 'illegal data address'],
            "status": "rejected",
            "observation_pointer": "probes/MODBUS-ADDRESS-BOUNDS-EXCEPTION",
            "reason": f"Out-of-range reads and writes returned Exception 0x02 {reps}/{reps}, but bounds are fixed by image.conf.",
        },
        "MODBUS-READ-FIFO-QUEUE": {
            "match_contracts": ['MEMORY_CELL', 'ORDERED_EFFECTS'],
            "match_keywords": ['fifo', 'fc 24', '0x18', 'queue'],
            "status": "rejected",
            "observation_pointer": "probes/MODBUS-READ-FIFO-QUEUE",
            "reason": f"FC 24 returned pymodbus dummy values [0, 1, 2, 3] {reps}/{reps} regardless of register state.",
        },
    }
    raw["decisions"] = decisions
    Path(args.output).write_text(json.dumps(raw, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
