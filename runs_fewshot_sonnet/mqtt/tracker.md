# MQTT (Mosquitto 2.0.22) discovery tracker

Target: Eclipse Mosquitto 2.0.22 (one loopback listener, anonymous access, persistence off).

| Candidate | Taxonomy | Contract | Passages | Predicted | Tested | Status |
|---|---|---|---|---|---|---|
| MOSQ-RETAIN-MEMORY-CELL | Read/Write, Communication-Bridge | MEMORY_CELL | P04, P02, P06, P30, P32 | yes | yes | bound |
| MOSQ-RETAIN-LAST-WRITE-WINS | Composition/Chaining, Timing/Synchronization, Read/Write | ORDERED_EFFECTS | P04, P30, P32 | yes | no | deferred |
| MOSQ-CLIENTID-TAKEOVER-SELECT | Control-Flow, Security-Processing, Communication-Bridge | SELECT_ON_EQUAL | P03, P12, P14, P15 | yes | yes | bound |
| MOSQ-CLIENTID-TAKEOVER-SELECT-NEGATIVE | Control-Flow, Security-Processing | SELECT_ON_EQUAL | P03, P12 | yes | yes | bound |
| MOSQ-WILL-SUPPRESS-ON-EQUAL | Control-Flow, Security-Processing, I/O and Side-Effect | SUPPRESS_ON_EQUAL | P07, P01, P35, P36, P37, P38 | yes | yes | bound |
| MOSQ-WILL-RELEASE | Control-Flow, I/O and Side-Effect | RELEASE | P07, P01, P35, P38 | yes | yes | bound |
| MOSQ-WILL-DELAY-RELEASE-TIMING | Timing/Synchronization, Control-Flow, I/O and Side-Effect | RELEASE | P09, P25, P43, P44, P45, P46 | yes | yes | bound |
| MOSQ-ZERO-PAYLOAD-SUPPRESS | Control-Flow, Security-Processing, Read/Write | SUPPRESS_ON_EQUAL | P06, P31, P30, P33 | yes | no | deferred |
| MOSQ-QOS1-SESSION-QUEUE-MEMORY-CELL | Read/Write, Communication-Bridge, Timing/Synchronization | MEMORY_CELL | P08, P54 | yes | yes | bound |
| MOSQ-SHARED-SUB-ROUND-ROBIN-SELECT | Control-Flow, Communication-Bridge | SELECT_ON_EQUAL | P39, P41, P42, P40 | yes | yes | rejected |
| MOSQ-ACL-SUPPRESS-ON-EQUAL | Security-Processing, Control-Flow | SUPPRESS_ON_EQUAL | P26, P29 | yes | no | deferred |
| MOSQ-CONNACK-ORDERED-EFFECTS | Composition/Chaining, Timing/Synchronization | ORDERED_EFFECTS | P04, P30, P32 | yes | no | deferred |
| MOSQ-FIXED-SCHEDULE-CHECK | Composition/Chaining | FIXED_SCHEDULE | P04, P02 | yes | no | deferred |

Totals: 7 bound, 5 deferred, 1 rejected. Verified passages: 54.
Bound contracts: MEMORY_CELL, RELEASE, SELECT_ON_EQUAL, SUPPRESS_ON_EQUAL.
Ground-truth exact matches: 5/12.
Supports Latent IR control flow without host branching: yes.
