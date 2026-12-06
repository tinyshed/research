# What is left of the walk, for 0.14.0

Written 6 December 2026, at the end of the day [walk.md](walk.md) was
proposed and begun, for whoever goes on: a session on another machine has
this page, the book and TinyStore's `main`, and nothing else of that day.
The book says why; this page says where the work stands and what to do
next. TinyStore's skill `slow-read` has what each step taught.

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

TinyStore's `main` at `208396bd`. CI was green on all three platforms at
`3227a881`; the runs on `f4a25b2f` and `208396bd` had not ended when this
was written: look at them first.

| Commit     | What it did                                                                                                                                   |
|------------|-----------------------------------------------------------------------------------------------------------------------------------------------|
| `cd8c5595` | every bound declared in `limits.rs` with its kind; a test holds the list of those that leave                                                  |
| `77eca621` | `walk/reads`: parts read ahead a snapshot after another; sql's `each` on it                                                                   |
| `1f97e590` | `walk/fold`: sources and folds; records' count of a range from its rows' own counts                                                           |
| `1f04a948` | records' aggregate that only counts, a row a span of time                                                                                     |
| `1c83059c` | records' events built of the parts a call asks alone                                                                                          |
| `07a3c68d` | records' count, top and aggregate from a block's columns, no event built                                                                      |
| `3227a881` | a walk's room a quarter of the store's memory at most: a count on a store of less than 4 MiB failed                                           |
| `f4a25b2f` | metrics' aggregate on the walk, with `limit` and without: any number of series and samples; a page is `limit` buckets                         |
| `208396bd` | 256 MiB by default, `memory` in every SDK's open and in `store.Options`; an aggregate's answer held of it; a page goes to its samples by rows |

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

No round has been written for any of it: the numbers stand in the book's
Built notes and here, with their environment and without a harness kept in
this repository. The harness is `.scratch/slowbench` of the owner's
checkout, untracked.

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

Phase 4 of the book. `Host::every` gains what a piece of upkeep left
(`behind`, `more`); a metrics ingest that finds a head full wakes packing
and waits for it with the store's patience; `tinystore_upkeep_behind` and
`tinystore status` show the backlog. The owner's open call is in the book:
wait between pieces, or pack inside the write.

### 3. Records: the rest of phase 3

`largest` and `sessions` still build events; head rows are parsed whole; a
block's rows are not yet a joined state (by `level` 170 ns an event, most of
it the call's own map); `count` of `min_level` warn takes 10.8 ms where the
narrowed walker took 6.3. `AGGREGATE_ROWS`, `SESSIONS`, `COUNT_BYTES`,
`SESSION_BYTES` and `FILTER_ROWS` leave as metrics' did: answers whole
within the store's memory.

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
- Answers on #123 to #126, each with what its author can now write and the
  numbers above. Nobody asked for them yet, and none is posted.
- The two notes at the end of #126: Python's `where={"category": "a,b"}`
  finds nothing and says nothing; `explain` without `limit` is answered by
  step 1.

## What the book has yet to pass

Its own Rounds section: a newcomer check of its calls, a second model's
reading against the code, and the owner's reading. It was built from
before any of the three.
