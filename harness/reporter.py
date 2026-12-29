"""Markdown report generators for per-target trackers and cross-domain summary."""
from collections import Counter


def render_tracker(target_cfg, passages_obj, entries_obj, eval_report):
    lines = [
        f"# {target_cfg['display_name']} discovery tracker",
        "",
        f"Target: {target_cfg['target']['name']} {target_cfg['target']['version']} ({target_cfg['target']['configuration']}).",
        "",
        "| Candidate | Taxonomy | Contract | Passages | Predicted | Tested | Status |",
        "|---|---|---|---|---|---|---|",
    ]
    for e in entries_obj["entries"]:
        tax = ", ".join(e.get("taxonomy", []))
        pas = ", ".join(e.get("passages", [])) or "none"
        pred = "yes" if e.get("prediction") else "no"
        tested = "yes" if e.get("observation") else "no"
        lines.append(f"| {e['id']} | {tax} | {e['contract']} | {pas} | {pred} | {tested} | {e['status']} |")

    counts = Counter(e["status"] for e in entries_obj["entries"])
    summary_parts = ", ".join(f"{n} {k}" for k, n in sorted(counts.items()))
    lines += [
        "",
        f"Totals: {summary_parts}. Verified passages: {len(passages_obj.get('passages', []))}.",
        f"Bound contracts: {', '.join(eval_report['bound_contracts']) or 'none'}.",
        f"Ground-truth exact matches: {eval_report['exact_matches']}/{eval_report['ground_truth_count']}.",
        f"Supports Latent IR control flow without host branching: {'yes' if eval_report['supports_latent_ir_control_flow'] else 'no'}.",
        "",
    ]
    return "\n".join(lines)


def render_cross_domain_summary(target_manifests):
    lines = [
        "# Cross-domain automated discovery summary",
        "",
        "Every target ran against the same frozen `contracts.json` and `entry.schema.json`.",
        "",
        "| Target | Provider | Verified passages | Candidates | Bound | Rejected | Deferred | Predictions matched | Ground-truth match | Latent IR control flow |",
        "|---|---|---:|---:|---:|---:|---:|---|---|---|",
    ]
    for m in target_manifests:
        st = m["decision_stats"]
        ev = m["evaluation"]
        lines.append(
            f"| {m['display_name']} | {m['provider']} | {m['verified_passages']} | {st['total']} | "
            f"{st['bound']} | {st['rejected']} | {st['deferred']} | "
            f"{st['predictions_matched']}/{st['predictions_checked']} | "
            f"{ev['exact_matches']}/{ev['ground_truth_count']} | "
            f"{'yes' if ev['supports_latent_ir_control_flow'] else 'no'} |"
        )

    lines += [
        "",
        "## Bound contracts by target",
        "",
        "| Contract | " + " | ".join(m["display_name"] for m in target_manifests) + " |",
        "|---|" + "|".join("---" for _ in target_manifests) + "|",
    ]
    contracts_order = [
        "MEMORY_CELL",
        "SELECT_ON_EQUAL",
        "SUPPRESS_ON_EQUAL",
        "RELEASE",
        "COMBINE_BITS",
    ]
    for cid in contracts_order:
        row = [cid]
        for m in target_manifests:
            row.append("bound" if cid in m["evaluation"]["bound_contracts"] else "not bound")
        lines.append("| " + " | ".join(row) + " |")

    lines += [
        "",
        "## Audit hashes",
        "",
    ]
    for m in target_manifests:
        lines.append(
            f"- {m['display_name']}: contracts SHA-256 `{m['contracts_sha256'][:16]}` "
            f"(unchanged: `{m['contracts_unchanged']}`), pre-run entries SHA-256 `{m['prerun_entries_sha256'][:16]}`, "
            f"live runner seconds: `{m['runner_seconds']}`."
        )
    lines.append("")
    return "\n".join(lines)
