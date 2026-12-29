# Redis 7.2.12 discovery tracker

Target: Redis 7.2.12 (default loopback server, persistence disabled (--save ''), no modules or scripts).

| Candidate | Taxonomy | Contract | Passages | Predicted | Tested | Status |
|---|---|---|---|---|---|---|
| redis-memory-cell-string-unwritten | Read/Write | MEMORY_CELL | P01, P05 | yes | yes | bound |
| redis-memory-cell-string-last-write-wins | Read/Write, Timing/Synchronization | MEMORY_CELL | P01, P14 | yes | yes | bound |
| redis-select-on-equal-setnx | Control-Flow, Security-Processing | SELECT_ON_EQUAL | P01, P08 | yes | yes | rejected |
| redis-suppress-on-equal-not-satisfiable | Control-Flow, Security-Processing | SUPPRESS_ON_EQUAL | P01, P04 | yes | yes | rejected |
| redis-release-del | Control-Flow | RELEASE | P01, P11 | yes | no | deferred |
| redis-combine-bits-bitop-and | Arithmetic/Computation, Read/Write | COMBINE_BITS | P07, P09, P13 | yes | yes | bound |
| redis-combine-bits-bitop-xor | Arithmetic/Computation, Read/Write | COMBINE_BITS | P07, P13 | yes | yes | bound |
| redis-ordered-effects-sequential-sets | Composition/Chaining, Timing/Synchronization | ORDERED_EFFECTS | P14, P05 | yes | no | deferred |
| redis-fixed-schedule-single-connection | Composition/Chaining | FIXED_SCHEDULE | P14, P02 | yes | no | deferred |

Totals: 4 bound, 3 deferred, 2 rejected. Verified passages: 16.
Bound contracts: COMBINE_BITS, MEMORY_CELL.
Ground-truth exact matches: 4/6.
Supports Latent IR control flow without host branching: yes.
