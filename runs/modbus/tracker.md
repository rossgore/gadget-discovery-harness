# Modbus (OpenPLC v4.4.1) discovery tracker

Target: OpenPLC Runtime v4 v4.4.1 (commit fe0ccceb9540), pymodbus 3.11.2 (Modbus TCP slave plugin (simple_modbus.py) on loopback, empty PLC control program).

| Candidate | Taxonomy | Contract | Passages | Predicted | Tested | Status |
|---|---|---|---|---|---|---|
| MODBUS-HOLDING-REGISTERS | Read/Write | MEMORY_CELL | P01, P02, P04, P10, P11, P15, P16 | yes | yes | bound |
| MODBUS-COILS | Read/Write | MEMORY_CELL | P01, P03, P10, P15, P16 | yes | yes | bound |
| MODBUS-READ-ONLY-TABLES | Read/Write | MEMORY_CELL | P01, P10 | yes | yes | rejected |
| MODBUS-MASK-WRITE-REGISTER | Arithmetic/Computation | COMBINE_BITS | P05, P06, P10, P15, P17, P18 | yes | yes | rejected |
| MODBUS-READ-WRITE-MULTIPLE-REGISTERS | Control-Flow, Composition/Chaining | SELECT_ON_EQUAL | P07, P10, P15, P17 | yes | yes | rejected |
| MODBUS-UNIT-ID-ROUTING | Control-Flow, Communication-Bridge | SELECT_ON_EQUAL | P13 | yes | yes | rejected |
| MODBUS-ADDRESS-BOUNDS-EXCEPTION | Control-Flow, Security-Processing | SELECT_ON_EQUAL | P09, P12 | yes | yes | rejected |
| MODBUS-SEGMENTED-MULTIWORD-RMW | Read/Write, Composition/Chaining | MEMORY_CELL | P14, P15 | yes | yes | bound |
| MODBUS-READ-FIFO-QUEUE | Read/Write | none yet | P08, P10, P19 | yes | yes | rejected |

Totals: 3 bound, 6 rejected. Verified passages: 19.
Bound contracts: MEMORY_CELL.
Ground-truth exact matches: 9/9.
Supports Latent IR control flow without host branching: no.
