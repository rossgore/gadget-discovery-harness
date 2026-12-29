# Cross-domain automated discovery summary

Every target ran against the same frozen `contracts.json` and `entry.schema.json`.

| Target | Provider | Verified passages | Candidates | Bound | Rejected | Deferred | Predictions matched | Ground-truth match | Latent IR control flow |
|---|---|---:|---:|---:|---:|---:|---|---|---|
| MQTT (Mosquitto 2.0.22) | openai | 53 | 8 | 5 | 1 | 2 | 5/6 | 4/12 | yes |
| Redis 7.2.12 | openai | 16 | 9 | 4 | 2 | 3 | 6/6 | 4/6 | yes |
| Modbus (OpenPLC v4.4.1) | openai | 36 | 10 | 2 | 4 | 4 | 3/6 | 5/9 | no |

## Bound contracts by target

| Contract | MQTT (Mosquitto 2.0.22) | Redis 7.2.12 | Modbus (OpenPLC v4.4.1) |
|---|---|---|---|
| MEMORY_CELL | bound | bound | bound |
| SELECT_ON_EQUAL | bound | not bound | not bound |
| SUPPRESS_ON_EQUAL | bound | not bound | not bound |
| RELEASE | not bound | not bound | not bound |
| COMBINE_BITS | not bound | bound | not bound |

## Audit hashes

- MQTT (Mosquitto 2.0.22): contracts SHA-256 `faa954320f232df9` (unchanged: `True`), pre-run entries SHA-256 `e475ec97f9c84357`, live runner seconds: `50.06`.
- Redis 7.2.12: contracts SHA-256 `faa954320f232df9` (unchanged: `True`), pre-run entries SHA-256 `9e1917b76225639a`, live runner seconds: `0.31`.
- Modbus (OpenPLC v4.4.1): contracts SHA-256 `faa954320f232df9` (unchanged: `True`), pre-run entries SHA-256 `e0319750e2b6999b`, live runner seconds: `0.44`.
