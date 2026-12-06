# A count by the walk's stretches, a spike

Thrown-away code that tried the traits of [plan/walk.md](../plan/walk.md) on
records before any engine was built on them: a storage read a stretch at a
time, each stretch answered from what its row keeps of it or from its bytes.
[The report](../reports/walk-count-spike-2026-12-06.md) has what it measured
and what it changed in the plan.

| File               | What it is                                                                                                                                                                                                 |
|--------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `fold-count.patch` | over TinyStore `77eca621`: `walk/fold.rs`, the traits and a run of a fold that answers once; `records/spike.rs`, a source over a stream's rows and a count on it; a block's times read by its header alone |
| `spike.rs`         | the timing: `count` as it is and by the walk, over eight ranges of one stream                                                                                                                              |

```sh
git -C <tinystore> checkout 77eca621 && git -C <tinystore> apply <research>/tinystore/walk-spike/fold-count.patch
# a crate that depends on tinystore by path, features metrics, records and sql, with spike.rs as a bin
cargo run --release --bin spike -- <corpus> api
```
