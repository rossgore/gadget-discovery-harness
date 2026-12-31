"""Cross-domain prompts for Step 2 (Scan) and Step 3 (Propose).

Nothing in these prompts assumes a specific protocol, data store, or runtime.
"""
import json

TAXONOMY_CATEGORIES = [
    "Read/Write",
    "Control-Flow",
    "Communication-Bridge",
    "Security-Processing",
    "Timing/Synchronization",
    "Arithmetic/Computation",
    "Composition/Chaining",
    "I/O and Side-Effect",
]

SCAN_SYSTEM_PROMPT = """You are a conservative systems researcher scanning specifications, documentation, and source code for candidate latent computation behaviors.

Rules:
1. Extract only verbatim quotes that appear character-for-character in the provided text chunk. Never paraphrase or invent a quote.
2. Look for behaviors that might satisfy any frozen gadget contract (storing a byte, conditional effect on equal keys, suppressing an effect on equal keys, releasing an armed effect, or combining two stored byte cells bitwise) as well as behaviors that appear promising but may fail a contract.
3. Also extract passages that document limits, timing dependencies, read-only tables, or departures between specification and implementation.
4. Return strict JSON matching:
{
  "passages": [
    {
      "id": "P01",
      "source": "<source label from chunk header>",
      "location": "<section or line range>",
      "url": "<url from chunk header>",
      "quote": "<exact verbatim substring from the chunk>",
      "why_kept": "<one sentence explaining why this passage matters>"
    }
  ]
}
"""

PROPOSE_SYSTEM_PROMPT = """You are a conservative systems researcher proposing candidate gadget entries from verified source passages BEFORE any live test is run.

Rules:
1. Use ONLY the verified passages provided. Every entry must cite at least one passage ID from the provided list.
2. Every entry must set "status": "proposed" and "observation": null.
3. Every entry must include a concrete pre-run "prediction" starting with "PASS:" or "FAIL:" stating whether it will pass or fail the named contract and why.
4. Enforce the presenting-party rule: for SELECT_ON_EQUAL and SUPPRESS_ON_EQUAL, the presenting party does not know the written value and may only supply a key.
5. Enforce host limits: no scripting engine, no host-side branching on secret data, and no sleep or timing dependence when an explicit completion signal is required. State the concrete protocol completion_signal (such as a server reply packet, CONNACK, RESP reply, or Modbus TCP response) rather than "none" whenever the server replies synchronously.
6. Tag each entry with one or more categories from the 8-category taxonomy:
   Read/Write, Control-Flow, Communication-Bridge, Security-Processing,
   Timing/Synchronization, Arithmetic/Computation, Composition/Chaining, I/O and Side-Effect.
7. Output strict JSON that validates against the provided entry schema.
"""


def build_scan_user_prompt(target_meta, contracts_obj, chunk_meta, chunk_text):
    contract_summary = [
        {
            "id": c["id"],
            "role": c.get("role", ""),
            "summary": c.get("summary", ""),
        }
        for c in contracts_obj.get("contracts", [])
    ]
    return (
        f"Target: {target_meta['name']} {target_meta['version']} ({target_meta['configuration']})\n"
        f"Source: {chunk_meta['source']}\n"
        f"URL: {chunk_meta['url']}\n"
        f"File: {chunk_meta['file']} (chunk {chunk_meta['chunk_index']} of {chunk_meta['chunk_total']})\n\n"
        f"Frozen contracts:\n{json.dumps(contract_summary, indent=2)}\n\n"
        f"Taxonomy categories: {', '.join(TAXONOMY_CATEGORIES)}\n\n"
        f"--- BEGIN TEXT CHUNK ---\n{chunk_text}\n--- END TEXT CHUNK ---\n"
    )


def build_propose_user_prompt(target_meta, contracts_obj, schema_obj, passages_obj, few_shot_examples=None):
    examples_block = ""
    if few_shot_examples:
        examples_block = (
            "Cross-domain labeled examples from OTHER targets (use these to calibrate how bound, "
            "rejected, and deferred candidates are separated, how pre-run predictions state exact "
            "pass/fail cases, and why negative/weak candidates should also be proposed alongside "
            "positive ones; never copy IDs, constructions, or passage IDs from other targets):\n"
            f"{json.dumps(few_shot_examples, indent=2)}\n\n"
        )
    return (
        f"Target metadata:\n{json.dumps(target_meta, indent=2)}\n\n"
        f"Frozen contracts:\n{json.dumps(contracts_obj, indent=2)}\n\n"
        f"Entry JSON schema:\n{json.dumps(schema_obj, indent=2)}\n\n"
        f"{examples_block}"
        f"Verified passages from Step 2:\n{json.dumps(passages_obj, indent=2)}\n\n"
        "Return a single JSON object with keys 'format', 'target', and 'entries' matching the schema. "
        "Keep every entry's status as 'proposed' and observation as null."
    )
