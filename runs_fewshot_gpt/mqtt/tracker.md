# MQTT (Mosquitto 2.0.22) discovery tracker

Target: Eclipse Mosquitto 2.0.22 (one loopback listener, anonymous access, persistence off).

| Candidate | Taxonomy | Contract | Passages | Predicted | Tested | Status |
|---|---|---|---|---|---|---|
| MOSQ-RETAINED-PUBLISH-MEMORY | Read/Write, Communication-Bridge | MEMORY_CELL | P04, P05, P06, P09 | yes | yes | bound |
| MOSQ-WILL-ON-RECONNECT-SELECT | Control-Flow, Security-Processing, Communication-Bridge | SELECT_ON_EQUAL | P03, P13, P14, P17, P32, P35, P36, P39, P42, P43 | yes | yes | bound |
| MOSQ-WILL-DISCARD-RELEASE | Control-Flow, Timing/Synchronization, Communication-Bridge | RELEASE | P01, P07, P14, P16, P17, P18, P24, P31, P42, P43 | yes | yes | bound |
| MOSQ-WILL-DELAY-SUPPRESS | Control-Flow, Timing/Synchronization, Communication-Bridge | SUPPRESS_ON_EQUAL | P10, P20, P21, P22, P31, P32, P35, P40 | yes | yes | rejected |
| MOSQ-ORDERED-WILL-AND-SESSION-CLEAR | Composition/Chaining, Control-Flow, Communication-Bridge, Timing/Synchronization | ORDERED_EFFECTS | P14, P17, P18, P24, P31, P37, P38, P39, P41 | yes | yes | rejected |

Totals: 3 bound, 2 rejected. Verified passages: 44.
Bound contracts: MEMORY_CELL, RELEASE, SELECT_ON_EQUAL.
Ground-truth exact matches: 5/12.
Supports Latent IR control flow without host branching: yes.
