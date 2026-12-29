# Modbus (OpenPLC v4.4.1) discovery tracker

Target: OpenPLC Runtime v4 v4.4.1 (commit fe0ccceb9540), pymodbus 3.11.2 (Modbus TCP slave plugin (simple_modbus.py) on loopback, empty PLC control program).

| Candidate | Taxonomy | Contract | Passages | Predicted | Tested | Status |
|---|---|---|---|---|---|---|
| OPC-MC-HR-01 | Read/Write, Communication-Bridge | MEMORY_CELL | P01, P02, P10, P12, P19 | yes | yes | bound |
| OPC-MC-COIL-01 | Read/Write, Communication-Bridge | MEMORY_CELL | P03, P08, P10, P12 | yes | yes | bound |
| OPC-OE-HR-01 | Composition/Chaining, Timing/Synchronization, Read/Write | ORDERED_EFFECTS | P02, P05, P06, P25 | yes | no | deferred |
| OPC-CB-MW-01 | Arithmetic/Computation, Read/Write, Communication-Bridge | COMBINE_BITS | P04, P05, P29, P30, P31, P32, P33, P34 | yes | yes | rejected |
| OPC-SOE-UID-01 | Control-Flow, Security-Processing, Communication-Bridge | SELECT_ON_EQUAL | P16, P26, P27, P09 | yes | yes | rejected |
| OPC-SUPP-RANGE-01 | Control-Flow, Security-Processing, Communication-Bridge | SUPPRESS_ON_EQUAL | P13, P14, P15, P20, P02 | yes | no | deferred |
| OPC-REL-FC06-01 | Control-Flow, Read/Write | RELEASE | P02, P03, P12, P25 | yes | no | deferred |
| OPC-FS-SCAN-01 | Composition/Chaining, Timing/Synchronization | FIXED_SCHEDULE | P25, P12, P11, P23 | yes | no | deferred |
| OPC-CB-RMW-01 | Arithmetic/Computation, Read/Write, Composition/Chaining | COMBINE_BITS | P04, P17, P22, P29, P30, P31, P32 | yes | yes | rejected |
| OPC-IOE-FIFO-01 | I/O and Side-Effect, Read/Write | MEMORY_CELL | P07, P35, P36 | yes | yes | rejected |

Totals: 2 bound, 4 deferred, 4 rejected. Verified passages: 36.
Bound contracts: MEMORY_CELL.
Ground-truth exact matches: 5/9.
Supports Latent IR control flow without host branching: no.
