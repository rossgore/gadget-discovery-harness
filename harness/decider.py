"""Step 5 deterministic decider and ground-truth evaluator.

Reads pre-run entries.json and live observations.json, updates each entry's
status ('bound', 'rejected', or 'deferred') strictly from the runner's
observed results, and evaluates prediction accuracy and ground-truth agreement.
"""
import json
from pathlib import Path


def _predicts_bind(prediction_text):
    """Classify a pre-run prediction string as predicting bind vs reject/defer."""
    s = (prediction_text or "").strip().lower()
    if s.startswith(("pass:", "pass.", "pass ", "bound:", "bound.")):
        return "bound"
    if s.startswith(("fail:", "fail.", "fail ", "reject:", "reject.")):
        return "rejected"
    reject_markers = (
        "will fail",
        "proposed to fail",
        "does not satisfy",
        "will not meet",
        "cannot ",
        "rejected",
        "reject",
        "not runnable",
        "no write",
        "fails ",
        "fail to ",
        "violates",
        "not backed",
        "no contract",
        "does not match",
        "stays rejected",
        "hardcoded dummy",
        "may not be visible",
        "depends on when",
        "order across slots is lost",
        "in turn",
    )
    if any(m in s for m in reject_markers):
        return "rejected"
    bind_markers = (
        "will pass",
        "will likely pass",
        "proposed to pass",
        "should pass",
        "passes ",
        "binds",
        "returns the last value",
        "published when the ids match",
        "clears the will",
        "is never published",
    )
    if any(m in s for m in bind_markers):
        return "bound"
    return "unclear"


def _match_decision(entry, decisions_map):
    """Match a proposed entry to a live runner decision by exact ID or contract/keywords."""
    eid = entry["id"]
    if eid in decisions_map:
        return eid, decisions_map[eid]

    haystack = " ".join(
        [
            eid,
            entry.get("construction", ""),
            entry.get("authority", ""),
            entry.get("prediction", ""),
            " ".join(entry.get("limits", [])),
        ]
    ).lower()
    contract = entry.get("contract", "")

    best_key = None
    best_score = 0
    for probe_id, obs in decisions_map.items():
        match_contracts = obs.get("match_contracts")
        if match_contracts and contract not in match_contracts:
            continue
        keywords = obs.get("match_keywords", [])
        if not keywords:
            continue
        hits = sum(1 for kw in keywords if kw.lower() in haystack)
        if hits > best_score:
            best_score = hits
            best_key = probe_id
    if best_key is not None and best_score > 0:
        return best_key, decisions_map[best_key]
    return None, None


def decide_entries(prerun_entries_obj, observations_obj):
    """Deterministically apply live observations to proposed entries."""
    decisions_map = observations_obj.get("decisions", {})
    out = json.loads(json.dumps(prerun_entries_obj))
    stats = {
        "total": 0,
        "bound": 0,
        "rejected": 0,
        "deferred": 0,
        "predictions_matched": 0,
        "predictions_checked": 0,
    }
    matched_probe_map = {}

    for entry in out["entries"]:
        stats["total"] += 1
        eid = entry["id"]
        matched_key, obs = _match_decision(entry, decisions_map)
        if obs is None:
            entry["status"] = "deferred"
            entry["observation"] = None
            entry["decision_reason"] = (
                "No automated live probe is wired for this candidate in the target runner."
            )
            stats["deferred"] += 1
            continue

        status = obs["status"]
        if status not in ("bound", "rejected", "deferred"):
            raise ValueError(f"Runner returned invalid status {status!r} for {eid}")

        if status == "bound" and (entry.get("completion_signal") or "").strip().lower() in ("", "none", "not known"):
            status = "rejected"
            obs = dict(obs, reason="Entry declared no completion signal, so it cannot be bound under entry.schema.json.")

        entry["status"] = status
        entry["observation"] = obs.get("observation_pointer")
        entry["decision_reason"] = obs["reason"]
        stats[status] += 1
        matched_probe_map[eid] = matched_key

        pred_cls = _predicts_bind(entry.get("prediction"))
        if pred_cls in ("bound", "rejected") and status in ("bound", "rejected"):
            stats["predictions_checked"] += 1
            if pred_cls == status:
                stats["predictions_matched"] += 1

    out["_matched_probes"] = matched_probe_map
    return out, stats


def evaluate_against_ground_truth(decided_entries_obj, ground_truth_path):
    """Compare decided entries against the target's verified ground-truth inventory."""
    gt = json.loads(Path(ground_truth_path).read_text(encoding="utf-8"))
    gt_map = gt.get("expected_status", {})
    matched_probes = decided_entries_obj.get("_matched_probes", {})
    actual_map = {}
    for e in decided_entries_obj["entries"]:
        canonical = matched_probes.get(e["id"], e["id"])
        actual_map[canonical] = e["status"]

    tp = fp = fn = tn = 0
    mismatches = []
    for cid, exp in gt_map.items():
        got = actual_map.get(cid)
        if exp == "bound" and got == "bound":
            tp += 1
        elif exp != "bound" and got == "bound":
            fp += 1
            mismatches.append({"id": cid, "expected": exp, "got": got})
        elif exp == "bound" and got != "bound":
            fn += 1
            mismatches.append({"id": cid, "expected": exp, "got": got})
        else:
            if got == exp:
                tn += 1
            else:
                mismatches.append({"id": cid, "expected": exp, "got": got})

    extra = [cid for cid in actual_map if cid not in gt_map]
    bound_contracts = sorted(
        {e["contract"] for e in decided_entries_obj["entries"] if e["status"] == "bound"}
    )
    can_branch = (
        "MEMORY_CELL" in bound_contracts
        and ("SELECT_ON_EQUAL" in bound_contracts or "COMBINE_BITS" in bound_contracts)
    )
    return {
        "ground_truth_count": len(gt_map),
        "exact_matches": sum(1 for cid, exp in gt_map.items() if actual_map.get(cid) == exp),
        "bound_tp": tp,
        "bound_fp": fp,
        "bound_fn": fn,
        "mismatches": mismatches,
        "extra_candidates": extra,
        "bound_contracts": bound_contracts,
        "supports_latent_ir_control_flow": can_branch,
    }
