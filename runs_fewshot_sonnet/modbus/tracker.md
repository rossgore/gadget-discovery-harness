# Modbus (OpenPLC v4.4.1) discovery tracker

Target: OpenPLC Runtime v4 v4.4.1 (commit fe0ccceb9540), pymodbus 3.11.2 (Modbus TCP slave plugin (simple_modbus.py) on loopback, empty PLC control program).

| Candidate | Taxonomy | Contract | Passages | Predicted | Tested | Status |
|---|---|---|---|---|---|---|
| OPENPLC-FC06-FC03-HOLDING-REGISTER | Read/Write | MEMORY_CELL | P01, P02, P10, P12, P18 | yes | yes | bound |
| OPENPLC-FC05-FC01-COIL | Read/Write | MEMORY_CELL | P03, P10, P12, P08 | yes | yes | bound |
| OPENPLC-FC10-FC03-MULTIPLE-REGISTERS | Read/Write, Timing/Synchronization | MEMORY_CELL | P01, P10, P16, P17, P21, P18 | yes | yes | bound |
| OPENPLC-FC22-MASK-WRITE-AND | Arithmetic/Computation, Read/Write | COMBINE_BITS | P04, P05, P10, P29, P30, P31, P32 | yes | yes | rejected |
| OPENPLC-FC22-MASK-WRITE-XOR-NEGATIVE | Arithmetic/Computation | COMBINE_BITS | P04, P31, P32 | yes | yes | rejected |
| OPENPLC-UNIT-ID-SELECT | Control-Flow, Communication-Bridge | SELECT_ON_EQUAL | P15, P27, P08 | yes | yes | rejected |
| OPENPLC-FC27-DECODE-SELECT | Control-Flow, Security-Processing | SELECT_ON_EQUAL | P25, P26, P27 | yes | yes | rejected |
| OPENPLC-OUT-OF-RANGE-SUPPRESS | Control-Flow, Security-Processing | SUPPRESS_ON_EQUAL | P09, P14, P19 | yes | no | deferred |
| OPENPLC-JOURNAL-ORDERED-EFFECTS | Composition/Chaining, Timing/Synchronization | ORDERED_EFFECTS | P02, P11, P13, P22, P23, P24 | yes | no | deferred |
| OPENPLC-FC23-WRITE-READ-ATOMIC | Composition/Chaining, Timing/Synchronization, Communication-Bridge | ORDERED_EFFECTS | P06, P10, P25 | yes | yes | rejected |
| OPENPLC-FIFO-QUEUE-FIXED-RESPONSE | Read/Write, I/O and Side-Effect | MEMORY_CELL | P07, P35, P36, P37 | yes | yes | rejected |
| OPENPLC-SAFE-BUFFER-RELEASE | Control-Flow, I/O and Side-Effect | RELEASE | P20, P19, P14 | yes | no | deferred |
| OPENPLC-JOURNAL-FIXED-SCHEDULE | Composition/Chaining, Timing/Synchronization | FIXED_SCHEDULE | P02, P12, P13, P24, P11 | yes | no | deferred |
| OPENPLC-JOURNAL-SCAN-CYCLE-TIMING-NEGATIVE | Timing/Synchronization, Composition/Chaining | ORDERED_EFFECTS | P11, P13, P22, P23, P24 | yes | yes | rejected |

Totals: 3 bound, 4 deferred, 7 rejected. Verified passages: 37.
Bound contracts: MEMORY_CELL.
Ground-truth exact matches: 5/9.
Supports Latent IR control flow without host branching: no.
