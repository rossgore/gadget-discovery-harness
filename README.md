# Automated Gadget Discovery Harness for Latent IR

This repository runs a five-step, cross-domain discovery workflow that finds and verifies candidate latent computation behaviors in real software targets. The core pipeline knows nothing specific to MQTT, Redis, or Modbus. Each target supplies its own documentation and source corpus, a live contract runner against the unmodified server, and a verified ground-truth inventory for evaluation.

## Workflow modules

The pipeline runs through five steps orchestrated by `harness/cli.py`.

1. **Freeze (`harness/verifier.py`).** Hashes `contracts/contracts.json` and `contracts/entry.schema.json` before any scan begins. At the end of the run, the harness checks that the contracts hash did not change.
2. **Scan (`harness/llm.py`, `harness/prompts.py`, `harness/verifier.py`).** Splits the target corpus into chunks and prompts the configured LLM provider to extract verbatim passages relevant to the frozen contracts and the eight-category taxonomy. Every returned quote is verified character-for-character against the corpus files on disk. Non-verbatim or hallucinated quotes are dropped and logged in `dropped_quotes.json` before the next step sees them.
3. **Propose (`harness/llm.py`, `harness/verifier.py`).** Prompts the LLM provider using only the verified passages, the frozen contracts, and `entry.schema.json`. Every proposed entry must start with `status: "proposed"`, `observation: null`, at least one verified passage ID, and a written pre-run prediction. The harness validates the output against `entry.schema.json` and records `prerun_entries_sha256` before any packet is sent.
4. **Test (`targets/<name>/runner.py`).** Boots the unmodified target server and runs the frozen contract cases and targeted probes across `N` repetitions (default 50), writing `observations.json`.
5. **Decide and Report (`harness/decider.py`, `harness/reporter.py`).** Applies the live observations deterministically to produce `entries.json` (`bound`, `rejected`, or `deferred`), checks prediction accuracy and ground-truth agreement, writes `run_manifest.json` and `tracker.md` for each target, and builds the cross-domain `runs/summary.md`.

## Repository layout

- `contracts/`: Frozen `contracts.json` and `entry.schema.json`.
- `harness/`: Target-agnostic pipeline modules (`cli.py`, `llm.py`, `prompts.py`, `verifier.py`, `decider.py`, `reporter.py`).
- `targets/mqtt/`: Eclipse Mosquitto 2.0.22 corpus, replay fixtures, ground truth, and live runner.
- `targets/redis/`: Redis 7.2.12 corpus, replay fixtures, ground truth, and live runner.
- `targets/modbus/`: OpenPLC Runtime v4.4.1 and `pymodbus 3.11.2` corpus, replay fixtures, ground truth, and live runner.
- `runs/`: Recorded 50-repetition run outputs and `summary.md`.
- `tests/`: Unit tests covering verbatim quote filtering, pre-run entry locking, provider parsing, deterministic decisions, and manifest audit hashes.

## Running the harness

Run the full pipeline across all three targets using the deterministic replay provider (checks verbatim quotes, schema, hash locks, and live 50-repetition servers):

```bash
python3 -m harness run --targets mqtt redis modbus --provider replay --repetitions 50
```

Run Steps 2 and 3 with a live OpenAI-compatible model (OpenAI, Ollama, vLLM, or OpenRouter):

```bash
OPENAI_API_KEY=... python3 -m harness run --targets mqtt redis modbus --provider openai --model gpt-4.1
```

Run Steps 2 and 3 with Anthropic Claude:

```bash
ANTHROPIC_API_KEY=... python3 -m harness run --targets mqtt redis modbus --provider anthropic --model claude-sonnet-4-20250514
```

Run Steps 2 and 3 with any external CLI command that reads prompt JSON on stdin and writes JSON on stdout:

```bash
python3 -m harness run --targets redis --provider command --llm-cmd "your-cli-tool"
```

Environment variables for live target binaries when they are not on `PATH`:

- `MOSQUITTO`: Path to the `mosquitto` binary.
- `REDIS`: Path to the `redis-server` binary.
- `OPENPLC_DIR` and `OPENPLC_VENV`: Paths to the built OpenPLC Runtime v4 checkout and Python virtual environment with `pymodbus`.

Run the unit test suite:

```bash
python3 -m unittest discover -s tests -v
```
