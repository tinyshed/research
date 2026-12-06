# A count from its rows' own counts, tried on the walk's traits — 6 December 2026

**The code is [walk-spike](../walk-spike/), a patch over TinyStore
`77eca621`, thrown away after the run.** [plan/walk.md](../plan/walk.md)
proposes that a long read passes a storage a stretch at a time and answers
each stretch from what its row keeps of it, or from its bytes. Issue #123 is
the case it names for records: a count that builds every event. This spike
wrote the traits, a source over a stream's rows and a count on it, and ran
both counts over the store #123 was measured on.

| Question                                                          | Answer                                                                                                                   | What follows                                                                                                |
|-------------------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------------|
| What does a count over 14 days of 438,010 lines cost by its rows? | **0.31 ms against 642 ms**, the same number: 859 rows answered by their own count, one block's times read, 17 KiB copied | phase 3's count is worth building; its target of 10 ms was a guess two orders too careful                   |
| Do the two counts agree?                                          | In all sixteen cases, two streams over eight ranges                                                                      | REC-06 can be kept as one test of both paths; holes and a keep's edge inside a block were not in this store |
| Do the plan's traits take a real storage?                         | Yes for a storage of rows with facts; no for sql, whose rows have none                                                   | two layers, and four changes to the traits, below                                                           |

## What it measured

`count` over one stream for a range ending now, as it is and by the walk,
the median of five calls after one, each pair in turn in one process. Raw
output in [data](data/walk-count-spike-2026-12-06.txt).

| Stream     | Range | As it is  | By the walk | Events  | Rows answered by their count | Rows read | Bytes read |
|------------|-------|----------:|------------:|--------:|-----------------------------:|----------:|-----------:|
| `api`      | 30 d  | 643.85 ms |     0.38 ms | 438,010 |                          859 |         1 |     16,758 |
| `api`      | 14 d  | 641.59 ms |     0.31 ms | 438,010 |                          859 |         1 |     16,758 |
| `api`      | 13 d  | 624.22 ms |     0.37 ms | 423,037 |                          836 |         3 |     46,254 |
| `api`      | 7 d   | 194.51 ms |     0.19 ms | 123,129 |                          437 |         1 |     14,898 |
| `api`      | 1 d   |  24.76 ms |     0.17 ms |  13,839 |                          282 |         2 |     28,860 |
| `api`      | 6 h   |   3.51 ms |     0.12 ms |   2,454 |                          266 |         1 |     14,029 |
| `activity` | 30 d  |  81.93 ms |     0.63 ms |  36,592 |                           72 |         5 |    152,311 |
| `activity` | 14 d  |  60.59 ms |     1.06 ms |  21,183 |                           49 |        10 |    276,676 |
| `activity` | 1 d   |   1.38 ms |     0.06 ms |     480 |                           17 |         3 |      3,096 |

A row answered by its count is a block or a head row that lies whole inside
the range and inside its stream's keep, of a segment no delete left a hole
in. A row read is one the range's edge cuts: a block gives its times alone,
read by its own header with no segment's row, and a head row is parsed
whole. `api` keeps 14 days, so its 30 days and its 14 are one read.

`activity` shows the cost of what is not packed: ten of its 59 rows over 14
days are read, 277 KiB of them, and it is the slower of the two at a
twentieth of the events.

## What it did not measure

- **An aggregate by the hour.** Nearly every block of `api` spans about an
  hour, so nearly every one is cut and read: the gain there is the times
  column in place of the event, which this spike did not time.
- **A count with a name, a level or a `where`.** The spike refuses nothing
  and would answer them wrongly; it was called with a range alone.
- **Holes and a keep's edge inside a block.** This store has no segment with
  an erased event, and the range's edge was always its start.
- **Memory.** Nothing was reserved; the pieces of one snapshot were held
  until it ended, 16 MiB at most.
- **Linux.** Windows alone, on a desktop that was not idle.

## What it changed in the plan

1. **Two layers, not one.** sql's rows have nothing a row keeps of them and
   no bytes to read apart from stepping the statement, so sql is no source.
   What sql shares with the others is the layer below: parts waiting, a
   snapshot after another, a reader's turns, the ends. That layer is built,
   `walk/` in TinyStore `77eca621`, with sql's `each` on it. Sources and
   folds stand on it and are for storages of rows with facts.
2. **A source gives its stretches by calling back**, not by returning a
   list: a statement's rows borrow their statement, as records' `walk_rows`
   and sql's own loop already show. A stretch carries what its row keeps and
   a way to read its bytes, called only when the fold cannot answer from the
   first.
3. **What a row keeps of a stretch may be on another row.** A block's count
   is its events only where its segment has no hole, and that is the
   segment's row. The source looked it up once a segment; the fold never saw
   a table.
4. **A place needs an order only inside its source.** The walk compares two
   places for equality, to know where a snapshot may end; the source alone
   seeks by one. The spike's source walked the index from its start to its
   place again, which a real one must seek.
5. **A fold needs its call's range a stream**, since each stream keeps its
   own: it took the range from what the call asked, not from the source.

## Environment and reproduction

- TinyStore `77eca621` with `walk-spike/fold-count.patch`, features
  `metrics`, `records` and `sql`, `--release`; the store opened with
  `background: false`.
- Windows 11 Pro 10.0.26300, AMD Ryzen 7 7700, rustc 1.99.0. One run, on 6
  December 2026, other programs open.
- The corpus is private and not published: a product's `records.db`, 16 MB,
  eight streams; `api` holds 441,759 events in 602 blocks of 734 events and
  56 minutes each on average, and 327 head rows hold 697 events of every
  stream. It is the store issue #123 was measured on.
- `cargo run --release --bin spike -- <corpus> api`, as the spike's README
  has it.
