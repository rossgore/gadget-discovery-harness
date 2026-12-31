# Cross-domain automated discovery summary

Every target ran against the same frozen `contracts.json` and `entry.schema.json`.

| Target | Provider | Verified passages | Candidates | Bound | Rejected | Deferred | Predictions matched | Ground-truth match | Latent IR control flow |
|---|---|---:|---:|---:|---:|---:|---|---|---|
| MQTT (Mosquitto 2.0.22) | openai | 36 | 6 | 3 | 2 | 1 | 5/5 | 5/12 | yes |
| Redis 7.2.12 | openai | 10 | 5 | 3 | 2 | 0 | 4/5 | 4/6 | yes |
| Modbus (OpenPLC v4.4.1) | openai | 23 | 6 | 1 | 3 | 2 | 2/4 | 4/9 | no |

## Bound contracts by target

| Contract | MQTT (Mosquitto 2.0.22) | Redis 7.2.12 | Modbus (OpenPLC v4.4.1) |
|---|---|---|---|
| MEMORY_CELL | bound | bound | bound |
| SELECT_ON_EQUAL | bound | not bound | not bound |
| SUPPRESS_ON_EQUAL | not bound | not bound | not bound |
| RELEASE | bound | not bound | not bound |
| COMBINE_BITS | not bound | bound | not bound |

## Audit hashes

- MQTT (Mosquitto 2.0.22): contracts SHA-256 `faa954320f232df9` (unchanged: `True`), pre-run entries SHA-256 `9c6de3c9899a6145`, live runner seconds: `50.53`.
- Redis 7.2.12: contracts SHA-256 `faa954320f232df9` (unchanged: `True`), pre-run entries SHA-256 `14db4bfd3619e2ec`, live runner seconds: `0.31`.
- Modbus (OpenPLC v4.4.1): contracts SHA-256 `faa954320f232df9` (unchanged: `True`), pre-run entries SHA-256 `9c833b072c3921cf`, live runner seconds: `0.42`.
