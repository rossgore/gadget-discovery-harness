# Redis 7.2.12 discovery tracker

Target: Redis 7.2.12 (default loopback server, persistence disabled (--save ''), no modules or scripts).

| Candidate | Taxonomy | Contract | Passages | Predicted | Tested | Status |
|---|---|---|---|---|---|---|
| MEMORY_CELL | Read/Write | MEMORY_CELL | P01, P03, P05 | yes | yes | bound |
| SELECT_ON_EQUAL | Control-Flow, Security-Processing | SELECT_ON_EQUAL | P02, P11 | yes | yes | rejected |
| SUPPRESS_ON_EQUAL | Control-Flow, Security-Processing, Composition/Chaining | SUPPRESS_ON_EQUAL | P02, P09, P11 | yes | yes | rejected |
| RELEASE | Control-Flow, Composition/Chaining | RELEASE | P02, P09 | yes | no | deferred |
| COMBINE_BITS | Arithmetic/Computation, Read/Write | COMBINE_BITS | P07 | yes | yes | bound |
| ORDERED_EFFECTS | Composition/Chaining, Timing/Synchronization | ORDERED_EFFECTS | P09, P10 | yes | no | deferred |

Totals: 2 bound, 2 deferred, 2 rejected. Verified passages: 11.
Bound contracts: COMBINE_BITS, MEMORY_CELL.
Ground-truth exact matches: 3/6.
Supports Latent IR control flow without host branching: yes.
