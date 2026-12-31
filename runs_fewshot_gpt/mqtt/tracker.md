# MQTT (Mosquitto 2.0.22) discovery tracker

Target: Eclipse Mosquitto 2.0.22 (one loopback listener, anonymous access, persistence off).

| Candidate | Taxonomy | Contract | Passages | Predicted | Tested | Status |
|---|---|---|---|---|---|---|
| MOSQ-RETAINED-MESSAGE-MEMORY | Read/Write, Communication-Bridge | MEMORY_CELL | P02, P04, P05, P06 | yes | yes | bound |
| MOSQ-CONNECT-ID-SELECT | Control-Flow, Security-Processing, Communication-Bridge | SELECT_ON_EQUAL | P03, P13, P14, P20 | yes | yes | bound |
| MOSQ-WILL-DISCONNECT-RELEASE | Control-Flow, Communication-Bridge, Timing/Synchronization | RELEASE | P01, P14, P16, P17, P19, P27, P34, P35 | yes | yes | bound |
| MOSQ-WILL-SETTLE-SUPPRESS | Control-Flow, Timing/Synchronization, Communication-Bridge | SUPPRESS_ON_EQUAL | P01, P10, P22, P23, P24, P25, P29, P30, P35 | yes | yes | rejected |
| MOSQ-QUEUE-ORDERED-EFFECTS | Composition/Chaining, Timing/Synchronization, Communication-Bridge | ORDERED_EFFECTS | P28, P31, P36, P09 | yes | no | deferred |
| MOSQ-FIXED-SCHEDULE-REJECT | Timing/Synchronization, Composition/Chaining, Communication-Bridge | FIXED_SCHEDULE | P10, P12, P23, P25, P31, P32, P36 | yes | yes | rejected |

Totals: 3 bound, 1 deferred, 2 rejected. Verified passages: 36.
Bound contracts: MEMORY_CELL, RELEASE, SELECT_ON_EQUAL.
Ground-truth exact matches: 5/12.
Supports Latent IR control flow without host branching: yes.
