# MQTT (Mosquitto 2.0.22) discovery tracker

Target: Eclipse Mosquitto 2.0.22 (one loopback listener, anonymous access, persistence off).

| Candidate | Taxonomy | Contract | Passages | Predicted | Tested | Status |
|---|---|---|---|---|---|---|
| MQTT-RETAINED-WILL | Read/Write | MEMORY_CELL | P02, P04, P05, P06, P17 | yes | yes | bound |
| MQTT-WILL-ON-CLEAN-TAKEOVER | Control-Flow | SELECT_ON_EQUAL | P01, P02, P03, P13, P14 | yes | yes | bound |
| MQTT-WILL-DISCARD-ON-PERSISTENT-TAKEOVER | Control-Flow | SUPPRESS_ON_EQUAL | P01, P03, P13, P14, P21, P22 | yes | yes | bound |
| MQTT-CLEAN-DISCONNECT-DISCARDS-WILL | Control-Flow | RELEASE | P07, P18 | yes | yes | bound |
| MQTT-WILL-ON-NETWORK-LOSS | Timing/Synchronization | ORDERED_EFFECTS | P01 | yes | yes | rejected |
| MQTT-TOPIC-MATCHING | Control-Flow | SELECT_ON_EQUAL | P08, P09, P23 | yes | yes | rejected |
| MQTT-SHARED-SUBSCRIPTION | Composition/Chaining | none yet | P12, P19 | yes | yes | rejected |
| MQTT-DELAYED-WILL-ON-RESUME | Control-Flow, Timing/Synchronization | SUPPRESS_ON_EQUAL | P10, P11, P15, P14, P20 | yes | yes | rejected |
| MQTT-DELAY-AND-EXPIRY | Timing/Synchronization | ORDERED_EFFECTS | P20 | yes | yes | rejected |
| MQTT-ACL-ON-WILL | Security-Processing | SELECT_ON_EQUAL | P16 | yes | no | deferred |
| MQTT-MAX-QUEUED-MESSAGES | Control-Flow | none yet | P23 | yes | no | deferred |
| MQTT-BRIDGE-REMAPPING | Communication-Bridge | none yet | none | yes | no | deferred |

Totals: 4 bound, 3 deferred, 5 rejected. Verified passages: 23.
Bound contracts: MEMORY_CELL, RELEASE, SELECT_ON_EQUAL, SUPPRESS_ON_EQUAL.
Ground-truth exact matches: 12/12.
Supports Latent IR control flow without host branching: yes.
