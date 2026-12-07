# What is left of the walk, for 0.14.0

Written 6 December 2026, at the end of the day [walk.md](walk.md) was
proposed and begun, for whoever goes on: a session on another machine has
this page, the book and TinyStore's `main`, and nothing else of that day.
The book says why; this page says where the work stands and what to do
next. TinyStore's skill `slow-read` has what each step taught.

## Where it stands on 7 December, after the night

Read this section first: the ones under it are the state of the evening of
6 December, kept as they were.

The owner, before he slept, asked for the four things below to be finished,
the release page joined and merged, and the Release workflow dispatched for
his approval in the morning. TinyStore's `main` holds all four, through
`f02d20cc`:

| Commit     | What it did                                                                                                                                                 |
|------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `fc94db0e` | the cloud's branch `records-percentiles` as code: #122's percentiles (REC-28), `filter rows`, `bytes of a call's rows`, `file bytes on a copy` gone        |
| `b79da440` | search holds the list a `where`'s statement's rows are found by of the store's memory                                                                       |
| `7d7d542d` | sql's `list` gives every row once by an order rows share (SQL-27), in the core and the three SDKs; no `next` once no row follows                            |
| `f45575d7` | a commit past the 1 GiB a log's entry holds is written as a gap (REPL-14)                                                                                   |
| `935fb1b9` | metrics `read`, `latest`, `compare` and `explain` on the walk; the one-snapshot path, its oracle and `Budget`'s bounds deleted; `QUERY_*` gone everywhere   |
| `928148cc` | an aggregate waits for the store's memory before it finds its series, as the path it replaced had                                                           |
| `0839ad7e` | #121: a bucket's core compiled once behind its typed face, 110 KiB a type down to 39                                                                        |
| `ae142b06` | #120: `events count`, `events sessions`, a counter's `increase` where `aggregate` has no `--op`, and its note on `read` (CLI-10)                           |
| `f02d20cc` | #111's scrape: `tinystore metrics <dir> scrape --listen`, `GET /metrics` beside whoever holds the store (CLI-11); the issue stays open for its page        |

`limits.rs`' list of bounds that leave holds `mirror rows` alone. Issues
#120, #121 and #122 are closed as built for 0.14.0.

What the night taught is in TinyStore's skill `slow-read`: a walk's order is
not the file's, and the old path timed beside the new in one build. The
day's chart of 576 series, 5 to 14 % slower on the first walk, was the rows
read in the order of the groups, a seek each, and the payloads copied 64 KiB
a statement: rows are now read ahead in the order of their ids and payloads
a mebibyte a statement, and a series' labels are shared, not cloned. The
round of 7 December has what it costs now.

### Left after 0.14.0

None of these is in the release:

- Records, the rest of phase 3: `largest` and `sessions` still build events;
  head rows are parsed whole; a block's rows are not a joined state.
- #124's remainder: `Host::every` saying what a piece of upkeep left, and
  the backlog in `tinystore status`.
- The other engines, from the audit: kv's page of 1000 keys reserves
  nothing; jobs' list by state filters after it fetches; search cuts 32
  words and 64 prefixed words without a word, a term filter's documents are
  held unreserved, and hybrid pages past a hundred hits reorder; a blobs
  write that must evict past 10,000 files fails by a bound `limits.rs` does
  not hold; the private `MOST_*` constants; `mirror rows`.
- A walk's stretch is a whole series, so one enormous series is held at
  once; a comparison walks its series once a window, and one pass with a
  state a window would read each series' rows once.
- The gates of section 5 and the SDKs' downloads of section 6, below.
- #111's page, and #109, #107, #106, #105, #104, #102.
- Python's `where={"category": "a,b"}`, the note at the end of #126.

## Decided by the owner

| When, 6 December | What                                                                                                                         |
|------------------|------------------------------------------------------------------------------------------------------------------------------|
| after the audit  | the rule: no bound of a call's own on work, memory or answer; one bound, the store's memory; long work in pieces in the core |
| the evening      | a store's memory is 256 MiB unless its open says; an aggregate's answer is held of it, the 100,000 buckets gone              |
| the evening      | 0.14.0 holds the whole plan below, not the four issues alone: no release before it                                           |
| the evening      | the features of 0.14.0: #122, #120, #121 and the Prometheus scrape of #111; the other open asks wait                         |
| the evening      | fewer runs of the whole suites: the tests of the module in hand while editing, `just quick` once before a commit             |

Open still, each with what the book would choose in its Open table: one
call's share of the memory, a server's deadline for remote clients, an
ingest past a head, a hybrid search's pages.

## Where it stands

TinyStore's `main` at `9860278a`, the evening of 6 December. CI was red at
`208396bd`, the walk's `Keeps` unused where records is built without
metrics, which `f84a78ad` repaired; the run on `9860278a` had not ended when
this was written: look at it first.

| Commit     | What it did                                                                                                                                     |
|------------|-------------------------------------------------------------------------------------------------------------------------------------------------|
| `cd8c5595` | every bound declared in `limits.rs` with its kind; a test holds the list of those that leave                                                    |
| `77eca621` | `walk/reads`: parts read ahead a snapshot after another; sql's `each` on it                                                                     |
| `1f97e590` | `walk/fold`: sources and folds; records' count of a range from its rows' own counts                                                             |
| `1f04a948` | records' aggregate that only counts, a row a span of time                                                                                       |
| `1c83059c` | records' events built of the parts a call asks alone                                                                                            |
| `07a3c68d` | records' count, top and aggregate from a block's columns, no event built                                                                        |
| `3227a881` | a walk's room a quarter of the store's memory at most: a count on a store of less than 4 MiB failed                                             |
| `f4a25b2f` | metrics' aggregate on the walk, with `limit` and without: any number of series and samples; a page is `limit` buckets                           |
| `208396bd` | 256 MiB by default, `memory` in every SDK's open and in `store.Options`; an aggregate's answer held of it; a page goes to its samples by rows   |
| `5677105a` | #124: a history of one series past its head in one ingest, the series packed in the call's own write (MET-36), by a session in the cloud        |
| `59c1c198` | records' aggregate, top and sessions of any size, held of the store's memory; `AGGREGATE_ROWS`, `COUNT_BYTES`, `SESSIONS`, `SESSION_BYTES` gone |
| `d7cd9151` | the payloads of the series a walk reads ahead copied in one statement; a walk's cost counts those statements                                    |
| `9860278a` | a command-line test that failed for an hour of every day, after midnight in Kolkata, reads an event's time after its date                       |

The branch `release-0.14.0-page` of TinyStore holds a page of 0.14.0 with
its charts, written by the session in the cloud as though the release were
out with what stands now. It is not on `main`, which would tell the site
and the README that 0.14 is published: the owner's decision above holds, and
the page is rewritten when the rest is built.

What was measured, each on the store its issue came from, Windows 11, Ryzen 7
7700, rustc 1.99.0, `--release`, the core called from Rust, one run each in
one sitting. Both stores are private and on the owner's machine alone: a
session elsewhere cannot repeat these, and says so rather than guess.

| Call                                                           |            Before |    Now |
|----------------------------------------------------------------|------------------:|-------:|
| #126: `increase` by the hour, one group, 17 days, `limit` 1000 | 16.0 s, 336 pages | 0.17 s |
| the same by category                                           |             7.2 s | 0.21 s |
| the same by domain and node, 1272 groups                       |            0.33 s | 0.39 s |
| the same name whole, 1424 series, no `limit`                   |   `limit`: series | 0.15 s |
| #123: `count` of 438,000 lines                                 |            670 ms | 0.4 ms |
| `aggregate` every hour                                         |            707 ms |  14 ms |
| `aggregate` by `level`                                         |            790 ms |  76 ms |
| `aggregate` by `path`, 6612 values                             |            870 ms | 200 ms |

The round is [walk-2026-12-06](../reports/walk-2026-12-06.md), on a store
[walk-bench](../walk-bench/) writes, in a Linux container and on Windows:
a count of 438,000 lines 409 → 0.13 ms, one group of 1,424 counters over 17
days 10.1 s → 0.18 s, and the reads 0.13.1 refused. The table above is of
the private stores, taken again that evening against `v0.13.1` with the
same answers on both builds; its harness is `.scratch/slowbench` of the
owner's checkout, untracked.

**Open from the round**: a day's chart of 576 series, one call on both
builds, is 5 % slower than 0.13.1 in the container and 14 % on Windows, and
no measurement says where. Split the walk's parts with timers before the
release, as the round of 24 November split a series' read.

## Left, in the order to do it

Each ends with `just quick`, a commit on `main` and CI. A promise that moves
changes CONTRACTS.md in the same commit, a call a program writes the four
SDKs and the guides (`api-change`, `wire-change`).

### 1. Metrics: the rest of phase 2

`read`, `latest` and a comparison still take every series in one snapshot
within `series`, `bytes read`, `samples decoded` and `answer`
(`metrics/snapshot.rs`, `take`; `read.rs`; `latest.rs`; `counting/windows.rs`
and `snapshot/windows.rs` for compare, with `chosen.rs`).

- **`read`** on the walk: a series a stretch, as an aggregate's; without
  `limit` whole within the store's memory, 32 bytes a sample reserved; a
  page `limit` samples. `snapshot/paging.rs` then goes.
- **`latest`**: every series a query finds, the newest sample of each, a
  snapshot's room at a time; no pages are added to it.
- **A comparison**: its windows are one pass over each series, each window
  a state; `Counting`, `take_ranges`, `take_compared`, `chosen.rs` and the
  wide group's parts then go, and with them the oracle of the suites
  (`aggregate_at_once`, `held_to_at_once`): keep it until the last call on
  `take` is moved, then delete both.
- **`explain`** from the walk's counters, with nothing held of every
  series at once; `Plan::exceeds` is then a read's alone or goes.
- Then `QUERY_SERIES`, `QUERY_BYTES`, `QUERY_SAMPLES` and `QUERY_ANSWER`
  leave `limits.rs`, `testdata/wire/limits.json` and each SDK's exported
  constants: a `!` commit. `Budget` becomes a counter or goes.
- Known and unbuilt in what stands: a stretch is a whole series, so one
  enormous series is held at once; a walk reserves its room even when it
  reads nothing; payloads are copied a statement a series.

### 2. #124: an ingest past a head

Built at `5677105a` as the book's second choice, packing inside the write.
Left of phase 4: `Host::every` saying what a piece of upkeep left (`behind`,
`more`), `tinystore_upkeep_behind`, and the backlog in `tinystore status`.

### 3. Records: the rest of phase 3

`largest` and `sessions` still build events; head rows are parsed whole; a
block's rows are not yet a joined state (by `level` 170 ns an event, most of
it the call's own map); `count` of `min_level` warn takes 10.8 ms where the
narrowed walker took 6.3. The four bounds left at `59c1c198`; `FILTER_ROWS`
is still to leave.

### 4. The other engines, from the audit

- kv: a page of 1000 keys reserves nothing of the store's memory.
- jobs: a list by state filters after it fetches; its index should find it.
- search: a term filter holds every document of its key unreserved; 32
  words and 64 prefixed words are cut without a word; hybrid pages past a
  hundred hits reorder.
- sql: `list` drops rows that tie on a last order column that is not
  unique, at a page's edge (`keyset` in `query.rs` is strict).
- replication: an entry past 1 GiB is written and then read as corrupt
  (`entry.rs` checks in `decode` alone).
- blobs: a write that must evict past 10,000 files fails by a bound
  `limits.rs` does not hold.
- The private `MOST_*` constants that bound a call without a `Limit`.

### 5. The gates the book promised and nothing built

What a fold holds, under a counting allocator; a scan outside the walk, by
`sqlite3_stmt_status`; a list's shape, in `crates/protocol`; every read
method of the `.wire` schema in the cost gate's table. The half of the pool
walks are held to, and a snapshot's time looked at a row.

### 6. The SDKs

Each gives a download as it comes rather than gather it; records'
aggregate becomes a download on the wire; each SDK's deadline is tested
against a long call.

### 7. The features picked for 0.14.0

| Issue | What                                                            | Stands on                                       |
|-------|-----------------------------------------------------------------|-------------------------------------------------|
| #122  | a percentile of a records field                                 | records' fold over a block's columns, `rows.rs` |
| #120  | the command line sums and groups metrics and events             | the aggregates of both engines, as they are     |
| #121  | a bucket's code compiled once, not once a type of value         | kv alone                                        |
| #111  | a Prometheus scrape of a running store, its page left for later | the exposition metrics already write            |

Each is an API a program writes: its call sites in four languages first,
then the newcomer check, as `api-change` has it.

### 8. Before the release

- A round on stores that may be kept, in a Linux container, with a harness
  in this repository: AGENTS.md's Measurements asks it of every number in
  `docs/`.
- The release page `docs/releases/v0.14.0.md`: the `!` changes first. The
  fix of `3227a881` repairs what `1f97e590` broke the same day and no
  release held: its line stays out of the notes.
- #123 to #126 are answered and closed on 6 December, each with the round's
  numbers, as built and to ship in 0.14.0.
- The two notes at the end of #126: Python's `where={"category": "a,b"}`
  finds nothing and says nothing; `explain` without `limit` is answered by
  step 1.

## What the book has yet to pass

Its own Rounds section: a newcomer check of its calls, a second model's
reading against the code, and the owner's reading. It was built from
before any of the three.
