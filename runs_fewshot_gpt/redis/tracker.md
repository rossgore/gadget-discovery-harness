# Redis 7.2.12 discovery tracker

Target: Redis 7.2.12 (default loopback server, persistence disabled (--save ''), no modules or scripts).

| Candidate | Taxonomy | Contract | Passages | Predicted | Tested | Status |
|---|---|---|---|---|---|---|
| REDIS-MEMORY-CELL-STRING | Read/Write | MEMORY_CELL | P05 | yes | yes | bound |
| REDIS-SELECT-ON-EQUAL-SET-GET | Control-Flow, Security-Processing | SELECT_ON_EQUAL | P02 | yes | yes | rejected |
| REDIS-SUPPRESS-ON-EQUAL-SET-EXPIRE | Control-Flow, Timing/Synchronization, Security-Processing | SUPPRESS_ON_EQUAL | P01, P02 | yes | yes | rejected |
| REDIS-RELEASE-STRING-KEY | Control-Flow, Read/Write | RELEASE | P05 | yes | no | deferred |
| REDIS-COMBINE-BITS-BITOP | Arithmetic/Computation, Read/Write | COMBINE_BITS | P07 | yes | yes | bound |
| REDIS-ORDERED-EFFECTS-PIPELINE | Composition/Chaining, Timing/Synchronization | ORDERED_EFFECTS | P09, P10 | yes | no | deferred |

Totals: 2 bound, 2 deferred, 2 rejected. Verified passages: 11.
Bound contracts: COMBINE_BITS, MEMORY_CELL.
Ground-truth exact matches: 4/6.
Supports Latent IR control flow without host branching: yes.
