# Redis 7.2.12 discovery tracker

Target: Redis 7.2.12 (default loopback server, persistence disabled (--save ''), no modules or scripts).

| Candidate | Taxonomy | Contract | Passages | Predicted | Tested | Status |
|---|---|---|---|---|---|---|
| REDIS-SET-GET-MEMORY-CELL | Read/Write | MEMORY_CELL | P01, P09 | yes | yes | bound |
| REDIS-SET-NX-SELECT-ON-EQUAL | Control-Flow, Security-Processing | SELECT_ON_EQUAL | P01, P02 | yes | yes | rejected |
| REDIS-GETDEL-RELEASE | Control-Flow | RELEASE | P01, P07 | yes | no | deferred |
| REDIS-BITOP-AND-COMBINE-BITS | Arithmetic/Computation | COMBINE_BITS | P08, P09, P10 | yes | yes | bound |
| REDIS-BITOP-XOR-COMBINE-BITS | Arithmetic/Computation | COMBINE_BITS | P08, P09 | yes | yes | bound |
| REDIS-ORDERED-EFFECTS-SET-SEQUENCE | Composition/Chaining, Timing/Synchronization | ORDERED_EFFECTS | P01, P12 | yes | no | deferred |
| REDIS-SETBIT-MEMORY-CELL | Read/Write | MEMORY_CELL | P11 | yes | yes | bound |
| REDIS-INCR-OVERFLOW-SUPPRESS | Control-Flow, Arithmetic/Computation | SUPPRESS_ON_EQUAL | P06, P07 | yes | no | deferred |
| REDIS-EVAL-LUA-SCRIPTING-DISALLOWED | Control-Flow, Security-Processing | SELECT_ON_EQUAL | P12, P13 | yes | yes | rejected |
| REDIS-STRING-LENGTH-LIMIT-SECURITY | Read/Write, Security-Processing | MEMORY_CELL | P04, P05 | yes | yes | bound |

Totals: 5 bound, 3 deferred, 2 rejected. Verified passages: 14.
Bound contracts: COMBINE_BITS, MEMORY_CELL.
Ground-truth exact matches: 5/6.
Supports Latent IR control flow without host branching: yes.
