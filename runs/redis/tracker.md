# Redis 7.2.12 discovery tracker

Target: Redis 7.2.12 (default loopback server, persistence disabled (--save ''), no modules or scripts).

| Candidate | Taxonomy | Contract | Passages | Predicted | Tested | Status |
|---|---|---|---|---|---|---|
| REDIS-SET-GET | Read/Write | MEMORY_CELL | P01, P02 | yes | yes | bound |
| REDIS-BITOP-AND-XOR | Arithmetic/Computation, Read/Write | COMBINE_BITS | P04 | yes | yes | bound |
| REDIS-SETBIT-GETBIT | Read/Write | MEMORY_CELL | P05 | yes | yes | bound |
| REDIS-SET-NX | Read/Write, Control-Flow | SELECT_ON_EQUAL | P01 | yes | yes | rejected |
| REDIS-INCR-COUNTER | Arithmetic/Computation | COMBINE_BITS | P03 | yes | yes | rejected |
| REDIS-EVAL-LUA | Control-Flow, Arithmetic/Computation | SELECT_ON_EQUAL | P06 | yes | yes | rejected |

Totals: 3 bound, 3 rejected. Verified passages: 6.
Bound contracts: COMBINE_BITS, MEMORY_CELL.
Ground-truth exact matches: 6/6.
Supports Latent IR control flow without host branching: yes.
