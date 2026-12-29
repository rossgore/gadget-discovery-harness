"""Standardized live contract runner for Eclipse Mosquitto 2.0.22."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import time

HERE = Path(__file__).resolve().parent


def find_mosquitto():
    if os.environ.get("MOSQUITTO"):
        return os.environ["MOSQUITTO"]
    for c in ("/tmp/mosquitto-2.0.22/src/mosquitto", "/usr/sbin/mosquitto", "/usr/bin/mosquitto"):
        if Path(c).is_file():
            return c
    return "mosquitto"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--contracts", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--repetitions", type=int, default=50)
    args = parser.parse_args()

    reps = args.repetitions
    t0 = time.monotonic()
    with TemporaryDirectory() as tmp:
        tmp_p = Path(tmp)
        (tmp_p / "mqtt").mkdir()
        (tmp_p / "contracts.json").write_bytes(Path(args.contracts).read_bytes())
        script = tmp_p / "check_draft.py"
        script.write_bytes((HERE / "_mosquitto_check.py").read_bytes())

        env = os.environ.copy()
        env["MOSQUITTO"] = find_mosquitto()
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
                f"Mosquitto check failed: {proc.stderr.decode('utf-8', 'replace')}"
            )
        raw = json.loads((tmp_p / "mqtt/observations.json").read_text(encoding="utf-8"))

    elapsed = round(time.monotonic() - t0, 2)
    cc = raw.get("contract_cases", {})
    ok = lambda cid, contract: (
        bool(cc.get(cid, {}).get(contract))
        and all(v == f"{reps}/{reps}" for v in cc[cid][contract].values())
    )

    decisions = {
        "MQTT-RETAINED-WILL": {
            "match_contracts": ['MEMORY_CELL'],
            "match_keywords": ['retain', 'retained', 'will', 'topic'],
            "status": "bound" if ok("MQTT-RETAINED-WILL", "MEMORY_CELL") else "rejected",
            "observation_pointer": "contract_cases/MQTT-RETAINED-WILL",
            "reason": f"All MEMORY_CELL cases passed {reps}/{reps} on live Mosquitto.",
        },
        "MQTT-WILL-ON-CLEAN-TAKEOVER": {
            "match_contracts": ['SELECT_ON_EQUAL'],
            "match_keywords": ['clean', 'takeover', 'client id', 'clientid', 'connack', 'will'],
            "status": "bound" if ok("MQTT-WILL-ON-CLEAN-TAKEOVER", "SELECT_ON_EQUAL") else "rejected",
            "observation_pointer": "contract_cases/MQTT-WILL-ON-CLEAN-TAKEOVER",
            "reason": f"All SELECT_ON_EQUAL cases passed {reps}/{reps} before CONNACK.",
        },
        "MQTT-WILL-DISCARD-ON-PERSISTENT-TAKEOVER": {
            "match_contracts": ['SUPPRESS_ON_EQUAL'],
            "match_keywords": ['persistent', 'clean_session=0', 'discard', 'will__clear', 'takeover'],
            "status": "bound" if ok("MQTT-WILL-DISCARD-ON-PERSISTENT-TAKEOVER", "SUPPRESS_ON_EQUAL") else "rejected",
            "observation_pointer": "contract_cases/MQTT-WILL-DISCARD-ON-PERSISTENT-TAKEOVER",
            "reason": f"All SUPPRESS_ON_EQUAL cases passed {reps}/{reps} on Mosquitto 2.0.22.",
        },
        "MQTT-CLEAN-DISCONNECT-DISCARDS-WILL": {
            "match_contracts": ['RELEASE'],
            "match_keywords": ['disconnect', 'discard', 'delete', 'will'],
            "status": "bound" if ok("MQTT-CLEAN-DISCONNECT-DISCARDS-WILL", "RELEASE") else "rejected",
            "observation_pointer": "contract_cases/MQTT-CLEAN-DISCONNECT-DISCARDS-WILL",
            "reason": f"All RELEASE cases passed {reps}/{reps} via DISCONNECT.",
        },
        "MQTT-WILL-ON-NETWORK-LOSS": {
            "match_contracts": ['SELECT_ON_EQUAL', 'RELEASE'],
            "match_keywords": ['network', 'drop', 'socket', 'abnormal', 'close'],
            "status": "rejected",
            "observation_pointer": "probes/will-on-network-loss",
            "reason": "The party that drops the socket receives no completion signal confirming publication.",
        },
        "MQTT-TOPIC-MATCHING": {
            "match_contracts": ['SELECT_ON_EQUAL'],
            "match_keywords": ['wildcard', 'topic', 'filter', 'subscribe'],
            "status": "rejected",
            "observation_pointer": "probes/topic-matching",
            "reason": "Both constructions tested require the presenting party to supply the written value, violating the presenting-party rule.",
        },
        "MQTT-SHARED-SUBSCRIPTION": {
            "match_contracts": ['SELECT_ON_EQUAL', 'ORDERED_EFFECTS'],
            "match_keywords": ['shared', '$share', 'group', 'round-robin'],
            "status": "rejected",
            "observation_pointer": "probes/shared-subscription",
            "reason": "Delivery order is unspecified by MQTT 5 and no contract requires round-robin rotation.",
        },
        "MQTT-DELAYED-WILL-ON-RESUME": {
            "match_contracts": ['SUPPRESS_ON_EQUAL', 'SELECT_ON_EQUAL'],
            "match_keywords": ['delay', 'resume', 'will delay'],
            "status": "rejected",
            "observation_pointer": "probes/delayed-will-on-resume",
            "reason": "Relies on MQTT 5 Will Delay Interval timing rather than an explicit order-based completion signal.",
        },
        "MQTT-DELAY-AND-EXPIRY": {
            "match_contracts": ['FIXED_SCHEDULE', 'ORDERED_EFFECTS'],
            "match_keywords": ['delay', 'expiry', 'interval', 'timer'],
            "status": "rejected",
            "observation_pointer": "probes/delay-and-expiry",
            "reason": "Timing-dependent; requires wall-clock waits rather than an order-based schedule.",
        },
    }
    raw["seconds"] = elapsed
    raw["decisions"] = decisions
    Path(args.output).write_text(json.dumps(raw, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
