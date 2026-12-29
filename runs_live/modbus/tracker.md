# Modbus (OpenPLC v4.4.1) discovery tracker

Target: OpenPLC Runtime v4 v4.4.1 (commit fe0ccceb9540), pymodbus 3.11.2 (Modbus TCP slave plugin (simple_modbus.py) on loopback, empty PLC control program).

| Candidate | Taxonomy | Contract | Passages | Predicted | Tested | Status |
|---|---|---|---|---|---|---|
| g1 | Read/Write, Communication-Bridge | MEMORY_CELL | P04, P14, P20 | yes | yes | bound |
| g2 | Control-Flow, Security-Processing, Communication-Bridge | SELECT_ON_EQUAL | P09, P15, P20, P24, P25 | yes | yes | rejected |
| g3 | Control-Flow, Timing/Synchronization, Security-Processing, Communication-Bridge | SUPPRESS_ON_EQUAL | P12, P13, P17, P18, P15 | yes | no | deferred |
| g4 | Control-Flow, Timing/Synchronization, Composition/Chaining | RELEASE | P12, P17, P18, P27 | yes | no | deferred |
| g5 | Arithmetic/Computation, Read/Write, Communication-Bridge | COMBINE_BITS | P05, P06, P10, P26 | yes | yes | rejected |
| g6 | Composition/Chaining, Timing/Synchronization, Read/Write | ORDERED_EFFECTS | P03, P04, P06, P07, P11, P17, P18 | yes | no | deferred |

Totals: 1 bound, 3 deferred, 2 rejected. Verified passages: 27.
Bound contracts: MEMORY_CELL.
Ground-truth exact matches: 3/9.
Supports Latent IR control flow without host branching: no.
