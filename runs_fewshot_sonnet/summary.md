# Cross-domain automated discovery summary

Every target ran against the same frozen `contracts.json` and `entry.schema.json`.

| Target | Provider | Verified passages | Candidates | Bound | Rejected | Deferred | Predictions matched | Ground-truth match | Latent IR control flow |
|---|---|---:|---:|---:|---:|---:|---|---|---|
| MQTT (Mosquitto 2.0.22) | openai | 56 | 10 | 8 | 0 | 2 | 1/8 | 4/12 | yes |
| Redis 7.2.12 | openai | 16 | 12 | 6 | 3 | 3 | 6/8 | 5/6 | yes |
| Modbus (OpenPLC v4.4.1) | openai | 37 | 14 | 3 | 7 | 4 | 7/10 | 5/9 | no |

## Bound contracts by target

| Contract | MQTT (Mosquitto 2.0.22) | Redis 7.2.12 | Modbus (OpenPLC v4.4.1) |
|---|---|---|---|
| MEMORY_CELL | bound | bound | bound |
| SELECT_ON_EQUAL | bound | not bound | not bound |
| SUPPRESS_ON_EQUAL | bound | not bound | not bound |
| RELEASE | bound | not bound | not bound |
| COMBINE_BITS | not bound | bound | not bound |

## Audit hashes

- MQTT (Mosquitto 2.0.22): contracts SHA-256 `faa954320f232df9` (unchanged: `True`), pre-run entries SHA-256 `aa94e18663bc1d7b`, live runner seconds: `50.31`.
- Redis 7.2.12: contracts SHA-256 `faa954320f232df9` (unchanged: `True`), pre-run entries SHA-256 `781b5f58f1afef87`, live runner seconds: `0.31`.
- Modbus (OpenPLC v4.4.1): contracts SHA-256 `faa954320f232df9` (unchanged: `True`), pre-run entries SHA-256 `1cc8d615ba107c26`, live runner seconds: `0.37`.
