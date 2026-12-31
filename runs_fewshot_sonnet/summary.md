# Cross-domain automated discovery summary

Every target ran against the same frozen `contracts.json` and `entry.schema.json`.

| Target | Provider | Verified passages | Candidates | Bound | Rejected | Deferred | Predictions matched | Ground-truth match | Latent IR control flow |
|---|---|---:|---:|---:|---:|---:|---|---|---|
| MQTT (Mosquitto 2.0.22) | openai | 54 | 13 | 7 | 1 | 5 | 6/8 | 5/12 | yes |
| Redis 7.2.12 | openai | 14 | 10 | 5 | 2 | 3 | 6/7 | 5/6 | yes |
| Modbus (OpenPLC v4.4.1) | openai | 36 | 13 | 4 | 4 | 5 | 5/8 | 5/9 | no |

## Bound contracts by target

| Contract | MQTT (Mosquitto 2.0.22) | Redis 7.2.12 | Modbus (OpenPLC v4.4.1) |
|---|---|---|---|
| MEMORY_CELL | bound | bound | bound |
| SELECT_ON_EQUAL | bound | not bound | not bound |
| SUPPRESS_ON_EQUAL | bound | not bound | not bound |
| RELEASE | bound | not bound | not bound |
| COMBINE_BITS | not bound | bound | not bound |

## Audit hashes

- MQTT (Mosquitto 2.0.22): contracts SHA-256 `faa954320f232df9` (unchanged: `True`), pre-run entries SHA-256 `239c6eb6e3ec65ba`, live runner seconds: `50.17`.
- Redis 7.2.12: contracts SHA-256 `faa954320f232df9` (unchanged: `True`), pre-run entries SHA-256 `1558d424599e1940`, live runner seconds: `0.31`.
- Modbus (OpenPLC v4.4.1): contracts SHA-256 `faa954320f232df9` (unchanged: `True`), pre-run entries SHA-256 `403d4925eaea8857`, live runner seconds: `0.36`.
