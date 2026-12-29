# MQTT (Mosquitto 2.0.22) discovery tracker

Target: Eclipse Mosquitto 2.0.22 (one loopback listener, anonymous access, persistence off).

| Candidate | Taxonomy | Contract | Passages | Predicted | Tested | Status |
|---|---|---|---|---|---|---|
| mosq-select-clientid-duplicate-disconnect | Control-Flow, Security-Processing, Composition/Chaining, I/O and Side-Effect | SELECT_ON_EQUAL | P03, P13, P16 | yes | yes | bound |
| mosq-suppress-will-on-disconnect-clean-path | Control-Flow, Security-Processing, I/O and Side-Effect | SUPPRESS_ON_EQUAL | P25, P07, P01 | yes | yes | bound |
| mosq-memory-will-delay-state-reset | Read/Write, Timing/Synchronization, Composition/Chaining | MEMORY_CELL | P27, P21, P15 | yes | yes | bound |
| mosq-release-will-on-clean-disconnect | Control-Flow, I/O and Side-Effect, Composition/Chaining | RELEASE | P25, P01, P07, P31, P32 | yes | yes | bound |
| mosq-ordered-retained-delivery-on-subscribe | Composition/Chaining, Timing/Synchronization, Communication-Bridge, I/O and Side-Effect | ORDERED_EFFECTS | P04, P26, P05 | yes | yes | rejected |

Totals: 4 bound, 1 rejected. Verified passages: 33.
Bound contracts: MEMORY_CELL, RELEASE, SELECT_ON_EQUAL, SUPPRESS_ON_EQUAL.
Ground-truth exact matches: 5/12.
Supports Latent IR control flow without host branching: yes.
