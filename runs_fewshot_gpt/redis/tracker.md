# Redis 7.2.12 discovery tracker

Target: Redis 7.2.12 (default loopback server, persistence disabled (--save ''), no modules or scripts).

| Candidate | Taxonomy | Contract | Passages | Predicted | Tested | Status |
|---|---|---|---|---|---|---|
| REDIS-MEMORY-STRING | Read/Write | MEMORY_CELL | P02, P04 | yes | yes | bound |
| REDIS-SETBIT-BITCELL | Read/Write, Arithmetic/Computation | MEMORY_CELL | P07 | yes | yes | bound |
| REDIS-BITOP-AND-XOR | Arithmetic/Computation, Read/Write | COMBINE_BITS | P06 | yes | yes | bound |
| REDIS-SET-EXPIRE-EARLY-EXIT | Control-Flow, Security-Processing | SELECT_ON_EQUAL | P01, P02 | yes | yes | rejected |
| REDIS-EVAL-CLIENT-FLAG-DISPATCH | Control-Flow, Composition/Chaining, Timing/Synchronization | SUPPRESS_ON_EQUAL | P08, P09, P10 | yes | yes | rejected |

Totals: 3 bound, 2 rejected. Verified passages: 10.
Bound contracts: COMBINE_BITS, MEMORY_CELL.
Ground-truth exact matches: 4/6.
Supports Latent IR control flow without host branching: yes.
