# Modbus (OpenPLC v4.4.1) discovery tracker

Target: OpenPLC Runtime v4 v4.4.1 (commit fe0ccceb9540), pymodbus 3.11.2 (Modbus TCP slave plugin (simple_modbus.py) on loopback, empty PLC control program).

| Candidate | Taxonomy | Contract | Passages | Predicted | Tested | Status |
|---|---|---|---|---|---|---|
| OPLC-MEM-001 | Read/Write, Timing/Synchronization | MEMORY_CELL | P11, P17, P04, P02 | yes | yes | bound |
| OPLC-COMB-001 | Arithmetic/Computation, Read/Write | COMBINE_BITS | P05, P06, P21, P19 | yes | yes | rejected |
| OPLC-ORDER-001 | Composition/Chaining, Timing/Synchronization, Read/Write | ORDERED_EFFECTS | P03, P04, P06, P07, P16, P17 | yes | yes | rejected |
| OPLC-CTRL-001 | Control-Flow, Security-Processing, Communication-Bridge | SELECT_ON_EQUAL | P09, P12, P13, P18, P20 | yes | yes | rejected |
| OPLC-SUP-001 | Control-Flow, Timing/Synchronization, Security-Processing | SUPPRESS_ON_EQUAL | P12, P13, P18, P16 | yes | no | deferred |
| OPLC-REL-001 | Control-Flow, Timing/Synchronization, Read/Write | RELEASE | P16, P17, P11 | yes | no | deferred |

Totals: 1 bound, 2 deferred, 3 rejected. Verified passages: 23.
Bound contracts: MEMORY_CELL.
Ground-truth exact matches: 4/9.
Supports Latent IR control flow without host branching: no.
