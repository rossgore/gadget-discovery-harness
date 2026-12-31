# Redis 7.2.12 discovery tracker

Target: Redis 7.2.12 (default loopback server, persistence disabled (--save ''), no modules or scripts).

| Candidate | Taxonomy | Contract | Passages | Predicted | Tested | Status |
|---|---|---|---|---|---|---|
| REDIS-SET-GET-MEMORY-CELL | Read/Write | MEMORY_CELL | P01, P03 | yes | yes | bound |
| REDIS-SET-NX-SELECT-ON-EQUAL | Control-Flow, Security-Processing | SELECT_ON_EQUAL | P01, P03, P06 | yes | yes | rejected |
| REDIS-SETNX-SLOT-SELECT-ON-EQUAL | Control-Flow, Security-Processing | SELECT_ON_EQUAL | P01, P09 | yes | yes | rejected |
| REDIS-HSET-HDEL-SUPPRESS-ON-EQUAL | Control-Flow, Security-Processing | SUPPRESS_ON_EQUAL | P01, P09 | yes | no | deferred |
| REDIS-DEL-RELEASE | Control-Flow | RELEASE | P01, P10 | yes | no | deferred |
| REDIS-BITOP-AND-XOR-COMBINE-BITS | Arithmetic/Computation | COMBINE_BITS | P08, P09, P10 | yes | yes | bound |
| REDIS-SET-ORDERING-ORDERED-EFFECTS | Composition/Chaining, Timing/Synchronization | ORDERED_EFFECTS | P01, P14 | yes | no | deferred |
| REDIS-EVAL-LUA-SCRIPTING-REJECTED | Control-Flow, Security-Processing | SELECT_ON_EQUAL | P14, P15 | yes | yes | rejected |
| REDIS-INCR-ARITHMETIC-MEMORY-CELL | Read/Write, Arithmetic/Computation | MEMORY_CELL | P06, P07 | yes | yes | bound |
| REDIS-SETBIT-GETBIT-MEMORY-CELL | Read/Write, I/O and Side-Effect | MEMORY_CELL | P11, P12, P13 | yes | yes | bound |
| REDIS-BITOP-NOT-COMBINE-BITS-DEFERRED | Arithmetic/Computation | COMBINE_BITS | P08, P09 | yes | yes | bound |
| REDIS-STRING-LENGTH-LIMIT-SECURITY | Read/Write, Security-Processing | MEMORY_CELL | P04, P05 | yes | yes | bound |

Totals: 6 bound, 3 deferred, 3 rejected. Verified passages: 16.
Bound contracts: COMBINE_BITS, MEMORY_CELL.
Ground-truth exact matches: 5/6.
Supports Latent IR control flow without host branching: yes.
