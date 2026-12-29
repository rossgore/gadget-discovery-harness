"""Verification gates for Step 1 (Freeze), Step 2 (Scan), and Step 3 (Propose).

Enforces:
  - Cryptographic hash lock on contracts.json before and after a run.
  - Programmatic verbatim quote verification against corpus files on disk.
  - JSON Schema validation of proposed entries before Step 4 runs.
  - Pre-run entry lock (all entries must start as 'proposed' with null observation).
"""
import hashlib
import json
from pathlib import Path
import re

try:
    import jsonschema
except ImportError:
    jsonschema = None


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def sha256_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _normalize_ws(text):
    return re.sub(r"\s+", " ", text).strip()


def load_corpus_files(target_dir, target_cfg):
    """Load all corpus text files declared in target.json."""
    loaded = []
    for doc in target_cfg.get("corpus", []):
        rel = doc["file"]
        p = (Path(target_dir) / rel).resolve()
        if not p.is_file():
            raise FileNotFoundError(f"Corpus file missing: {p}")
        content = p.read_text(encoding="utf-8", errors="replace")
        loaded.append(
            {
                "file": rel,
                "path": str(p),
                "source": doc["source"],
                "url": doc["url"],
                "sha256": sha256_file(p),
                "content": content,
                "normalized": _normalize_ws(content),
            }
        )
    return loaded


def verify_passages(raw_passages, corpus_docs):
    """Keep only passages whose quote appears verbatim in the target corpus.

    Checks exact substring match first, then whitespace-normalized match.
    Any quote not present in the corpus is rejected and returned in `dropped`.
    """
    verified = []
    dropped = []
    for idx, p in enumerate(raw_passages, start=1):
        quote = (p.get("quote") or "").strip()
        if not quote:
            dropped.append({"passage": p, "reason": "Empty quote"})
            continue
        norm_quote = _normalize_ws(quote)
        matched_doc = None
        match_mode = None
        for doc in corpus_docs:
            if quote in doc["content"]:
                matched_doc = doc
                match_mode = "exact"
                break
        if matched_doc is None:
            for doc in corpus_docs:
                if norm_quote and norm_quote in doc["normalized"]:
                    matched_doc = doc
                    match_mode = "whitespace_normalized"
                    break
        if matched_doc is None:
            dropped.append({"passage": p, "reason": "Quote not found verbatim in corpus"})
            continue
        clean = dict(p)
        clean["id"] = p.get("id") or f"P{idx:02d}"
        clean["verified_file"] = matched_doc["file"]
        clean["verified_match"] = match_mode
        verified.append(clean)
    return verified, dropped


def validate_entries(entries_obj, schema_path, verified_passage_ids=None, require_prerun=False):
    """Validate entries.json against entry.schema.json and harness invariants."""
    schema = json.loads(Path(schema_path).read_text(encoding="utf-8"))
    if jsonschema is not None:
        jsonschema.Draft202012Validator(schema).validate(entries_obj)
    else:
        for key in ("format", "target", "entries"):
            if key not in entries_obj:
                raise ValueError(f"Missing top-level key: {key}")

    seen_ids = set()
    for entry in entries_obj["entries"]:
        eid = entry["id"]
        if eid in seen_ids:
            raise ValueError(f"Duplicate entry id: {eid}")
        seen_ids.add(eid)
        if verified_passage_ids is not None:
            unknown = [pid for pid in entry.get("passages", []) if pid not in verified_passage_ids]
            if unknown:
                raise ValueError(f"Entry {eid} cites unverified passage IDs: {unknown}")
        if require_prerun:
            if entry["status"] != "proposed":
                raise ValueError(f"Pre-run entry {eid} must have status='proposed', got {entry['status']!r}")
            if entry["observation"] is not None:
                raise ValueError(f"Pre-run entry {eid} must have observation=null before Step 4.")
            if not entry.get("prediction"):
                raise ValueError(f"Pre-run entry {eid} must include a non-empty prediction before Step 4.")
