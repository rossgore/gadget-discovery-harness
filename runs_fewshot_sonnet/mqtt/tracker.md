# MQTT (Mosquitto 2.0.22) discovery tracker

Target: Eclipse Mosquitto 2.0.22 (one loopback listener, anonymous access, persistence off).

| Candidate | Taxonomy | Contract | Passages | Predicted | Tested | Status |
|---|---|---|---|---|---|---|
| MOSQ-RETAIN-MEMORY-CELL | Read/Write, Communication-Bridge | MEMORY_CELL | P05, P30, P31, P06, P07 | yes | yes | bound |
| MOSQ-RETAIN-ZERO-PAYLOAD-SUPPRESS | Read/Write, I/O and Side-Effect | MEMORY_CELL | P06, P30, P34, P35 | yes | yes | bound |
| MOSQ-CLIENTID-SELECT-ON-EQUAL | Control-Flow, Security-Processing, Communication-Bridge | SELECT_ON_EQUAL | P04, P12, P19, P14, P03, P49, P50 | yes | yes | bound |
| MOSQ-DISCONNECT-SUPPRESS-ON-EQUAL | Control-Flow, Communication-Bridge, I/O and Side-Effect | SUPPRESS_ON_EQUAL | P36, P37, P38, P39, P02, P01 | yes | yes | bound |
| MOSQ-WILL-RELEASE | Control-Flow, Communication-Bridge, I/O and Side-Effect | RELEASE | P01, P02, P34, P38, P39, P36, P54, P55 | yes | yes | bound |
| MOSQ-WILL-RETAIN-ORDERED-EFFECTS | Composition/Chaining, Timing/Synchronization, Communication-Bridge | ORDERED_EFFECTS | P01, P03, P31, P32, P30 | yes | no | deferred |
| MOSQ-SHARED-SUB-FIXED-SCHEDULE | Composition/Chaining, Timing/Synchronization, Communication-Bridge | FIXED_SCHEDULE | P40, P41, P42, P43 | yes | no | deferred |
| MOSQ-WILL-DELAY-TIMING-DEFERRED | Timing/Synchronization, Control-Flow, Communication-Bridge | RELEASE | P09, P23, P25, P44, P45, P46, P47, P48 | yes | yes | bound |
| MOSQ-ACL-CHECK-SECURITY-GATE | Security-Processing, Control-Flow | SELECT_ON_EQUAL | P26, P29, P27, P28 | yes | yes | bound |
| MOSQ-MAX-QUEUED-MESSAGES-MEMORY-CELL | Read/Write, Communication-Bridge | MEMORY_CELL | P56, P08 | yes | yes | bound |

Totals: 8 bound, 2 deferred. Verified passages: 56.
Bound contracts: MEMORY_CELL, RELEASE, SELECT_ON_EQUAL, SUPPRESS_ON_EQUAL.
Ground-truth exact matches: 4/12.
Supports Latent IR control flow without host branching: yes.
