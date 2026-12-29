# Cross-domain automated discovery summary

Every target ran against the same frozen `contracts.json` and `entry.schema.json`.

| Target | Provider | Verified passages | Candidates | Bound | Rejected | Deferred | Predictions matched | Ground-truth match | Latent IR control flow |
|---|---|---:|---:|---:|---:|---:|---|---|---|
| MQTT (Mosquitto 2.0.22) | replay | 23 | 12 | 4 | 5 | 3 | 9/9 | 12/12 | yes |
| Redis 7.2.12 | replay | 6 | 6 | 3 | 3 | 0 | 6/6 | 6/6 | yes |
| Modbus (OpenPLC v4.4.1) | replay | 19 | 9 | 3 | 6 | 0 | 9/9 | 9/9 | no |

## Bound contracts by target

| Contract | MQTT (Mosquitto 2.0.22) | Redis 7.2.12 | Modbus (OpenPLC v4.4.1) |
|---|---|---|---|
| MEMORY_CELL | bound | bound | bound |
| SELECT_ON_EQUAL | bound | not bound | not bound |
| SUPPRESS_ON_EQUAL | bound | not bound | not bound |
| RELEASE | bound | not bound | not bound |
| COMBINE_BITS | not bound | bound | not bound |

## Audit hashes

- MQTT (Mosquitto 2.0.22): contracts SHA-256 `faa954320f232df9` (unchanged: `True`), pre-run entries SHA-256 `3f4bf516ba6ae862`, live runner seconds: `49.86`.
- Redis 7.2.12: contracts SHA-256 `faa954320f232df9` (unchanged: `True`), pre-run entries SHA-256 `99ffa9e68fb6ec7c`, live runner seconds: `0.31`.
- Modbus (OpenPLC v4.4.1): contracts SHA-256 `faa954320f232df9` (unchanged: `True`), pre-run entries SHA-256 `c1c2c5858869f9c6`, live runner seconds: `0.34`.
