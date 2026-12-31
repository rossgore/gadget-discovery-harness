# Modbus (OpenPLC v4.4.1) discovery tracker

Target: OpenPLC Runtime v4 v4.4.1 (commit fe0ccceb9540), pymodbus 3.11.2 (Modbus TCP slave plugin (simple_modbus.py) on loopback, empty PLC control program).

| Candidate | Taxonomy | Contract | Passages | Predicted | Tested | Status |
|---|---|---|---|---|---|---|
| OPENPLC-MEMORY-CELL-READ-WRITE | Read/Write, Communication-Bridge | MEMORY_CELL | P02, P03, P04, P10, P23 | yes | yes | bound |
| OPENPLC-SELECT-ON-EQUAL | Control-Flow, Security-Processing, Communication-Bridge | SELECT_ON_EQUAL | P15, P19, P23, P24 | yes | yes | rejected |
| OPENPLC-SUPPRESS-ON-EQUAL | Control-Flow, Timing/Synchronization, Security-Processing, Communication-Bridge | SUPPRESS_ON_EQUAL | P12, P13, P15, P21, P22 | yes | no | deferred |
| OPENPLC-RELEASE | Control-Flow, Timing/Synchronization, I/O and Side-Effect | RELEASE | P15, P18, P19, P21 | yes | no | deferred |
| OPENPLC-COMBINE-BITS | Arithmetic/Computation, Read/Write, Communication-Bridge | COMBINE_BITS | P05, P06, P24 | yes | yes | rejected |
| OPENPLC-ORDERED-EFFECTS | Composition/Chaining, Timing/Synchronization, Read/Write, Communication-Bridge | ORDERED_EFFECTS | P03, P04, P06, P07, P21, P22 | yes | yes | rejected |

Totals: 1 bound, 2 deferred, 3 rejected. Verified passages: 26.
Bound contracts: MEMORY_CELL.
Ground-truth exact matches: 4/9.
Supports Latent IR control flow without host branching: no.
