# Modbus (OpenPLC v4.4.1) discovery tracker

Target: OpenPLC Runtime v4 v4.4.1 (commit fe0ccceb9540), pymodbus 3.11.2 (Modbus TCP slave plugin (simple_modbus.py) on loopback, empty PLC control program).

| Candidate | Taxonomy | Contract | Passages | Predicted | Tested | Status |
|---|---|---|---|---|---|---|
| OPENPLC-FC6-HOLDING-REG-MEMORY-CELL | Read/Write, Communication-Bridge | MEMORY_CELL | P01, P03, P10, P12, P19 | yes | yes | bound |
| OPENPLC-FC5-COIL-MEMORY-CELL | Read/Write, Communication-Bridge | MEMORY_CELL | P02, P10, P12, P16 | yes | yes | bound |
| OPENPLC-FC16-MULTI-REG-MEMORY-CELL | Read/Write, Communication-Bridge, Composition/Chaining | MEMORY_CELL | P01, P10, P12, P19 | yes | yes | bound |
| OPENPLC-FC22-MASK-WRITE-COMBINE-AND | Arithmetic/Computation, Read/Write, Communication-Bridge | COMBINE_BITS | P04, P05, P31, P32, P33 | yes | yes | rejected |
| OPENPLC-FC22-MASK-WRITE-COMBINE-XOR-ATTEMPT | Arithmetic/Computation, Communication-Bridge | COMBINE_BITS | P04, P32 | yes | yes | rejected |
| OPENPLC-FC17-READ-WRITE-ORDERED-EFFECTS | Composition/Chaining, Timing/Synchronization, Read/Write, Communication-Bridge | ORDERED_EFFECTS | P06, P10, P22 | yes | yes | rejected |
| OPENPLC-UNIT-ID-SELECT-ON-EQUAL | Control-Flow, Security-Processing, Communication-Bridge | SELECT_ON_EQUAL | P16, P27, P28 | yes | yes | rejected |
| OPENPLC-FC22-OUT-OF-RANGE-SUPPRESS-ON-EQUAL | Control-Flow, Security-Processing, Communication-Bridge | SUPPRESS_ON_EQUAL | P13, P14, P15, P20 | yes | no | deferred |
| OPENPLC-FC24-FIFO-FIXED-SCHEDULE | Composition/Chaining, I/O and Side-Effect, Communication-Bridge | FIXED_SCHEDULE | P35, P36 | yes | no | deferred |
| OPENPLC-JOURNAL-RELEASE | Control-Flow, Timing/Synchronization, I/O and Side-Effect | RELEASE | P24, P26, P11, P23 | yes | no | deferred |
| OPENPLC-FC03-FC06-ORDERED-EFFECTS-LAST-WRITE-WINS | Composition/Chaining, Timing/Synchronization, Read/Write, Communication-Bridge | ORDERED_EFFECTS | P03, P12, P18, P22 | yes | no | deferred |
| OPENPLC-FC22-RMW-MEMORY-CELL-STORE | Read/Write, Arithmetic/Computation, Communication-Bridge | MEMORY_CELL | P04, P05, P32, P33, P31 | yes | yes | bound |
| OPENPLC-FXMAPPER-FUNCTION-CODE-ROUTING-SUPPRESS | Control-Flow, Security-Processing, Communication-Bridge | SUPPRESS_ON_EQUAL | P27, P28, P29 | yes | no | deferred |

Totals: 4 bound, 5 deferred, 4 rejected. Verified passages: 36.
Bound contracts: MEMORY_CELL.
Ground-truth exact matches: 5/9.
Supports Latent IR control flow without host branching: no.
