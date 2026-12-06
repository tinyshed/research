# Long work: one walk for every engine

Proposed 6 December 2026, after issues #123 to #126 and a reading of every
engine by ten auditors the same day. The owner accepted the rule that day and
asked for this book; the book itself waits for his reading. **Nothing here is
built.** No newcomer and no second model has read its calls yet
([Rounds](#rounds)). Its author read it again the same day, asked whether
the mechanism is as universal as it claimed, and wrote
[Where it falls short](#where-it-falls-short), which changed the traits, the
gates and the phases.

It supersedes, where they disagree, the Bounds table and the Pages section of
[api/metrics.md](api/metrics.md), and the plans for 0.14.0 that `limits.rs`
names: pages of a records aggregate's rows, pages of sessions, pages of
`latest`.

## Why

Two programs that run 0.13.1 in production sent timings and copies of their
stores. Both stores are private and stay out of every repository; the issues
say what they hold.

| Issue | What its author saw                                                                         | Cause, read in the code and measured                                                                                              |
|-------|---------------------------------------------------------------------------------------------|-----------------------------------------------------------------------------------------------------------------------------------|
| #126  | an `increase` by the hour into one group takes 94 s where the same split by a label takes 2 | a page shares its budget of decoded samples among the group's series, ends at one bucket, and the next page reads the group again |
| #125  | a timer's percentile over more than 1000 series is a `limit` error                          | a bound on the series a query finds, with no way past it for a percentile                                                         |
| #124  | an ingest of 90,000 samples of one series fails until packing catches up                    | a head holds 16,384 samples; the write refuses rather than wait                                                                   |
| #123  | a count of 440,000 log lines takes a second on two cores                                    | a count builds every event whole, though each block's row says how many it holds                                                  |

What was measured here, on TinyStore `150b8f83`, Windows 11 Pro 10.0.26300,
Ryzen 7 7700, rustc 1.99.0, `--release`, the features `metrics` and `records`
alone, the store opened with `background: false`, the calls made from Rust
with no SDK between. The harness is `.scratch/slowbench` in the TinyStore
checkout, not yet a round: a round takes these again before phase 2 and
moves the harness here.

| Store | Call | Time | Pages |
|---|---|---:|---:|
| #126's, 57 MB, 1424 series of one counter, 10.9 M samples | `increase` every 1 h over 7 days, `by` domain and node, `limit` 100,000 | 0.12 s | 2 |
| | the same `by` category, `limit` 1000 | 3.0 s | 110 |
| | the same into one group, `limit` 1000 | 7.4 s | 159 |
| | one node's 827 series into one group, `limit` 1000 | 3.96 s | 125 |
| | the same without `limit` | 0.048 s | 1 |
| #123's, 438,405 lines in one stream | `count` over 30 days | 0.67 to 0.71 s | |
| | `aggregate` every 1 h | 0.72 s | |
| | `count` of `min_level` error, 27 lines | 0.006 s | |

The last two rows of the first store are one question with one answer: with
`limit` it is 80 times slower, and without `limit` the whole name is past
1000 series and cannot be asked at all. The fold of samples into buckets is
not what is slow. A median of five runs after one warm-up for the second
store, taken twice; one run each for the first.

## What the audit found

Each auditor read one area whole and was told to look for where the
hypothesis fails. The claims marked * were checked in the code afterwards;
the rest are an auditor's reading and were not run.

| Area                        | Verdict                                                                                                                                                                                                                                                    |
|-----------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| metrics, reads              | bounds on work, and pages sized by them*: `group_page` gives each series `decoded_left / count`; `Engine::wide` pages by the same share*; a timer's spread breaks across parts, a member's `+Inf` in another part; `compare` decodes a block once a window |
| metrics, writes and upkeep  | sound: packing, the instruments' write and the exposition run in pieces with their place kept; one hole, a head's 16,384 samples declared outside `limits.rs`* against MET-30                                                                              |
| records, reads              | no bound on work, sums kept between windows; one walker builds every event whole and sorts each window; `blocks.count` and `segment_keys.events` are never asked*                                                                                          |
| records, storage            | a block's row holds its count and its span in a covering index*; a count over 14 days cuts one or two blocks of 602*; an aggregate by the hour cuts nearly all, a block spanning 56 minutes there*                                                         |
| search                      | ranking by words and the depth of 1000 are right; a hybrid search's pages past a hundred hits reorder*; a term filter holds every document of its key with no bound on memory*; 32 words and 64 prefixed words cut silently                                |
| sql                         | sound: SQLite is the executor; `each` is the model for this book; `list` drops rows that tie on a last order column that is not unique*                                                                                                                    |
| kv, config, locks, channels | sound; a page is 1000 keys with no reservation of the store's memory*                                                                                                                                                                                      |
| blobs                       | sound: a directory's scan is the best walk in the code; a write that must evict past 10,000 files fails by a bound `limits.rs` does not hold                                                                                                               |
| jobs                        | sound: claiming is a seek; a list by state filters in Rust after it fetches; `ahead` stops at 10,000 honestly                                                                                                                                              |
| backup, replication         | sound: streamed, and a copy catches up in pieces with its place kept; an entry past 1 GiB is written and then read as corrupt*, no layer above checked                                                                                                     |
| wire, SDKs, command line    | `metrics.aggregate` is a download under credit already, its page computed whole first; every SDK gathers a download before it gives it; `next` of a plain list is public and right                                                                         |

A block of a series written every minute spans four hours (`ladder.rs`)*, so
a bucket of an hour never takes a block from its summary: #96 from the other
side.

**The disease is not everywhere.** It is in metrics' reads and in part of
search. What every engine shares is the reason it could happen: long work is
written by hand, once an engine and sometimes once a call. The code holds
about ten such walks and no two share a line:

| Walk                        | Where                                          | Keeps between pieces               | Stops at a cancel | Reserves memory |
|-----------------------------|------------------------------------------------|------------------------------------|-------------------|-----------------|
| a statement's rows, `each`  | `sql/walk.rs`                                  | the last key; a queue of two parts | when dropped      | a part          |
| a group past 1000 series    | `metrics/counting.rs`, `wide_parts`            | the group's buckets                | yes               | yes             |
| a comparison's wide group   | `metrics/counting/windows.rs`                  | each window's buckets              | yes               | yes             |
| a read's windows, a count's | `records/read.rs`, `ahead.rs`                  | the next edge; a count's sums      | in SQLite only    | a window        |
| a folder's scan             | `blobs/directory/walk.rs`                      | a place in the list                | yes               | constant        |
| a copy catching up          | `replication/serve.rs`, `Sending`              | a segment and an offset            | by its link       | a turn          |
| merges, purges, rebuilds    | `search/merge.rs`, `purge.rs`, `rebuild.rs`    | a key, `copied_through`            | between steps     | a step          |
| a bucket's count, a reseal  | `kv/bucket.rs`                                 | the last key                       | no                | no              |
| the instruments' write      | `metrics/flush.rs`                             | a slot                             | no                | a piece         |
| packing, expiry, eviction   | `pack.rs`, `maintain.rs`, `engine::in_batches` | a cursor                           | no                | varies          |

So the five things a long call must decide are decided again by whoever
writes it: what to read, how long a snapshot lasts, what it holds and what
bounds that, how the answer leaves, and how it says it was cut or stopped.
Each recent issue is one of those five decided badly in one place.

The count of what that cost, by an auditor's reading of the log and the
issues: about 50 of the 370 `feat` and `fix` commits since v0.1.0 are about
a bound, a page, parts or a silent cut, and 19 issues. The code holds about
143 bounds a caller can meet:

| What a bound limits | Bounds | Under this book |
|---|---:|---|
| work: series found, samples decoded, rows walked | 9 | gone, but where an answer says it stopped counting |
| work and memory at once | 12 | gone, their memory the store's |
| the size of an answer | 13 | gone as errors: an answer is whole within memory, or a stream |
| memory, each by a constant of its own | 24 | one: the store's memory, reserved in bytes |
| one value, one message, one write | 62 | stay |
| a format's invariant | 22 | stay; no caller meets them |

`limits.rs` holds 39 of them. The gate of `d6f1d4a3` sees those alone, and
asks of each only that it says a way past it.

Prometheus and VictoriaMetrics do bound a query, by what it holds and by how
long it runs: Prometheus by the samples in memory at once and a timeout, and
at most 11,000 points a series in an answer; VictoriaMetrics by a duration of
30 s, 10⁹ samples a query, and the series a query finds, once 300,000 and
now worked out from the machine's memory. Their defaults were read from
their documentation and commits on 6 December; the defaults of Prometheus'
two flags are from memory and unverified. TinyStore's 1,048,576 samples and
1000 series are of another kind as much as another size: a bound on work,
where theirs are on memory and time.

## The rule

Accepted by the owner on 6 December.

1. **A call has no bound of its own on its work, its memory or its answer.**
   What it holds it reserves from the store's memory, in bytes, and waits
   for with the store's patience. What it does is cancellable and may be
   given a deadline. The one refusal for size is the store's memory, by its
   name, with what was wanted and what the store has.
2. **Long work runs in pieces inside the core,** its sums kept between the
   pieces, each piece a short read or a short write. A caller never splits a
   question to get it answered.
3. **A page's size is the answer's, never the work's.** A list in an index's
   order pages by its key, as it does now. A computed answer, an aggregate,
   a count by groups, a ranking, is given whole or as a stream; a page of
   one is `limit` items of the answer, and what it cost to compute is not
   what ends it.
4. **Before it reads, the core decides for each stretch:** pass it over,
   answer it from what its row keeps of it, or read the columns the call
   asked and no others. Once a storage, not once a call.
5. **The caller is told what it was given.** An invariant already, kept by
   hand until now: an answer shorter than what there is carries `next`, or
   says it stopped counting, `atLeast`. No list is cut without a word.
6. **Upkeep says how far behind it is,** and a write that needs it waits
   for it rather than fail.
7. **What a call costs is a test, not an error.** The bounds on work leave
   production and stay in the suites: each read call is run at two sizes,
   and what it read must grow with what it was asked, never with what it
   passed over or with the pages before it.

What stays bounded, and why each is honest:

- One value, one message, one write: a key's value, an event, a job, a
  document, a call's samples. `limits.rs` keeps these and nothing else.
- The exact percentile of a gauge holds every sample of its bucket, 8 bytes
  each, from the store's memory. Past it the error names the store's memory,
  and the way on is an estimate asked for, not a page.
- `top` and `distinct` over more values than memory holds: the same. A spill
  to a temporary table, as a folder's scan keeps its names, is later work.
- A ranking's depth: a search's best thousand. The way past is a cursor
  that goes on after a score, not an offset, and is its own book.
- A job's place in its queue, a search's total: no index counts them, so
  they stop at 10,000 and say `atLeast`. An answer, not an error.
- SQLite's one writer: a long write is still cut into commits. The core
  cuts it, and the program does not see it.

## Calls

What a program writes hardly changes; what changes is what fails.

```ts
// #126: one number an hour for a name of any number of series, no limit asked
const { groups } = await store.metrics.aggregate({ name: 'vpn_bytes_down_total', since: '90d', every: '1h', op: 'increase' })

// #125: a timer's median over 2292 series
const { groups: [lms] } = await store.metrics.aggregate({ name: 'moodle_call', since: '7d', op: 'p50', estimate: true })

// #124: a week of one gauge, one call a hundred thousand samples
for (let i = 0; i < times.length; i += 100_000) await store.metrics.ingest({ name: 'temperature', kind: 'gauge', times: times.subarray(i, i + 100_000), values: values.subarray(i, i + 100_000) })

// #123: the same call, answered from the blocks' rows
const lines = await api.count({ since: '14d' })

// a page is what it says: 500 buckets, and next for the rest
const page = await store.metrics.aggregate({ name: 'requests_total', since: '1y', every: '1m', op: 'rate', limit: 500 })

// a deadline, where a program wants one: the signal every call under it reads
const hour = await withSignal(AbortSignal.timeout(2_000), () => store.metrics.aggregate({ name: 'cpu', since: '1h', op: 'p99' }))
```

```python
traffic = await store.metrics.aggregate(name="vpn_bytes_down_total", since="90d", every="1h", op="increase")
lms = (await store.metrics.aggregate(name="moodle_call", since="7d", op="p50", estimate=True)).groups[0]
lines = await api.count(since="14d")
page = await store.metrics.aggregate(name="requests_total", since="1y", every="1m", op="rate", limit=500)
async with asyncio.timeout(2):
    hour = await store.metrics.aggregate(name="cpu", since="1h", op="p99")
```

```go
traffic, err := metrics.Aggregate(ctx, store, metrics.Query{Name: "vpn_bytes_down_total", Since: 90 * 24 * time.Hour, Every: time.Hour, Op: metrics.Increase})
lines, err := api.Count(ctx, records.Query{Since: 14 * 24 * time.Hour})
ctx, stop := context.WithTimeout(ctx, 2*time.Second) // a deadline is the context's, as it is now
```

```rust
let traffic = stats.query().name("vpn_bytes_down_total").since(DAY * 90).every(HOUR).aggregate(Op::Increase)?;
let lms = stats.query().name("moodle_call").since(DAY * 7).estimate().aggregate(Op::Percentile(50.0))?;
let lines = api.list().since(DAY * 14).count()?;
let hour = CancellationToken::timeout(Duration::from_secs(2)).run(|| cpu.aggregate(Op::Percentile(99.0)))?;
```

- **Without `limit`** an aggregate, a read, a comparison answer whole,
  whatever they read on the way. They fail `limit` only by the store's
  memory: `limit: "store memory"`, `wanted`, `bound`, as that error reads
  today.
- **With `limit`** a page holds `limit` samples or buckets, fewer only on
  the last. `next` and `after` keep their meaning and their bytes; a cursor
  a release before wrote goes on. [A page of a computed
  answer](#a-page-of-a-computed-answer) says what a page then costs.
- **`series`, `bytes read`, `samples decoded`** are no longer the names of
  any error. `answer` stays as the most a page may ask, 100,000, `invalid`
  past it as now.
- **A percentile of a timer or a histogram** adds its members' counts in
  whatever parts the core reads them, and ranks once. A gauge's exact
  percentile holds its bucket's samples from the store's memory.
- **`ingest`** of a series whose head is full wakes packing and waits for
  it, with the store's patience, then goes on. See [Open](#open) for what
  one call may still carry of one series.
- **A records aggregate and `sessions`** answer whole past 10,000 rows,
  within the store's memory. No pages are added to them.
- **`latest`** answers every series a query finds, a part at a time inside
  the core.
- **A deadline** is what each language cancels a call by today: Rust's
  `CancellationToken::timeout`, the SDK's `withSignal` in TypeScript, a
  cancelled task in Python, Go's context. That TypeScript's and Python's
  metrics and records calls stop the core's read on it was not verified for
  this book; phase 6 tests each. What is new is that every long call looks
  at it between pieces, and that a server may be given one for its remote
  clients ([Open](#open)).

## The walk

One module at the root, `crates/tinystore/src/walk/`, behind `store`: what
two engines would both write goes to the root, and engines still import
nothing of one another. Its name is the word the code already uses, in
`sql/walk.rs`, `blobs/directory/walk.rs` and records' `walk`.

An engine says what its storage is, once. A call says what it makes of the
stretches. The walk owns everything between.

```rust
/// A storage a walk reads: a series' blocks and head, a stream's rows, a statement's rows.
pub(crate) trait Source: Send + Sync + 'static {
    /// Where a walk stands, in the order it reads: a series and a time, a time and an arrival, a key.
    type Place: Clone + Ord + Send;
    /// What a fold asks the source to leave out: a range, the columns it reads, the names it counts.
    type Want;
    /// What a stretch's row keeps of it, read from the index alone: its span, its count, its summary.
    type Kept;
    /// A stretch's bytes, copied out of the file and not yet decoded.
    type Piece: Send;

    fn file(&self) -> &sqlite::File;

    /// The stretches from `from` on that `want` does not rule out, each with what its row keeps,
    /// while `room` has rows and time; and where the walk goes on, none at the end.
    fn stretches(&self, snapshot: &Connection, from: Option<&Self::Place>, want: &Self::Want, room: &mut Room)
    -> Result<(Vec<Stretch<Self>>, Option<Self::Place>)>;

    /// Copies the columns `want` names of the stretches a fold could not answer from what they keep.
    fn read(&self, snapshot: &Connection, asked: &[Stretch<Self>], want: &Self::Want, room: &mut Room)
    -> Result<Vec<Self::Piece>>;
}

/// What a call makes of a source's stretches: a count, an aggregate's groups, a list's page.
pub(crate) trait Fold<S: Source>: Send {
    /// What one stretch comes to: a count, a bucket's exact sums, a spread's counts, a page of rows.
    type State: Send;
    /// What the program takes while the walk goes on; `()` for a fold that answers once.
    type Part: Send;
    type Answer;

    fn want(&self) -> S::Want;
    /// A stretch's state from what its row keeps, when that is enough: a block inside one bucket,
    /// a block inside the range. None, and the walk reads the stretch.
    fn kept(&self, kept: &S::Kept) -> Option<Self::State>;
    /// A stretch's state from its bytes, decoded outside the read.
    fn fold(&self, piece: S::Piece) -> Result<Self::State>;
    /// Joins a stretch's state into what the walk holds, in the order of their places,
    /// growing `held` by what it keeps.
    fn join(&mut self, state: Self::State, held: &mut Reservation) -> Result<()>;
    /// A part that is whole now: a group whose last series was joined, a page of rows.
    fn give(&mut self) -> Option<Self::Part>;
    fn finish(self) -> Result<Self::Answer>;
}
```

**A state is the unit, not a row.** A stretch folds to a state by itself,
and states join in order. Four things then need no code of their own:

- **Answering from what a row keeps** is `kept`: a block's summary is a
  bucket's state written when the block was packed, a block's `count` is a
  count's state. A rollup, later, is more states kept, and no new read path.
- **Parts of a wide group** are states joined: `Engine::wide` is the walk.
- **Reading ahead on several threads** is `fold` run on each, `join` in
  order on one: what `records/ahead.rs` does for records alone.
- **`explain`** is `stretches` and `kept` with no `read`: what a call would
  pass over, answer from rows and copy, counted by the walk itself, where
  `explain.rs` keeps a second copy of the buckets' logic today.

`counting.rs` is this already, by other names: `Open` is a series' bucket,
`Joined::join` joins it, `add_block` takes a block from its summary. The
trait gives the three a place, and gives every other fold the same three.

The walk itself is `sql/walk.rs` made to carry states as well as a place.
It keeps that file's two ends: a reader that runs on the store's pool, and
the program's end, which waits, or takes with a wake.

| What                | The walk does                                                                                                                                         | Was                                                                  |
|---------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------|----------------------------------------------------------------------|
| a read              | one snapshot while its time lasts, 5 s, looked at each stretch; then the next, from the place it stood at ([Open](#open) has the other choice)        | each engine's own; `each` looks only as a part fills                 |
| decoding            | in `Fold::fold`, after the bytes are copied                                                                                                           | the invariant of AGENTS.md, kept by each engine                      |
| memory              | reserves a read's room with `reserve_for_read` and the store's patience; the fold grows its own reservation; past the store's memory, `limit`         | per-call constants, or nothing, as kv's page                         |
| a turn              | after each read its reader goes to the back of the pool's queue; no more than half the pool's sixteen threads read for walks at once                  | a call holds its thread to its end, which a bound on work kept short |
| cancel and deadline | `cancel::check` between stretches; SQLite's progress handler inside a statement                                                                       | metrics between series, records in SQLite only, kv never             |
| the answer          | a fold with parts fills a queue of two, as `each`; one without is run to `finish`                                                                     | a page computed whole, then cut                                      |
| the wire            | parts go as a download's `DATA` under credit, the next read on a `CREDIT`                                                                             | `sql.query` so; `metrics.aggregate` sends a finished page            |
| counters            | stretches passed over, answered from rows, read; bytes; snapshots: for `explain`, the store's own metrics and the gate of [what a call costs](#gates) | `explain.rs` apart                                                   |

A turn is new and is owed to the rule itself. With no bound on work a call
may run for minutes; sixteen of them would hold every thread of the pool,
and a `get` over the wire would wait behind an aggregate. So a walk yields
after each read, and walks are held to half the pool.

What a source owes the walk, each with a test every source runs:

- **Each item once.** What upkeep moves between two snapshots, a head's
  samples into a block, a head row into a segment, is found once and at the
  same place: upkeep moves in one commit, and a place is an item's own
  order, never a row's id.
- **A place goes on.** `stretches` from a place gives nothing before it.
- **Room is kept.** A source copies no more than `room` holds but for one
  item that alone passes it, which is then the store's memory to refuse.
- **Kept is exact.** A state from `kept` equals the state `fold` gives of
  the same stretch, bit for bit, or `kept` gives none: holes a delete left,
  a keep's edge, a version that kept less.

### Finding comes first

An aggregate gives a group once its last series is joined, so its series
come ordered by group, and that order is known only once every series the
query finds has its labels read: a phase before the walk, `find_every`
today. It holds a series' id and its group's key, from the store's memory:
a hundred thousand series by a label of twenty bytes is a few megabytes,
ten million is the store's memory to refuse. A fold with one group, or with
none, skips it and walks by id.

### A page of a computed answer

`limit` and `after` stay on `read`, `aggregate` and a comparison's groups,
and a cursor stays a place the program may keep for a week. So a page is a
walk of its own, from the cursor's place: the groups from the cursor's on,
the first one's buckets from the cursor's time, and it stops when the fold
has given `limit` buckets. Nothing is shared out and no bound ends it early.

What a page costs is then what it asked: the stretches of its groups'
series over the span of its buckets, and one seek a series. Many small
pages of one wide group pay that seek each time, 1424 seeks a page for
#126's name: said plainly here, since it is the shape #126 had by accident
and a program would now have by asking for it. Two things keep it from
mattering: a call without `limit` is one walk, and an SDK's walk of pages
asks without `limit` once phase 6 gives it a download as it comes. A walk
kept alive between two pages of one connection, found again by its cursor
and dropped when idle, is a later saving, not a promise.

### Sources and folds

| Engine  | Source                                    | Place              | Folds                                                                                                                                                        |
|---------|-------------------------------------------|--------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------|
| sql     | a statement's rows                        | its key's values   | rows (`each`, `list`)                                                                                                                                        |
| metrics | the series a query finds, blocks and head | a series, a time   | samples (`read`); buckets (`aggregate`, a group a part); spread (a timer's percentile); values (a gauge's); windows (`compare`, one pass); newest (`latest`) |
| records | a stream's head rows and blocks           | a time, an arrival | events (`list`, `poll`); count; rows (`aggregate`); top; largest; sessions                                                                                   |
| kv      | a bucket's cells                          | a path             | entries (`list`, reserved in bytes); count                                                                                                                   |
| jobs    | a queue's rows                            | next, id           | jobs (`list`, a state found by its index)                                                                                                                    |
| blobs   | a set's files                             | a path             | files (`list`); usage                                                                                                                                        |

What a metrics aggregate becomes:

```text
find the series, order them by group ─► for each stretch of them:
    a block inside one bucket ─► kept: its summary, no payload copied
    a block before the range  ─► kept: its last sample
    any other                 ─► read: its payload, folded to its buckets
─► join each series into its group's buckets ─► a group whose last series came is a part
```

Memory is the buckets of the group being joined, 512 bytes each as
`counting.rs` counts them, and one read's bytes. #126's question holds 380
buckets, about 190 KiB, for 10.9 million samples. A timer's spread keeps,
beside its buckets, each member's `+Inf` count a bucket until the member's
last bound came, so that stretches cut by id no longer part a member from
it.

What a records count becomes:

```text
the rows of the range, by the covering index ─►
    a block inside the range, no hole, inside its stream's keep ─► kept: its count
    a block the range's edge, a hole or keep cuts               ─► read: its times alone
    a head row inside the range                                 ─► kept: its count
    a head row the range cuts                                   ─► read whole, as now
```

An aggregate by a field reads the times and that field's column; one by
name, the times and the names. An event is built only for a call whose
answer is events. REC-06, a count finds what a list finds, is "kept is
exact" for records, run over holes, a keep's edge, a merged segment and
v0.1.0's blocks.

## Limits

`limits.rs` keeps three kinds and can hold no other:

```rust
pub struct Limit { name: &'static str, bound: u64, kind: Kind }   // fields private, read by name() and bound()

pub enum Kind {
    /// One value, one message, one write: a caller makes it smaller or puts it elsewhere.
    Item,
    /// A format's invariant, which no caller meets but through damage.
    Format,
    /// What the program's options set: the store's memory, a name's series, a set's size.
    Option,
}
```

- A `Limit` is made by the functions of `limits.rs` alone, so one declared
  in an engine does not compile. The head's samples, a set's bytes and the
  others an engine holds privately move there or go.
- The test of `d6f1d4a3` asks of every bound its kind, and of `WAYS` one of
  `item:`, `format:`, `option:`. `page:`, `parts:`, `later:` and `memory:`
  are no longer ways: a bound that needed one is a bound this book removes.
- **Gone:** `QUERY_SERIES`, `QUERY_BYTES`, `QUERY_SAMPLES`,
  `AGGREGATE_ROWS`, `SESSIONS`, `COUNT_BYTES`, `SESSION_BYTES`,
  `FILTER_ROWS`, `MIRROR_ROWS`'s memory, compare's 1000 windows.
  `QUERY_ANSWER` becomes the most a page asks.
- **Kept as answers that say so:** a job's `ahead` and a search's `total`
  at 10,000.
- **Kept as items:** every `*_BYTES` of one value, one event, one job, one
  document; an ingest's and a `set_many`'s one write; a message.

**One call's share.** The store's memory alone would make a refusal depend
on the neighbours: the same question answered at noon and refused at one,
where a bound on work at least refused it always. So one call holds a share
of the store's memory at most, a quarter unless the program says: a
question that fits alone always fits, and four large ones run at once. It
is one number, in bytes, an option's kind.

## Gates

The rule is kept by what fails, not by who reviews. Each is a script or a
test of about twenty lines beside `just contracts`:

| Gate                    | Fails when                                                                                                                                                                                                                                                      | Keeps                                                             |
|-------------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|-------------------------------------------------------------------|
| a bound's kind          | a `Limit` is declared outside `limits.rs`, which does not compile, or has a way that is none of the three                                                                                                                                                       | rule 1                                                            |
| what a call costs       | a read call, run on a store and on one four times as large, read more of what it was not asked for, a page read what the pages before it did, or what it read of what it was asked grew by more than four times and a tenth; counted by the walk's own counters | rule 7; #126 and #97 are this test failing                        |
| what a fold holds       | a fold run under a counting allocator, as `metrics_memory` runs an ingest, held more than it reserved and a constant                                                                                                                                            | rule 1: a fold that under-reports is a leak the budget cannot see |
| a scan outside the walk | in the suites, a statement run outside `walk/` reports through SQLite's own counters, `sqlite3_stmt_status`, that it stepped a full scan or more steps than a point read has                                                                                    | rule 2; jobs' list by state and kv's count fail it today          |
| a list's shape          | in `crates/protocol`, a method whose answer holds a list is not one of: paged, with `next`; a download; bounded by a named item                                                                                                                                 | rule 5, in every SDK at once                                      |
| every call is in        | a read method of the `.wire` schema has no entry in the cost gate's table                                                                                                                                                                                       | that a new call cannot go around the others                       |

The `.wire` schema is the one inventory of every call of every SDK, the
command line and MCP, so the last two rows reach them all.

## Upkeep

Packing in metrics and records, expiry in kv, blobs and jobs, search's
merges: each is a walk that writes, a short commit a piece, its place kept.
They register through one call in place of `Host::every` alone:

```rust
/// Background work in pieces: `work` does one and says what is left.
fn upkeep(&self, name: &str, period: Duration, work: impl FnMut() -> Result<Left> + Send + 'static) -> Result<Upkeep>;

pub struct Left { pub behind: u64, pub more: bool }   // rows, samples or bytes not yet done

impl Upkeep {
    /// Wakes the work and waits until `enough` holds of what it left, the store's patience at most.
    pub(crate) fn wait(&self, enough: impl Fn(&Left) -> bool) -> Result<()>;
}
```

- `tinystore_upkeep_behind{engine, work}` is a gauge of the store's own
  metrics, and `tinystore status` prints it: a product's finding that "nothing
  says how far behind packing is" for records, and the same unseen backlog of
  expired keys in kv.
- A metrics ingest that finds a head full calls `wait`. With `background:
  false` it runs the work itself, as a test's `maintain` does.
- `engine::in_batches` and each engine's own batch and cursor constants
  become this.

## Where it falls short

Read again by its author, against the claim that one mechanism closes
everything. It does not, and saying where is part of the book.

**It is one family, not every call.** The walk is for reads that pass over
many stored things in an order and fold them. It is not:

- **A ranking.** A search's best thousand is found by passing postings
  over by their bounds, which no fold in an order does. Search keeps its
  own executor and takes two rules alone: memory reserved in bytes, and no
  silent cut.
- **A write that must be whole.** `set_many`, an ingest, a mirror's commit
  promise one write. Rule 2 does not reach them: a write is either one
  commit, bounded as an item, or pieces with a place kept that a crash may
  leave half done, and which of the two is its contract's to say. Upkeep is
  the second kind. A bulk write the program wants whole and large is not
  solved here.
- **A question asked again every few seconds.** A dashboard's aggregate is
  computed from the stretches each time. The walk makes its cost follow
  what it asks; only states kept ahead make it less, and the trait leaves
  the door for them, `kept`, without building any.
- **Two sources at once.** Events "of the users in this table", a search
  filtered by a statement: the smaller side is read first into memory and
  the walk filters by it. Honest, bounded by the store's memory, and no
  join.

**What the first draft got wrong, and what changed.**

| The draft                                | What is wrong with it                                                                                                          | Now                                                                 |
|------------------------------------------|--------------------------------------------------------------------------------------------------------------------------------|---------------------------------------------------------------------|
| a fold takes a piece and gives an answer | answering from a row, parts of a wide group, threads and `explain` would each be written beside it, four more hand-made things | a stretch folds to a state, states join; the four are the same call |
| planning inside `read`                   | not testable alone, and `explain` would copy it again                                                                          | `stretches` apart from `read`; `kept` is the fold's                 |
| a snapshot a piece                       | an answer under a second, one moment today, would be none                                                                      | one snapshot while its time lasts, the next after                   |
| no bound on work                         | sixteen long calls hold the pool against every point read                                                                      | a turn after each read; walks held to half the pool                 |
| the store's memory as the one bound      | a refusal by the neighbours' load; a fold that under-reports unseen                                                            | one call's share; the allocator's gate                              |
| "a page is `limit` items"                | did not say a page is a walk again, with a seek a series                                                                       | said, with its cost and what keeps it small                         |
| gates by a list of files                 | a hurried change adds its file to the list                                                                                     | SQLite's own counters in the suites; the schema as the inventory    |
| the rounds as the proof of speed         | a round is run by hand, and the next #126 comes between two                                                                    | what a call costs is a test at two sizes, in CI                     |
| metrics' reads replaced in one phase     | three thousand lines that keep bits, `partial`, `gap`, `fill` and the empty pages' rules                                       | the old path kept one release as the suites' oracle                 |

**What may still be wrong.**

- **The traits are drawn from three walks and tried on none.** Phase 1 ends
  with sql on them and a spike of metrics' and records' sources behind
  them, and the traits are accepted after that, not before.
- **States that do not join.** `top` needs every count before it knows the
  first, an exact percentile every value, sessions the event before a gap:
  each joins only by keeping what memory allows. The trait takes them; the
  store's memory is what stops them.
- **Finding first** holds every found series' group in memory. Ten million
  series under one name is refused there, by the store's memory, where
  1000 were refused before: better by four orders, not unbounded.
- **Not one moment past 5 s.** An answer that takes longer is of several
  snapshots, as pages are today: the range's end and the clock are fixed at
  the first, a series is of one. A sample written late, behind a place the
  walk has passed, is not seen; retention moves only what the fixed clock
  already cut.
- **The budget is not the process's memory.** What an SDK decodes into its
  own heap is beside it, and a program in 512 MiB with a store of 256 holds
  both.
- **A share and a turn are numbers again:** a quarter, a half. They are an
  option's kind, in one place, and a program can say them; they are still
  two knobs a store did not have.

## Contracts and invariants that move

| Id              | Says now                                                                                | Would say                                                                                                                        |
|-----------------|-----------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------------------------------------------|
| MET-07          | a read is bounded before it starts: samples, bytes, blocks, series                      | a read holds no more of the store's memory than it reserved, and fails `limit` by that name alone; a plan says what it will read |
| MET-17          | a page stops before `limit` or any bound of a query; one bucket past a bound is `limit` | a page holds `limit` items but the last; no bound of work ends it                                                                |
| MET-20          | pages go past 1000 series a group at a time; a percentile's group past them is `limit`  | an aggregate reads any number of series, of any `op`                                                                             |
| MET-30          | an ingest of up to 100,000 samples is one write                                         | as decided in [Open](#open)                                                                                                      |
| MET-34          | a comparison's groups paged past the series one query finds                             | as MET-20                                                                                                                        |
| REC-06          | a count finds what a list finds                                                         | unchanged, and kept by the test of "kept is exact"                                                                               |
| JOB-25, SRCH-18 | `ahead` and `total` to 10,000, then `atLeast`                                           | unchanged                                                                                                                        |
| SQL-13          | a walk without a unique key fails `limit` past one snapshot                             | unchanged; the snapshot's time looked at a row                                                                                   |
| KV-13           | a page ends before the value that passes its bytes                                      | unchanged; a page reserves them of the store's memory                                                                            |

In TinyStore's AGENTS.md, in the commit that makes each true:

- "A query is bounded before it starts, and the bound is not the answer's
  size. Decoded samples, payload bytes, blocks and series are separate
  budgets" becomes: a query holds what it reserved of the store's memory and
  nothing else bounds it; what it reads is counted, told by `explain`, and
  held to its shape by a test.
- "What a query sees is blocks and the head from one snapshot" becomes:
  from one snapshot while the query lasts under 5 s; past it, each series
  is.
- "A read transaction covers fetching the bytes, not the query" stands, and
  the walk is where it is kept.
- "The caller is told what it was given" stands, and gains its gate.
- "Only the store starts threads": unchanged; a walk runs on the pool.

## What this does not close

- **Asks for features.** #122, a percentile of a records field, becomes one
  fold and no new read path; #120, #109, #111 are their own books.
- **The cost of one stretch.** A block of a minute's series spans four
  hours, so an hour's bucket decodes it: #96 stays open, and its answer is
  a round, a finer state kept or a block cut finer, not this book.
- **A timer writes every series every 15 s,** unchanged ones too: the 2292
  series of one timer in #125. A form of its own, later.
- **Found on the way, each its own fix:** sql's `list` and ties on its last
  order column; a replication entry past 1 GiB; search's silent cuts at 32
  words and 64 prefixed words; the command line's first 1000 keys.

## Phases

Each ends with its gate; phases 2 and 3 are the releases the issues wait
for and do not wait for one another.

| Phase | What                                                                                                                                                                                                                                                                            | Gate                                                                                                                                                                                                           |
|-------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| 0     | `Limit`'s kinds and its private fields; every bound an engine holds moved to `limits.rs`; the silent cuts given a word; the fixes found on the way. No format, no call changes                                                                                                  | the bound's kind; a list's shape                                                                                                                                                                               |
| 1     | `walk/` at the root from `sql/walk.rs`; `each` on it, unchanged to a program; a turn; the gates of cost, of what a fold holds and of a scan outside the walk, on sql. A spike of metrics' and records' sources behind the traits, thrown away                                   | sql's suites as they are; a source's four duties on a source of the test's own. **The traits are accepted here**                                                                                               |
| 2     | metrics: the series source, the folds of buckets, spread, values, windows and newest; `group_page`'s share, `wide` and compare's copy of it removed; `explain` from the walk's counters. The present `take` and `Counting` kept one release, in the suites alone, as the oracle | generated stores, the walk's answer equal to the oracle's bit for bit within the old bounds; MET-17's pages joined equal the whole; the cost gate on every metrics read; a round on #126's store; #125's repro |
| 3     | records: the rows source; count, rows, top, largest and sessions on columns; counts from rows                                                                                                                                                                                   | "kept is exact" over every block version; the cost gate; a round on #123's store                                                                                                                               |
| 4     | upkeep: `Left`, the gauge, `wait`; an ingest that waits                                                                                                                                                                                                                         | #124's repro in one loop without a retry; a backlog seen in `status`                                                                                                                                           |
| 5     | kv's page reserved in bytes; jobs' list by state from its index; search's filter and prefixed words reserved in bytes; kv's and blobs' own walks moved onto the walk                                                                                                            | each under the gate of a scan outside the walk                                                                                                                                                                 |
| 6     | the SDKs give a download as it comes; records' aggregate a download on the wire; each SDK's deadline tested against a long call                                                                                                                                                 | each SDK's suites; a `wire-change`                                                                                                                                                                             |

Phase 2 changes what MET-07, MET-17 and MET-20 promise, so it is marked `!`
and goes out in 0.14.0. It changes no byte of `metrics.db` and adds no step
to its migrations.

What the rounds of phases 2 and 3 are expected to show, guesses from the
measurements above and there to be refuted: #126's one group over 17 days
within twice its split by a label, 0.36 s today; an aggregate over ten
million samples within 1 MiB of the store's memory; #123's aggregate by the
hour under a fifth of today's. Its count over 14 days, guessed at under
10 ms, took 0.31 ms in the spike.

## Built

**6 December, the first of phase 0**, tinystore's `cd8c5595`: every bound
declared in `limits.rs` with its kind, and none made elsewhere.

- `Limit` keeps `name` and `bound` public and gains a private kind, so a
  `Limit { .. }` outside `limits.rs` no longer compiles; `at` gives a
  declared bound the number an option set or a connection agreed. The 36
  places in 25 files that built one by hand use it. No error changed a
  word, a name or a number.
- The 22 bounds an engine held privately are declared there, the head's
  16,384 samples of #124 among them, in a list of their own beside the 39
  every SDK exports. They are not in `testdata/wire/limits.json` yet: that
  is an `api-change` of four SDKs, left for its own commit.
- The kinds are eight, not the book's three, since the bounds the book
  removes are still there: item, format, option, alive, time, and the three
  that only leave, memory, answer and work. The book's three are what is
  left once phases 2 to 5 land; alive and time, a lock's waiters and a
  transaction's five seconds, are two the book had not named and keeps.
- A test holds the list of the twelve bounds of the leaving kinds and fails
  on a thirteenth: `series`, `bytes read`, `samples decoded`, `answer`,
  `aggregate rows`, `sessions`, `count bytes`, `session bytes`, `filter
  rows`, `bytes of a call's rows`, `mirror rows`, `file bytes on a copy`.
  Proved by making the head's samples a bound on work for a moment.
- Checked on Windows 11: `just quick`, 2343 of the library's tests and 1917
  of Bun's; clippy with each of thirty of CI's feature sets alone. Three
  sets CI does not run, `replication` alone, `sql,wire` and
  `blobs,replication`, fail clippy in files this did not touch, as they did
  before.

Left of phase 0: the bounds a private constant holds without a `Limit`,
`MAX_AHEAD`, `MOST_COUNTED`, a page's 1000 keys and their like; the silent
cuts given a word; the rule of a list's shape in `crates/protocol`; the
fixes found on the way.

**6 December, the first half of phase 1**, tinystore's `77eca621`: the walk
at the root, and sql's `each` on it.

- `crates/tinystore/src/walk/` holds what `sql/walk.rs` held that knows no
  SQL: the parts waiting, two ahead of the program; a snapshot after
  another, the next begun once the program has room; the program's end,
  which waits or takes with a wake; the ends, a store closed under the walk
  among them. What a walk reads is its `Reads`: a snapshot at a time, with
  what it carries to the next. `sql/walk.rs` keeps the statement, its
  columns and its key, and is the first `Reads`.
- **A turn** is built: a reader whose snapshot ended with more to read goes
  to the back of the pool's queue. Before, it read on on its thread, the
  wire's own when the wire began the walk.
- Nothing a program sees moved: sql's six tests of `each` pass as they
  were, with the library's 2349 and Bun's 1917; the walk has six of its own
  on a read of the test's, the turn's proved by breaking it.
- Behind `sql` until a second engine reads by it.

**6 December, the spike of phase 1**, [reported](../reports/walk-count-spike-2026-12-06.md)
and thrown away: the traits of sources and folds written and tried on
records, a count over the store #123 came from. A count over 14 days of
438,010 lines took 0.31 ms against 642 ms, the same number, and the two
counts agreed over sixteen ranges of two streams.

Where the build and the spike left the book:

- **Two layers.** sql is no source: its rows have nothing kept of them and
  no bytes apart from its statement's steps. What it shares is the layer
  built, `Reads`. [Sources and folds](#the-walk) stand on that layer and
  are for storages of rows with facts, metrics' and records'. The table of
  sources above is wrong about sql.
- **A source calls back** with each stretch rather than return a list, and
  a stretch carries a way to read its bytes that is called only where
  `kept` gave no state: `scan(snapshot, from, want, each)` in place of
  `stretches` and `read`.
- **What a row keeps may be on another row**: a block's count stands only
  where its segment has no hole. That is the source's to look up.
- **A place needs equality in the walk and an order only in its source.**
- **Not built of phase 1:** the half of the pool walks are held to; a
  snapshot's time looked at a row, which is still looked at as a part
  fills; the gates of cost, of what a fold holds and of a scan outside the
  walk; the traits as code, which wait for metrics to be their first user
  rather than stand unused; a spike on metrics. The traits are tried on one
  storage, not the two the phase asked.

**6 December, the first of phase 3**, tinystore's `1f97e590` and `1f04a948`:
sources and folds as code, with records their first user.

- `walk/fold.rs` holds `Source`, `Fold` and `run`: a source calls back with
  each stretch, what its row keeps and a way to read its bytes; a fold
  answers from the first or from the second, and joins. A snapshot ends at
  its room of bytes or its time and the next goes on after the last stretch
  taken; a snapshot's pieces are decoded once it ended; the room is
  reserved of the store's memory, a stretch past it the store's to refuse;
  a cancel stops it between snapshots; what it read is counted. No `Want`:
  a block is one row's bytes, so a fold picks its columns as it decodes.
- `records/rows.rs` is the source: a read's blocks, then its head rows,
  sought after a place by their covering index. A row's count stands while
  the range and its stream's keep hold the row whole, its segment has no
  hole and no read met it damaged; any other row is read, a block its times
  alone, by its own header.
- **A count of a range alone** takes it (REC-24), and **an aggregate that
  only counts**, a row a span of time (REC-25): one span must hold the row
  whole. Anything a name, a level, a `where`, a text, `by`, `stats` or
  `distinct` narrows or asks goes the old way.
- On the store #123 came from, `count` and `aggregate` as programs call
  them, the median of five after one, Windows 11, Ryzen 7 7700, rustc
  1.99.0, `--release`, one run, the machine not idle:

  | Call over 437,000 lines   | Before        | After   |
  |---------------------------|--------------:|--------:|
  | `count`                   | 670 to 707 ms | 0.5 ms  |
  | `aggregate`, one row      | 726 ms        | 0.4 ms  |
  | `aggregate` every hour    | 707 to 721 ms | 14.1 ms |
  | `aggregate` every day     | not taken     | 1.5 ms  |
  | `aggregate` by `level`    | 765 to 799 ms | 779 ms  |

  An hour's edge cuts nearly every block of that stream, so by the hour it
  reads nearly all of them, their times alone: fifty times less than
  building their events.
- **What a call costs is a test** for the first time: REC-24's holds a
  count to no byte read of a range that holds its rows whole, at four
  blocks and at sixteen, and to the same bytes of a range that cuts one,
  whatever lies beside it; REC-25's counts the blocks an hour's edge cuts.
  Each count and aggregate is held to the events a list gives over packed,
  waiting and late rows, holes, a keep's edge, blocks of versions 2 to 5
  and a damaged block; the tests proved by breaking the checks of holes and
  of one span.
- **A count over a damaged row** fails as a list does once a read has met
  the damage; a row no read has met, whole inside the range, is counted
  from its row and its damage is not found by the count. REC-24 says so.

**6 December, the rest of phase 3's counts**, tinystore's `1c83059c` and
`07a3c68d`:

- **Events built of the asked parts alone** (`1c83059c`): a count, a top or
  an aggregate says the keys it reads, and a block expands those columns
  and no others. It is the old walk with less decoded, so its answers are
  the old code's: two to three times.
- **No event built** (`07a3c68d`), where a block's columns decide what the
  read keeps, a range, names, a level, a trace: a fold reads of each block
  the columns of the keys asked, each different value once, and an event is
  its place among them. A condition on a field or a text still walks
  events. Segments without the names asked are passed over.
- On the store #123 came from, before and after built side by side in one
  sitting, the median of five after one, Windows 11, Ryzen 7 7700, rustc
  1.99.0, one run, the machine not idle:

  | Call                                         | At `1f04a948` | Asked parts | Columns |
  |----------------------------------------------|--------------:|------------:|--------:|
  | `api`, 437,000 lines: aggregate by `level`   | 790 ms        | 244 ms      | 76 ms   |
  | by `status` every hour                       | 778 ms        | 379 ms      | 110 ms  |
  | by `path`, 6612 values                       | 870 ms        | 481 ms      | 200 ms  |
  | `stats` of `ms` by `method`                  | 808 ms        | 394 ms      | 150 ms  |
  | `top` of `path`                              | 789 ms        | 422 ms      | 195 ms  |
  | `activity`, 40,000 events: aggregate by name | 108 ms        | 36 ms       | 10 ms   |
  | days in a zone, `distinct` users             | 110 ms        | 44 ms       | 17 ms   |

- REC-26: whichever parts a count reads, it answers as one that read its
  events whole. One test holds nine reads, each with a count, ten tops and
  seven aggregates, to the same call reading whole events, over shapes kept
  whole, a key written twice, contexts, messages, holes and what waits;
  proved by breaking the context's turn and the last value of a key.
- The states are not yet joined as the book has them: the fold decodes a
  block and shows its events to the call one by one, where a state a block
  would be its rows and their sums. By `level` that leaves about 170 ns an
  event, most of it the call's own map.
- TinyStore's skill `slow-read` holds what these steps taught.

Left of phase 3: `largest` and `sessions`, which still build events; head
rows, which are parsed whole; a block's rows as a state, joined; the round
in a container; the guides.

**6 December, the first of phase 2**, tinystore's `3227a881` and `f4a25b2f`:
metrics' `aggregate` on the walk, with `limit` and without.

- **A fault of the walk itself, found on the way** (`3227a881`): `run`
  reserved its room whole, 4 MiB, so a records count on a store given less
  memory than that failed `limit`, since `1f97e590`. A snapshot's room is a
  quarter of the store's memory at most now: the book's share of one call,
  met by a bug before it was built on purpose.
- **A series is a stretch**, not a block as this book drew it: a series is
  of one snapshot, so that packing or a `replace` between two snapshots can
  neither repeat a sample nor read as damage and suspend the series. What a
  series' rows say of it is its state and its directories; a series whose
  blocks all answer from their summaries, with no head in its window, is
  answered with no sample read. One enormous series is held at once: the
  place where a block as a stretch is still owed.
- **`read` takes what was kept**: a stretch's bytes are copied given its
  row's facts, a series' payloads a statement for many.
- **Finding first**, as written: every series in one read, ordered by group,
  a timer's spread a member at a time, held of the store's memory. A series
  deleted between that read and its snapshot is passed over.
- **A page is `limit` buckets but the last.** Groups that fit the page
  whole, by the buckets their range has at most, are walked together. The
  group that may not is walked alone, a stretch of the range at a time: one
  bucket more than the page has left, then twice the stretch before. A
  group is cut only where the walk met a bucket past the page. The share of
  a budget, the buckets met by their times, the wide group in parts by id
  and the page of one bucket are deleted, about 800 lines.
- **Gone for an aggregate**: `series`, `bytes read`, `samples decoded`, of
  any `op`, a percentile's too. **Kept**: `answer`, 100,000 buckets without
  `limit`, until [Open](#open)'s first question is answered: with no
  default memory nothing else bounds an answer.
- On the store #126 came from, the same harness in one sitting before and
  after, one run each, Windows 11, Ryzen 7 7700, rustc 1.99.0, `--release`,
  `increase` every hour:

  | Call                                      |            Before |           After |
  |-------------------------------------------|------------------:|----------------:|
  | one group, 7 days, `limit` 1000           |  7.2 s, 159 pages | 0.085 s, 1 page |
  | one group, 17 days, `limit` 1000          | 16.0 s, 336 pages |  0.15 s, 1 page |
  | by category, 17 days, `limit` 1000        |  7.2 s, 256 pages | 0.24 s, 5 pages |
  | by domain and node, 17 days, `limit` 1000 |  0.33 s, 42 pages |      0.36 s, 41 |
  | one group, 17 days, no `limit`            |   `limit`: series |          0.21 s |
  | one node's 827 series, 7 days, no `limit` |           0.046 s |         0.048 s |

  The same sums, groups and buckets in every row. #125's shape, a timer's
  percentile over 1104 series in one call, answers as each group alone does.
- **The oracle**: in the suites every aggregate without `limit` is answered
  twice, by the walk and by the path of one snapshot within a query's
  bounds, and compared bit for bit: 2362 tests hold it. **Cost as a test**:
  what a page decodes is the same at 3 hours of a store and at 12, pages
  are full, a page of one group reads each series once at 4 series and at
  16; proved by making a page walk to the range's end.
- MET-07, MET-17, MET-20 and MET-21 reworded. `explain` of an aggregate
  stops at `answer` alone.

**6 December, the store's memory**, tinystore's `208396bd`, the owner's
answer to the first of [Open](#open): a store holds 256 MiB unless its open
says, and `memory` is an option of every SDK's open and of `store.Options`,
where only Rust and `tinystore serve` had one.

- An aggregate's answer is held of the store's memory while it is built, and
  its 100,000 buckets are gone; a `fill` of more buckets a group than the
  memory holds is refused before it reads.
- **One reservation a walk**: a fold grows the walk's own, `join` taking
  what it keeps as this book first drew it, and the walk holds what its
  caller found beside its room. With two reservations a call that alone
  passed the store's memory was refused as one to try again.
- **A page goes to its samples by their rows.** A range that began long
  before a group's first sample had each page read on, a stretch twice the
  one before, until one held the whole group, and joined it all. A page now
  asks its series' rows where their next samples begin and starts there; a
  stretch still doubles, up to 32,768 buckets or twice the page. Capped at
  twice the page alone, pages of many small groups took three times as
  long, 0.36 s to 1.1 s on #126's store: measured, and undone.

Left of phase 2, and everything after it: [walk-left.md](walk-left.md).

## Decided

| Question                                                                              | Decided                                                                                           |
|---------------------------------------------------------------------------------------|---------------------------------------------------------------------------------------------------|
| a bound on work                                                                       | none in production; a call is cancellable and may have a deadline, and its cost is held by a test |
| a bound on memory                                                                     | one, the store's, reserved in bytes                                                               |
| long work                                                                             | in pieces inside the core, on one walk at the root                                                |
| a page of a computed answer                                                           | `limit` items of the answer; never sized by work                                                  |
| pages of a records aggregate, of sessions, of `latest` in 0.14.0                      | none: they answer whole                                                                           |
| an aggregate's 1000 series, kept on 26 October since "a bucket needs its whole group" | lifted: a bucket needs its group's states joined, not its series at once                          |
| a list's `next` and `after`                                                           | kept as they are, in every SDK                                                                    |
| a search's depth of 1000                                                              | kept; a cursor past it is another book                                                            |

The first four are the owner's of 6 December. The rest follow from them and
wait for his reading with the book.

## Open

The owner's calls, each with what this book would choose:

| Question                                                                                                                                                                                                              | Would choose                                                                                                                                                                        |
|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `Options.memory` is none by default, "each engine to its own per-call bounds". With those gone, what bounds a store that says nothing?                                                                                | a default, 256 MiB, said once in the open's log line; a program that wants more says so. VictoriaMetrics works its own out of the machine's memory, which needs `sysinfo` here      |
| One call's share of it                                                                                                                                                                                                | a quarter                                                                                                                                                                           |
| A deadline no program gave                                                                                                                                                                                            | none in a program's own process; `tinystore serve --deadline`, 30 s unless said, for remote clients                                                                                 |
| A walk's snapshot: one while its 5 s last, so that an answer under 5 s is one moment as today and a reader is held while it folds; or one a read, so that no reader is held past its copy and no answer is one moment | one while its time lasts, as `each` holds its own and SQL-13 promises; the round of phase 2 measures the WAL under writes and decides                                               |
| One ingest's samples of one series past a head: wait for packing between pieces, or pack inside the write                                                                                                             | wait first: it keeps "ingest never moves `sealed_before`" and MET-30's one write up to a head, 16,384 a series a call, named in `limits.rs`; packing inside the write after a round |
| A records aggregate of a million rows: an array within memory, or a walk the program iterates                                                                                                                         | an array now; the iterated form with phase 6, its name after a newcomer check                                                                                                       |
| A hybrid search's pages past a hundred hits                                                                                                                                                                           | both halves to the depth asked, once, the page cut from that; measured first                                                                                                        |
| The walk's name inside the code                                                                                                                                                                                       | `walk`, the word three engines use already                                                                                                                                          |

## Rounds

None yet. Before the owner accepts the book:

- a newcomer check of the calls above, in four languages, and of the two
  errors a program can still meet: `store memory` and a deadline's `cancelled`;
- a second model's reading against the code, as GPT read the pages on 26
  October: above all a source's four duties, a timer's spread across
  stretches, whether every fold in the table has a state that joins, and
  whether a page of a computed answer can be cut without the share that
  #126 came from;
- a round that takes the measurements of [Why](#why) again with a harness
  kept here, on stores that may be kept.
