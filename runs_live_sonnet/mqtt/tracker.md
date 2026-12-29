# MQTT (Mosquitto 2.0.22) discovery tracker

Target: Eclipse Mosquitto 2.0.22 (one loopback listener, anonymous access, persistence off).

| Candidate | Taxonomy | Contract | Passages | Predicted | Tested | Status |
|---|---|---|---|---|---|---|
| MOSQ-MC-001 | Read/Write, Communication-Bridge, I/O and Side-Effect | MEMORY_CELL | P04, P06, P29, P30, P32, P05 | yes | yes | bound |
| MOSQ-MC-002 | Read/Write, Communication-Bridge, Timing/Synchronization | MEMORY_CELL | P08, P53 | yes | yes | bound |
| MOSQ-SOE-001 | Control-Flow, Security-Processing, Communication-Bridge, I/O and Side-Effect | SELECT_ON_EQUAL | P03, P12, P13, P18, P47, P48 | yes | yes | bound |
| MOSQ-SUPP-001 | Control-Flow, Security-Processing, Communication-Bridge, I/O and Side-Effect | SUPPRESS_ON_EQUAL | P34, P35, P36, P37, P38, P07 | yes | yes | bound |
| MOSQ-REL-001 | Control-Flow, Communication-Bridge, Timing/Synchronization, I/O and Side-Effect | RELEASE | P01, P07, P22, P23, P28, P36 | yes | yes | rejected |
| MOSQ-OE-001 | Composition/Chaining, Timing/Synchronization, Read/Write, I/O and Side-Effect | ORDERED_EFFECTS | P04, P29, P30, P14, P38 | yes | no | deferred |
| MOSQ-FS-001 | Composition/Chaining, Communication-Bridge | FIXED_SCHEDULE | P04, P29, P05 | yes | no | deferred |
| MOSQ-SOE-002 | Control-Flow, Read/Write, I/O and Side-Effect | SELECT_ON_EQUAL | P06, P29, P31, P32 | yes | yes | bound |

Totals: 5 bound, 2 deferred, 1 rejected. Verified passages: 53.
Bound contracts: MEMORY_CELL, SELECT_ON_EQUAL, SUPPRESS_ON_EQUAL.
Ground-truth exact matches: 4/12.
Supports Latent IR control flow without host branching: yes.
