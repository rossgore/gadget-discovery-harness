"""Command-line orchestrator for the 5-step cross-domain gadget discovery pipeline.

Steps:
  1. Freeze:  Hash contracts.json and entry.schema.json.
  2. Scan:    Chunk target corpus, query LLM provider, verify every quote verbatim.
  3. Propose: Query LLM provider on verified passages only, validate schema, lock pre-run hash.
  4. Test:    Run live target contract runner against the real unmodified server.
  5. Decide:  Apply observations deterministically, verify contracts unchanged, write tracker & summary.
"""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import subprocess
import sys

from .decider import decide_entries, evaluate_against_ground_truth
from .llm import make_provider
from .prompts import (
    PROPOSE_SYSTEM_PROMPT,
    SCAN_SYSTEM_PROMPT,
    build_propose_user_prompt,
    build_scan_user_prompt,
)
from .reporter import render_cross_domain_summary, render_tracker
from .verifier import load_corpus_files, sha256_file, sha256_text, validate_entries, verify_passages

ROOT = Path(__file__).resolve().parent.parent


def _chunk_text(text, max_chars=8000):
    if len(text) <= max_chars:
        return [text]
    chunks = []
    start = 0
    while start < len(text):
        end = min(len(text), start + max_chars)
        if end < len(text):
            nl = text.rfind("\n", start, end)
            if nl > start + max_chars // 2:
                end = nl + 1
        chunks.append(text[start:end])
        start = end
    return chunks


def _load_target(root, target_name):
    tdir = root / "targets" / target_name
    cfg_path = tdir / "target.json"
    if not cfg_path.is_file():
        raise FileNotFoundError(f"Unknown target {target_name!r}: missing {cfg_path}")
    return tdir, json.loads(cfg_path.read_text(encoding="utf-8"))


def step_scan(root, target_name, out_dir, provider):
    tdir, cfg = _load_target(root, target_name)
    contracts = json.loads((root / "contracts/contracts.json").read_text(encoding="utf-8"))
    corpus_docs = load_corpus_files(tdir, cfg)

    raw_passages = []
    if provider.name == "replay":
        resp = provider.complete_json("scan", SCAN_SYSTEM_PROMPT, "", metadata={"target": target_name})
        raw_passages.extend(resp.get("passages", []))
    else:
        for doc in corpus_docs:
            chunks = _chunk_text(doc["content"])
            for idx, chunk in enumerate(chunks, start=1):
                cmeta = {
                    "source": doc["source"],
                    "url": doc["url"],
                    "file": doc["file"],
                    "chunk_index": idx,
                    "chunk_total": len(chunks),
                }
                user_prompt = build_scan_user_prompt(cfg["target"], contracts, cmeta, chunk)
                resp = provider.complete_json("scan", SCAN_SYSTEM_PROMPT, user_prompt, metadata=cmeta)
                raw_passages.extend(resp.get("passages", []))

    verified, dropped = verify_passages(raw_passages, corpus_docs)
    deduped = []
    seen_quotes = set()
    for p in verified:
        qkey = p.get("quote", "").strip()
        if qkey in seen_quotes:
            continue
        seen_quotes.add(qkey)
        p["id"] = f"P{len(deduped) + 1:02d}"
        deduped.append(p)
    verified = deduped

    passages_obj = {
        "format": "gadget-passages/0.1-draft",
        "target": f"{cfg['target']['name']} {cfg['target']['version']}",
        "provider": provider.name,
        "corpus_files": [
            {"file": d["file"], "source": d["source"], "sha256": d["sha256"]} for d in corpus_docs
        ],
        "passages": verified,
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "passages.json").write_text(
        json.dumps(passages_obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (out_dir / "dropped_quotes.json").write_text(
        json.dumps({"dropped": dropped}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    return passages_obj, dropped


def _load_leave_one_out_examples(root, held_out_target, all_targets=("mqtt", "redis", "modbus")):
    examples = []
    sources = []
    for other in all_targets:
        if other == held_out_target:
            continue
        tdir = root / "targets" / other
        propose_path = tdir / "replay" / "propose.json"
        gt_path = tdir / "ground_truth.json"
        if not propose_path.is_file() or not gt_path.is_file():
            continue
        propose_obj = json.loads(propose_path.read_text(encoding="utf-8"))
        gt_obj = json.loads(gt_path.read_text(encoding="utf-8"))
        expected = gt_obj.get("expected_status", {})
        annotated = []
        for entry in propose_obj.get("entries", []):
            item = {
                "id": entry["id"],
                "contract": entry["contract"],
                "construction": entry["construction"],
                "authority": entry["authority"],
                "prediction": entry["prediction"],
                "completion_signal": entry["completion_signal"],
                "limits": entry["limits"],
                "taxonomy": entry["taxonomy"],
                "ground_truth_final_status": expected.get(entry["id"], "unknown"),
            }
            annotated.append(item)
        examples.append({"source_target": other, "entries": annotated})
        sources.append(other)
    return examples, sources


def step_propose(root, target_name, out_dir, provider, few_shot_examples=None):
    _, cfg = _load_target(root, target_name)
    contracts = json.loads((root / "contracts/contracts.json").read_text(encoding="utf-8"))
    schema_path = root / "contracts/entry.schema.json"
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    passages_obj = json.loads((out_dir / "passages.json").read_text(encoding="utf-8"))
    verified_ids = {p["id"] for p in passages_obj.get("passages", [])}

    user_prompt = build_propose_user_prompt(
        cfg["target"], contracts, schema, passages_obj, few_shot_examples=few_shot_examples
    )
    entries_obj = provider.complete_json(
        "propose", PROPOSE_SYSTEM_PROMPT, user_prompt, metadata={"target": target_name}
    )
    validate_entries(entries_obj, schema_path, verified_passage_ids=verified_ids, require_prerun=True)

    text = json.dumps(entries_obj, indent=2, ensure_ascii=False) + "\n"
    (out_dir / "entries.prerun.json").write_text(text, encoding="utf-8")
    return entries_obj, sha256_text(text)


def step_test(root, target_name, out_dir, repetitions):
    tdir, _ = _load_target(root, target_name)
    runner = tdir / "runner.py"
    obs_path = out_dir / "observations.json"
    cmd = [
        sys.executable,
        str(runner),
        "--contracts",
        str(root / "contracts/contracts.json"),
        "--output",
        str(obs_path),
        "--repetitions",
        str(repetitions),
    ]
    proc = subprocess.run(cmd, env=os.environ.copy(), stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
    if proc.returncode != 0:
        raise RuntimeError(
            f"Live runner failed for {target_name} (exit {proc.returncode}):\n"
            f"STDOUT:\n{proc.stdout.decode('utf-8', 'replace')}\n"
            f"STDERR:\n{proc.stderr.decode('utf-8', 'replace')}"
        )
    return json.loads(obs_path.read_text(encoding="utf-8"))


def step_decide(
    root,
    target_name,
    out_dir,
    contracts_sha_before,
    prerun_sha,
    provider_name,
    dropped_count,
    few_shot_mode="none",
    few_shot_sources=None,
):
    tdir, cfg = _load_target(root, target_name)
    schema_path = root / "contracts/entry.schema.json"
    contracts_sha_after = sha256_file(root / "contracts/contracts.json")
    if contracts_sha_after != contracts_sha_before:
        raise RuntimeError("contracts.json changed during the discovery run.")

    passages_obj = json.loads((out_dir / "passages.json").read_text(encoding="utf-8"))
    prerun_obj = json.loads((out_dir / "entries.prerun.json").read_text(encoding="utf-8"))
    observations_obj = json.loads((out_dir / "observations.json").read_text(encoding="utf-8"))

    decided_obj, decision_stats = decide_entries(prerun_obj, observations_obj)
    matched_probes = decided_obj.pop("_matched_probes", {})
    verified_ids = {p["id"] for p in passages_obj.get("passages", [])}
    validate_entries(decided_obj, schema_path, verified_passage_ids=verified_ids, require_prerun=False)

    decided_text = json.dumps(decided_obj, indent=2, ensure_ascii=False) + "\n"
    (out_dir / "entries.json").write_text(decided_text, encoding="utf-8")

    decided_for_eval = dict(decided_obj, _matched_probes=matched_probes)
    eval_report = evaluate_against_ground_truth(decided_for_eval, tdir / "ground_truth.json")
    tracker_md = render_tracker(cfg, passages_obj, decided_obj, eval_report)
    (out_dir / "tracker.md").write_text(tracker_md, encoding="utf-8")

    manifest = {
        "target_id": target_name,
        "display_name": cfg["display_name"],
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "provider": provider_name,
        "few_shot_mode": few_shot_mode,
        "few_shot_sources": few_shot_sources or [],
        "contracts_sha256": contracts_sha_before,
        "contracts_unchanged": contracts_sha_before == contracts_sha_after,
        "schema_sha256": sha256_file(schema_path),
        "verified_passages": len(passages_obj.get("passages", [])),
        "dropped_quotes": dropped_count,
        "prerun_entries_sha256": prerun_sha,
        "postrun_entries_sha256": sha256_text(decided_text),
        "runner_server": observations_obj.get("server", ""),
        "runner_repetitions": observations_obj.get("repetitions", 0),
        "runner_seconds": observations_obj.get("seconds", 0.0),
        "decision_stats": decision_stats,
        "evaluation": eval_report,
    }
    (out_dir / "run_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def run_target(
    root,
    target_name,
    runs_dir,
    provider_name,
    repetitions,
    model=None,
    base_url=None,
    llm_cmd=None,
    few_shot_mode="none",
):
    tdir, _ = _load_target(root, target_name)
    out_dir = Path(runs_dir) / target_name
    contracts_sha = sha256_file(root / "contracts/contracts.json")
    provider = make_provider(
        provider_name,
        replay_dir=tdir / "replay",
        model=model,
        base_url=base_url,
        llm_cmd=llm_cmd,
    )
    few_shot_examples, few_shot_sources = (None, [])
    if few_shot_mode == "leave-one-out":
        few_shot_examples, few_shot_sources = _load_leave_one_out_examples(root, target_name)
    _, dropped = step_scan(root, target_name, out_dir, provider)
    _, prerun_sha = step_propose(root, target_name, out_dir, provider, few_shot_examples=few_shot_examples)
    step_test(root, target_name, out_dir, repetitions)
    return step_decide(
        root,
        target_name,
        out_dir,
        contracts_sha,
        prerun_sha,
        provider_name,
        len(dropped),
        few_shot_mode=few_shot_mode,
        few_shot_sources=few_shot_sources,
    )


def main(argv=None):
    parser = argparse.ArgumentParser(description="Cross-domain automated gadget discovery harness.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_run = sub.add_parser("run", help="Run the full 5-step pipeline for one or more targets.")
    p_run.add_argument(
        "--targets",
        nargs="+",
        default=["mqtt", "redis", "modbus"],
        help="Target IDs under targets/ (default: mqtt redis modbus).",
    )
    p_run.add_argument(
        "--provider",
        choices=["replay", "openai", "anthropic", "command"],
        default="replay",
        help="LLM provider for Steps 2 and 3 (default: replay).",
    )
    p_run.add_argument("--model", default=None, help="Model override for openai/anthropic provider.")
    p_run.add_argument("--base-url", default=None, help="Base URL for openai-compatible provider.")
    p_run.add_argument("--llm-cmd", default=None, help="Shell command for --provider=command.")
    p_run.add_argument("--repetitions", type=int, default=50, help="Live runner repetitions (default: 50).")
    p_run.add_argument("--runs-dir", default=str(ROOT / "runs"), help="Output directory for run artifacts.")
    p_run.add_argument(
        "--few-shot",
        choices=["none", "leave-one-out"],
        default="none",
        help="Few-shot conditioning mode for Step 3 (default: none).",
    )

    args = parser.parse_args(argv)
    if args.cmd == "run":
        runs_dir = Path(args.runs_dir)
        runs_dir.mkdir(parents=True, exist_ok=True)
        manifests = []
        for t in args.targets:
            m = run_target(
                ROOT,
                t,
                runs_dir,
                args.provider,
                args.repetitions,
                model=args.model,
                base_url=args.base_url,
                llm_cmd=args.llm_cmd,
                few_shot_mode=args.few_shot,
            )
            manifests.append(m)
            st = m["decision_stats"]
            ev = m["evaluation"]
            print(
                f"[{t}] {st['bound']} bound, {st['rejected']} rejected, {st['deferred']} deferred | "
                f"predictions {st['predictions_matched']}/{st['predictions_checked']} | "
                f"ground-truth {ev['exact_matches']}/{ev['ground_truth_count']} | "
                f"{m['runner_seconds']}s"
            )
        summary = render_cross_domain_summary(manifests)
        (runs_dir / "summary.md").write_text(summary, encoding="utf-8")
        print(f"Wrote cross-domain summary to {runs_dir / 'summary.md'}")
    return 0
