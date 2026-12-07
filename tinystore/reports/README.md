# Reports

The first release against what it replaces: [v0.1.0 against PostgreSQL, Redis,
MinIO, VictoriaMetrics, Prometheus and Loki](release-2026-10-23.md), at rest,
an application under load, each engine against its service, and TSBS and
LogHub on disk; the cards in TinyStore's README come from it. Its idle round
again on v0.4.0: [at rest, 2026-10-27](at-rest-2026-10-27.md), the server
two MiB heavier and as fast to start, the services unchanged.


Current handoff: [16 October 2026 status, including completed Channels and Locks](followup-status-2026-10-16.md).

New direction: [multilingual Search research](search-2026-10-16.md), with
[per-pass measurements](search-measurements-2026-10-16.md). Its declared Search
suite is complete through paired 1m owned-store controls; the older Index sweep
is paused and product implementation/fault/resource gates remain open.

Search's query rather than its store: [search plans](search-plan-2026-10-16.md),
FTS5 with the statistics' stop words against Tantivy, bigrams against ICU4X,
stems by script and typo candidates, with [every pass](search-plan-measurements-2026-10-16.md).
At [a million documents](search-1m-2026-10-16.md), FTS5 and Tantivy as
collections owning them: reads, sets and memory, A B B A.
[Blocks of our own over SQLite's pages](search-blocks-2026-10-16.md), exact top ten
by block-max MaxScore, a candidate or a window at a time, against FTS5 and Tantivy.
[Compact blocks under a long mix of writes](search-compact-2026-10-16.md): lengths
apart, short lists in their key's row, a head packed onto the blocks, five readers in one session.
[Vectors beside the words](search-vectors-2026-10-16.md): bge-m3 on the same million, exact by a byte
code's bound, clusters coded by a byte, signs or RaBitQ against HNSW, sqlite-vec and SQLite's vec1,
and the words fused with the vectors or scored again on them.
[Writes into the vectors' lists](search-vchurn-2026-10-16.md): a head a cluster, a cluster packed in a
commit of its own and split past twice the mean, under 130,000 writes and a language the clusters never saw.
[The words' writer held in steps](search-wchurn-2026-10-16.md): the head packed and the gone purged a few
thousand rows or keys a commit, the writer held 92 ms at most where a whole pack held it a second.
[Words and vectors out of the model's domain](search-hybrid-2026-10-16.md): Amazon's products and
StackExchange, fusion by rank against a convex sum of scores, the words' hundred scored again, codes apart.
[An exact page model of SQLite's files](page-model-2026-11-01.md): from SQLite's documented format, the pages a fresh file takes predicted from its rows' sizes, exact on 1,184 of 1,184 files on Windows and Linux, and the earlier rounds' file sizes explained by it.
[Codecs in the file, not the payload](codec-pages-2026-11-01.md): Gorilla, Chimp, Elf, ALP, zstd and TinyStore's codec on ALP's 30 datasets, TSBS long and NAB, a block a row at 1–16 KiB and in PostgreSQL 18; the page model exact on 24,576 files, codec order kept with τ 0.94 in SQLite and 0.87 in PostgreSQL, the block length the file wants differing in 53 % of curves.
[MS MARCO without a clock](search-msmarco-2026-11-01.md): the compact blocks beside FTS5, Tantivy, PISA and
Lucene on 8.8 million passages and one token stream, every top ten exact, effectiveness equal within a BM25
variant, 3.18 bytes a posting against 1.61–2.11; the timing and writing harnesses written, not yet run.
[MS MARCO's queries timed, in WSL2's containers](search-msmarco-timing-2026-11-01.md): one query at a time, cold and warm,
the compact blocks' p99 3.0–3.5 times Tantivy's and their p50 4.8 times, PISA and Lucene under Tantivy, FTS5
four seconds a query; H2.1 fails on this machine, bare Linux still to run.
[The compact blocks made fast](search-fast-2026-11-01.md): where their time went and a change at a time, exact
throughout; the same blocks bit-packed in one SQLite row a key, a fixed directory and a byte of length a document reach
Tantivy's p99 and 1.6 times its p50 in WSL2's containers, in 1.99 bytes a posting against compact's 3.18.
[Two fields and prefixes over ordinary SQLite tables](search-fields-2026-11-01.md): words as written and stems,
the last word a prefix of 32 words; one dictionary row a word and lists by rowid pass Tantivy's p99, 0.73–0.78 of it,
3.7 times faster than the lab's field-prefixed keys, in 1.99 bytes a posting against 3.13.
[TinyStore's own search on MS MARCO](search-tinystore-2026-11-02.md): a build that wrote a page for each word a set
held, stopped; postings in segments since, the 8.8 million passages built in 291 s with two sets in flight, p99 1.25–1.28
times Tantivy's and 1.20–1.27 times `fast4-cache`'s, 1.75 bytes a posting, the same answers as the compact blocks.
[TinyStore's searches made fast](search-tinystore-queries-2026-11-02.md): a live index of 22 segments searches 1.03–1.13
times as long as one merged; decoding and lengths read for every posting were the engine's cost beside the prototype's,
and without them `60a5903c` takes p50 3.26–3.51 ms and p99 21.0–22.7, 1.37–1.49 and 0.74–0.82 times Tantivy's.
[A prefix's postings in memory](search-prefix-memory-2026-11-10.md): at `02231bd0` a search with `prefix` holds 32 bytes for each
posting its 64 words hold and reserves none, 46.3 MiB at a million generated documents and 185 at four, `prefix_every` 157 and 628;
with a budget of 16 MiB up to 39.6 times it, and no search fails `limit`.
[A directory's scan](dir-scan-2026-11-16.md): a scan that finds nothing over a million files takes 4.40 s on NTFS and 3.44
on ext4 warm, 23.7 cold, 0.4–0.5 % of a core at `every: '15m'`; the sorted table adds 26–35 % to it and keeps the peak at
6–9 MiB; the list is 274.8 B a file, the index by change number nearly half of it.
[Which files go first under a set's ceiling](files-cache-eviction-2026-11-17.md): a simulated cache of derived files,
the rank with a day's head start for files used again beats LRU on an hourly clock by 6.2–8.3 points the day after a crawl
and is never below it elsewhere; seven days loses 3.4 points when the hot set moves weekly.

The 22–23 September architecture implementation rounds on
`codex/architecture-measurements` measured intermediate uncommitted states.
Implementation revisions run through `7bcc8ec` and harness revisions through
`64ce638`;
individual comparison baselines are provisional until their source states
are archived as reproducible revisions.

Dated measurement rounds, in the order they happened. They are history rather
than documentation: each one records what was measured on a given day, on which
machine, against which corpus, and with the command that reproduces it. A later
round may supersede an earlier one without the earlier one being wrong — it says
what was true when it ran.

What the engine promises today is in [design.md](https://github.com/tinyshed/tinystore/blob/0936f0f6487202923315178fb0a4976e59f28f05/docs/design.md),
[format.md](https://github.com/tinyshed/tinystore/blob/0936f0f6487202923315178fb0a4976e59f28f05/docs/format.md) and [measurements.md](../measurements.md); what is
still open is in [research.md](../open-questions.md). Read those first. Come here when
you want to check where a number came from.

Reproduction commands use `<repo>` for the repository and `<corpus>` for the
prepared corpus directory. Corpora are never committed; the runners in `bench/`
fetch and normalise them.

## 21 September 2026 — the codec and the corpora

| | |
|---|---|
| [night-log.md](night-log.md) | the running log of one autonomous session, failures included |
| [nab-2026-09-21.md](nab-2026-09-21.md) | first real corpus: NAB |
| [model-groups-2026-09-21.md](model-groups-2026-09-21.md) | decimal models and independent block groups |
| [grid-2026-09-21.md](grid-2026-09-21.md) | residual modes, rational grids, and where the bytes actually are |
| [tsbs-2026-09-21.md](tsbs-2026-09-21.md) | second corpus: TSBS DevOps, against VictoriaMetrics and Prometheus |
| [alibaba-2026-09-21.md](alibaba-2026-09-21.md) | third corpus: the Alibaba cluster trace, and the first irregular timestamps |
| [clock-2026-09-21.md](clock-2026-09-21.md) | the Alibaba clock and metadata follow-up |
| [storage-tricks-2026-09-21.md](storage-tricks-2026-09-21.md) | shared clocks, separate payloads, and one integrity envelope |
| [combined-2026-09-21.md](combined-2026-09-21.md) | the combined storage prototype |
| [review-2026-09-21.md](review-2026-09-21.md) | a review of the overnight measurements, and which conclusions did not follow |

## 21 September 2026 — the first engine

| | |
|---|---|
| [metrics-slice-2026-09-21.md](metrics-slice-2026-09-21.md) | the architecture proposal this engine answers |
| [implementation-2026-09-21.md](implementation-2026-09-21.md) | the first durable metrics slice, and its measured limits |
| [status-2026-09-21.md](status-2026-09-21.md) | where the engine stood against the prototypes, before the packed head |
| [packed-head-2026-09-21.md](packed-head-2026-09-21.md) | the packed head, and the engine approaching the research result |
| [label-dictionary-2026-09-21.md](label-dictionary-2026-09-21.md) | the label dictionary in the real engine |

## 22 September 2026 — values, real telemetry and time

| | |
|---|---|
| [value-structure-2026-09-22.md](value-structure-2026-09-22.md) | what is left in TSBS values, measured |
| [real-corpus-2026-09-22.md](real-corpus-2026-09-22.md) | the same census on telemetry nobody shaped for us |
| [performance-2026-09-22.md](performance-2026-09-22.md) | what the engine costs in time rather than in bytes |
| [selectivity-2026-09-22.md](selectivity-2026-09-22.md) | closing the two defects that round named, and what the fix costs |
| [prepared-reads-2026-09-22.md](prepared-reads-2026-09-22.md) | profiling repeated SQL compilation, bounded statement reuse and the parameterized-limit trap |
| [group-merging-2026-09-22.md](group-merging-2026-09-22.md) | incremental grouping without payload relocation, file accounting and the short-read trade |
| [engine-audit-2026-09-22.md](engine-audit-2026-09-22.md) | remaining costs, reproduced operational limits, aggregate rounding and corrections to RSS/WAL interpretation |
| [execution-review-2026-09-22.md](execution-review-2026-09-22.md) | where the reader plateau waits, per-ingest index churn, writer and maintenance defects, and runtime proposals split into work packages |
| [execution-review-verdict-2026-09-22.md](execution-review-verdict-2026-09-22.md) | decisions and corrections for the execution review's proposed optimization sequence |
| [reader-reuse-2026-09-22.md](reader-reuse-2026-09-22.md) | the first measured change: retaining healthy readers and reusing warm idle connections |
| [maintenance-fairness-2026-09-22.md](maintenance-fairness-2026-09-22.md) | rotating ready-series selection and the two-pass fairness result |
| [maintenance-isolation-2026-09-22.md](maintenance-isolation-2026-09-22.md) | persisted per-series maintenance failures, bounded retry and recovery after a limit change |
| [architecture-instruments-2026-09-22.md](architecture-instruments-2026-09-22.md) | corrected RSS/WAL labels and separated registration, append and rotating-key read baselines |
| [ingest-state-2026-09-22.md](ingest-state-2026-09-22.md) | one state read and UPDATE per packed-head ingest, with measured append and registration effects |
| [head-reuse-2026-09-22.md](head-reuse-2026-09-22.md) | reuse of unchanged encoded head chunks, bit-exact tests and long-head append measurements |
| [architecture-worklist-2026-09-22.md](architecture-worklist-2026-09-22.md) | completed and open work packages from the audit, review and verdict |
| [posting-counts-2026-09-22.md](posting-counts-2026-09-22.md) | exact posting counts, read gains, registration cost and per-object file accounting |
| [read-labels-2026-09-22.md](read-labels-2026-09-22.md) | avoid discarded identity JSON on reads, with fixed, rotating and wide query comparisons |
| [ready-watermark-2026-09-22.md](ready-watermark-2026-09-22.md) | stop maintenance churn until a full prefix is strictly before the watermark |
| [matcher-batching-2026-09-23.md](matcher-batching-2026-09-23.md) | reject universal matcher batching, retain prepared short lookups and batch broad selectors |
| [batched-head-reads-2026-09-23.md](batched-head-reads-2026-09-23.md) | reserve head bytes before bounded batch fetches, with wide and 20-series read comparisons |
| [batched-group-and-payload-reads-2026-09-23.md](batched-group-and-payload-reads-2026-09-23.md) | bounded selected-payload and group-directory batches, with one- and eight-reader comparisons |
| [ordered-ingest-2026-09-23.md](ordered-ingest-2026-09-23.md) | ordered-input ingest preparation with exact fallback and separate write-stage comparisons |
| [prepared-writes-2026-09-23.md](prepared-writes-2026-09-23.md) | bounded prepared writes on the owning connection and separate append/registration gains |
| [batched-maintenance-2026-09-23.md](batched-maintenance-2026-09-23.md) | byte-bounded savepoint publication and the 64-series maintenance comparison |
| [active-work-admission-2026-09-23.md](active-work-admission-2026-09-23.md) | bound active work per store and measure the wide-read memory/throughput tradeoff |
| [series-reclamation-2026-09-23.md](series-reclamation-2026-09-23.md) | reclaim empty registrations and dictionary ownership, with per-object page accounting |
| [prepared-eviction-2026-09-23.md](prepared-eviction-2026-09-23.md) | retain recently used prepared programs without a measured stable-query QPS change |
| [narrow-head-2026-09-23.md](narrow-head-2026-09-23.md) | validate a whole packed head while decoding only selected chunks and charging their samples |
| [post-batching-profile-2026-09-23.md](post-batching-profile-2026-09-23.md) | fresh fixed-key and wide-read profiles after batching, with D7 and execution-layer decision gates |
| [aggregate-representation-2026-09-23.md](aggregate-representation-2026-09-23.md) | exact sum contract and variable integer, fixed accumulator and expansion measurements on both corpora |
| [final-architecture-benchmark-2026-09-23.md](final-architecture-benchmark-2026-09-23.md) | saved-revision throughput, complete two-corpus three-engine files, remote-write service rates and physical SQLite writes |
| [shared-work-budget-2026-09-23.md](shared-work-budget-2026-09-23.md) | shared active-work admission over two Store handles, cancellation and the RSS/throughput trade |
| [ram-comparison-2026-09-23.md](ram-comparison-2026-09-23.md) | seven process-RSS shapes across TinyStore, VictoriaMetrics and Prometheus on the full TSBS corpus |
| [head-suffix-2026-09-23.md](head-suffix-2026-09-23.md) | long-head suffix-only decode and the append-only head decision |
| [architecture-hypotheses-2026-09-23.md](architecture-hypotheses-2026-09-23.md) | WP9 execution and page/cache gates, WP10 churn, WP12 digest/layout, and value-envelope isolation |
| [exact-aggregates-2026-09-23.md](exact-aggregates-2026-09-23.md) | raw-decoding exact sums and counter transitions, reopened-corpus checks and aggregate read costs |
| [grouping-ceiling-2026-09-23.md](grouping-ceiling-2026-09-23.md) | measured commit, WAL and sync savings of explicit batching before any group-commit actor |
| [records-layout-2026-09-24.md](records-layout-2026-09-24.md) | bytes a log record costs as rows, with FTS5, with dictionaries and in zstd blocks, FTS5 per block, and level masks with bloom filters, on a synthetic corpus |
| [loghub-templates-2026-09-24.md](loghub-templates-2026-09-24.md) | Drain-style templates against plain zstd on ten Loghub samples, every line decoded byte for byte |
| [record-events-2026-09-25.md](record-events-2026-09-25.md) | normalized events and logs, bounded shapes, context dictionaries and exact reconstruction, against block and segment zstd |
| [record-reconstruction-2026-09-25.md](record-reconstruction-2026-09-25.md) | lossless 9.8304 B/record in the complete SQLite file on a fixed frontend fixture, candidate ablations and a real GitHub-event control |
| [record-speed-2026-09-25.md](record-speed-2026-09-25.md) | one-CPU codec throughput and cumulative allocations on the fixed frontend fixture; the current encoder's high search cost |
| [record-v2-2026-09-25.md](record-v2-2026-09-25.md) | event-time order, segment and block rows, screened predictions: 7.85 B/record in the file at one million records, a ~480,000 records/s encoder, and query cost for time, level, attribute, session and trace |
| [record-docker-logs-2026-09-25.md](record-docker-logs-2026-09-25.md) | v2 on 1.32 million production container log lines: 17.75 B/record for structured services as slog records, text against zstd by compression scope, and query pruning on real data |
| [record-sealing-2026-09-25.md](record-sealing-2026-09-25.md) | when a head seals on a quiet fleet, what head flushes cost, late records and a late head, blooms for id-like attributes, and one segment's memory |
| [records-research-2026-09-25.md](records-research-2026-09-25.md) | closes the records research: each decision with its evidence, what the first engine takes and leaves, what it must build, its gates and the numbers it must hold |
| [records-engine-2026-09-25.md](records-engine-2026-09-25.md) | the engine on the research's fixtures and production corpus: 7.89 B/record frontend, 20.90 production without the text sample, the speed, reads and late-record gates, and what hourly sealing costs |
| [records-late-reference-2026-09-25.md](records-late-reference-2026-09-25.md) | a late record measured against its stream's newest record rather than its batch's median: a record appended alone is late again, 4.63 blocks a one-second read in the research's batches |
| [records-rice-2026-09-26.md](records-rice-2026-09-26.md) | the rice parameter chosen among all 64: the production corpus at 20.77 B/record in full segments and 22.83 sealed hourly, the frontend fixture unchanged, the speed within this machine's spread |
| [records-stamps-2026-09-26.md](records-stamps-2026-09-26.md) | a line's own time kept behind its record's: the production corpus at 16.55 B/record in full segments and 18.93 sealed hourly, text from 20.02 to 15.48, the frontend fixture and its reads unchanged, about 1.2 µs a text line to find its times |
| [records-merge-2026-09-26.md](records-merge-2026-09-26.md) | a quiet stream's small segments merged four of a size, each keeping its place for Follow: the corpus sealed hourly at 16.77 B/record against 18.93, every record written again 1.53 times, the operator's queries and a follower behind by the whole corpus measured |
| [records-spans-2026-09-26.md](records-spans-2026-09-26.md) | the time index walked within each width of block: a one-second read at the start of ten million records from 2.16 to 1.31 ms, the same as at their end, the blocks fetched unchanged, a byte a block in the file |
| [records-late-2026-09-26.md](records-late-2026-09-26.md) | a late record measured against the newest its stream showed before it and late at ten seconds: one-second reads of the late fixture at 2.93 blocks in flushes of 1024 and batches of 16,384 alike, against 5.24 and 4.63 |
| [records-lines-2026-09-26.md](records-lines-2026-09-26.md) | another program's lines through a writer that joins stack traces and finds levels: the corpus's 1.33 million entries as 1.06 million records, 85 % with a level, 5.3 % less file, every container's errors in 31 blocks |
| [records-load-2026-09-26.md](records-load-2026-09-26.md) | one-second reads beside a writer appending and sealing: p50 1.67 to 1.86 ms and p99 2.69 to 3.73 ms with two readers, under 67 MiB resident and a write-ahead log near a megabyte |
| [records-follow-2026-09-26.md](records-follow-2026-09-26.md) | a follower far behind keeps the blocks it fetched, block ids never given twice and a place building only its rows: the whole corpus followed fetching 21.4 MB against 81.2, in 2.56 s against 2.95 |
| [records-levels-2026-09-26.md](records-levels-2026-09-26.md) | levels found in colour, zerolog's letters and Redis's marks, and logfmt lines kept as their pairs: the corpus's records without a level from 14.9 % to 2.0 %, 30,521 logfmt lines found by their pairs, the file 0.1 % larger |
| [records-text-2026-09-26.md](records-text-2026-09-26.md) | text templates with typed numbers measured against zstd on the corpus, 10.61 to 11.38 B/record against 9.37, and not built; a segment's text at the better-compression level: the corpus at 16.24 B/record in full segments, the speed gates unchanged |

## 26 September 2026 — kv

| | |
|---|---|
| [kv-mechanics-2026-09-26.md](kv-mechanics-2026-09-26.md) | what kv's mechanics cost before the engine exists: durable Sets a transaction each against a group, point Gets with and without View's transaction, a LoseAtMost counter's flush, the file by object at 1 and 4 KiB pages, Clear, and production request rates as aggregates |
| [kv-engine-2026-09-26.md](kv-engine-2026-09-26.md) | the kv engine on its five cases against hand-written tables, and bare reads and writes against its prototype: grouped Sets at 43,002 a second against 53,338, reads at 289,717 against 244,127, every case 25 to 190 times the tables at 512 goroutines |

## 27 September 2026 — jobs

| | |
|---|---|
| [jobs-mechanics-2026-09-27.md](jobs-mechanics-2026-09-27.md) | what jobs' mechanics cost before the storage is settled: a million jobs due in one minute drained from four layouts, where a lease lives, the file by object, values in the row and spilled, grouped Enqueues, a Work loop and its wake-up, a handler's own writes, and raw Claim and Ack |
| [jobs-engine-2026-09-27.md](jobs-engine-2026-09-27.md) | the engine under a burst: a Work loop that wrote twice for a job fixed, two jobs a worker, 350 to 41,820 jobs a second from 1 to 512 workers; a random key halving a burst, keys kept apart in a prototype 2.6 times faster; a million-job queue opened in 110 ms; sqldb's grouped inserts at 63,727 a second |

## 27 September 2026 — blobs

| | |
|---|---|
| [blobs-mechanics-2026-09-27.md](blobs-mechanics-2026-09-27.md) | where a blob's bytes go before the engine exists, on Linux and Windows: inline up to 16 KiB beats a file both ways, a file above it; a reader keeps its bytes through a delete only when opened through an `os.Root` on Windows; a pack gains 1.3 to 1.9 times on Linux and loses on Windows; a million files created steadily, linked faster than copied; a checked whole read at 2 GB/s; a large upload synced every 256 MiB |
| [blobs-engine-2026-09-27.md](blobs-engine-2026-09-27.md) | the public blobs engine beside its prototype on Windows and Linux: placement, 4 GiB streaming writes, concurrent uploads, readers beside scrub, and Usage over 100,000 objects; raw logs and reproduction commands |
| [blobs-write-2026-09-27.md](blobs-write-2026-09-27.md) | the Windows write gap profiled: rooted creation and rename account for 97% of summed syscall delay; admitting one at a time raises concurrent 64 KiB writes 4.3 to 6.8 times in paired runs, preserving file syncs, publication and recovery |
| [blobs-completion-2026-09-27.md](blobs-completion-2026-09-27.md) | long Put gets an optional memory-reserved 64 KiB buffer: 23% less time on Windows and 9–11% on Linux; mixed reads and mutations, actual scheduled scrub, forced Windows rename retries, 64 concurrent large uploads within finite budgets, a million-object Usage, and cold or uncached read diagnostics |

## 27 September 2026 — readability and diagnostics

| | |
|---|---|
| [readability-2026-09-27.md](readability-2026-09-27.md) | four complete engine reads, conservative comment cleanup and two metrics names clarified; independent engineering verdicts, existing shared mechanics and candidates, and an audit of missing diagnostic events and background-log scope |
| [logging-2026-09-27.md](logging-2026-09-27.md) | background engine identity and records self-log routing, committed metrics quarantine events, per-engine Debug maintenance summaries, KV error phase and bucket, records drop reasons, and failed Close outcome |
| [modernize-2026-09-27.md](modernize-2026-09-27.md) | Go 1.27 modernizers across the root and selected bench modules, useful `AsType` without disabling errcheck, one fixed example race, a dead constant, and triage of GoLand warnings |

## 28 September 2026 — sqldb

| | |
|---|---|
| [sqldb-mechanics-2026-09-28.md](sqldb-mechanics-2026-09-28.md) | what sqldb's mechanics cost before its first full version, on Windows and in the container: a point read as a prepared statement without a transaction 38 to 73 % above today's path; `limit ?` compiled every call, 11 to 14 µs a page; a cache holding the texts in use worth half again, one smaller than them worse than none; a plan per type decoding as fast as by hand; uuids as text 1.64 times the bytes, version 7 five to six times faster to insert; a parent rebuilt with foreign keys on deleting all its children |
| [sqldb-engine-2026-09-28.md](sqldb-engine-2026-09-28.md) | the built sqldb: `One[Note]` at 86 to 95 % of a statement scanned by hand, 23 to 111 % above the transaction path it replaced; against `database/sql` as a program opens it, 24 to 206 % more reads and 32 to 116 times the writes from 64 and 512 goroutines, which failed with `database is locked` there; `Insert` returning only what the database generated; a cache door not built |
| [records-read-review-2026-09-28.md](records-read-review-2026-09-28.md) | bounded candidate walks for records pages, measured against the previous engine in two alternating Linux container passes; broad pages use much less time and memory, with the cost of two indexes shown per object |
| [rpc-mechanics-2026-09-28.md](rpc-mechanics-2026-09-28.md) | what reaching a sidecar costs from Go, Bun and Python, on Windows and in the container: a named pipe the fastest on Windows, a `Get` in 31 to 43 µs; one call in flight a round trip, 256 the sidecar's ceiling for every client; the first sender writing a connection's frames; the sidecar held back by stacks a goroutine a call grows and a collector at its default target, and at the embedded rate with 256 workers and GOGC 400; 1 MiB of credit a stream; WSL2's latency its virtual machine's |

## 27 September 2026 — kv after its review

| | |
|---|---|
| [kv-review-fixes-2026-09-27.md](kv-review-fixes-2026-09-27.md) | the review's seven defects fixed, each under a test the reviewed code fails; a hot counter 1.5 to 2.8 times faster through an atomic gate and fewer allocations; a read beside a thousand Clear marks from 146.9 µs to 10.8 through lookups of its own branches, their prefix lengths packed in one parameter; the writer's page cache at 1 to 16 MiB left to decide |

## 29 September 2026 — the server

| | |
|---|---|
| [rpc-server-2026-09-29.md](rpc-server-2026-09-29.md) | the built server through `tinystore serve` beside the prototype, in the same session, on Windows and in the container: at depth 267 to 331 thousand gets a second from Go and Bun on Windows where the prototype as its round ran it served 150 to 268, and 68 to 78 % of its best sidecar, at up to twice its CPU a get; one call in flight the round trip's; sets the group's; a point read whose context can end 27 to 35 % slower embedded, the goroutine `database/sql` starts to watch it |
| [rpc-contexts-2026-09-29.md](rpc-contexts-2026-09-29.md) | the server with point reads and grouped writes whose statements start no goroutine for their contexts, against the server before, on Windows in one session: embedded, a call's own context free at one in flight and 10 to 18 % at depth where it cost 28 to 39; through the server 6 to 18 % more gets from Go, 18 to 35 % more sets at 256; 84 to 87 % of the prototype's best sidecar at 24 to 26 µs of CPU a get against its 18; the container waits for Docker |

## 29 September 2026 — comments

| | |
|---|---|
| [comment-cleanup-2026-09-29.md](comment-cleanup-2026-09-29.md) | every comment read once: about 8 % needed an edit, mostly run-on sentences and restated names, and fifteen were stale, one on the SQL check's security boundary; width 80, field notes on their fields; both rounds done and tests green, nothing committed |

## 1 October 2026 — the runtime on ncruces

TinyStore's `main` took the measured source on 2 October 2026, `ad4f047` and
the self-summary experiment after it; the rejected idle-slot candidate,
`eeb0aea`, stays on `research/runtime-hot-paths`.

| | |
|---|---|
| [runtime-continuation-2026-10-01.md](runtime-continuation-2026-10-01.md) | saved modernc/ncruces revisions on local Linux containers and the existing Yandex VM; every engine, the application stack, Go/Bun/Python clients, rejected cancellation and idle-slot prototypes, corrected metrics bounds, process crash smoke and binary weight |
| [consumer-memory-2026-10-01.md](consumer-memory-2026-10-01.md) | independent small consumers: root-only and one engine at a time, natural startup versus GC, matched application idle/load memory, an actual bitwise-checked raw TSBS file, and interleaved Go/Bun/Python modes |
| [self-summary-2026-10-01.md](self-summary-2026-10-01.md) | separate experiment branched from the checked runtime: opt-in self reports, directory-v4 exact aggregate summaries, eight interleaved saved-revision comparisons, raw equivalence, and TSBS file pages by object |


## 7–8 October 2026 — Rust and native SQLite research

The first four rounds are preserved exploratory runs whose harnesses were
uncommitted when measured. The deeper-optimization round commits its harness
before measurement. Each comparison uses its own same-session baseline.

| Report | Scope |
| --- | --- |
| [Rust research synthesis](rust-research-summary-2026-10-08.md) | findings across all rounds, SQLite linking, memory bounds, production gates and an unmeasured low-level adapter plan |
| [Algorithm kernels](rust-kernels-2026-10-07.md) | 54 deterministic fixtures: metrics preparation/codecs and records packing |
| [Matched native SQLite](sqlite-native-2026-10-07.md) | wrapper/backend reads, FULL writes, version/source/build parity and static linkage |
| [Synchronous metrics port](metrics-native-2026-10-08.md) | full ingest, read, stream, aggregate, maintenance and retention paths through SQLite |
| [First optimizations and Rayon](metrics-optimization-2026-10-08.md) | fixed exact accumulator, allocation changes, ordered bounded parallelism and RSS |
| [Deeper optimizations](metrics-deep-2026-10-08.md) | word kernels, shared buffers, fused queries, operation specialization, LTO/native/PGO and profiles |
| [SQLite adapter and rusqlite followup](sqlite-adapter-2026-10-08.md) | local Linux/WSL2 paired arena/metadata/lookaside trials, raw statement loops and three small rusqlite patches; no general engine gain, a head-buffer interaction, full source hashes and preserved failures |
| [Records algorithms and native slice](records-native-2026-10-08.md) | production head cross-reads, controlled compatible sealed artifacts, public Apache text and typed records, kernels, pagination/follow, FULL writes and explicit codec limits |
| [KV algorithms and native slice](kv-native-2026-10-08.md) | public Go/native operation parity, typed/raw values, versions/CAS/TTL, branch scans/clears, counters, kernels and native SQL controls |

[Raw-data publication provenance](data/publication-provenance.json) preserves
original hashes and distinguishes translated documentation from measured code.

## 9 October 2026 — matching work in the native slices

| Report | Scope |
| --- | --- |
| [Records query and ownership optimizations](records-optimization-2026-10-09.md) | old/new native and public Go comparisons: selective materialization, bounded page selection, Follow block/cache paths and shared owning strings |
| [KV write normalization and optimizations](kv-optimization-2026-10-09.md) | equal-result writes, borrowed SetEntry, precomputed branch paths and cached transaction commands, with old/native/Go controls and separate phase/sync diagnostics |

## 9 October 2026 — current metrics storage density

| Report | Scope |
| --- | --- |
| [Groups, inline bodies and page layout](metrics-layout-2026-10-09.md) | current production-Go files, exact-byte controls, rowid versus WITHOUT ROWID, group/inline/page variants, full-file/dbstat accounting and read/retention controls |
| [Immutable payload packs and range reads](metrics-payload-2026-10-09.md) | fixed encoded blocks, compact pack addresses, incremental BLOB reads, metadata/index costs and partial-retention dead space |

## 10 October 2026 — the Rust core's own engines

| Report | Scope |
| --- | --- |
| [The Rust slice against the Go engines](rust-slice-2026-10-10.md) | kv, sql and jobs of the `rust` branch beside the Go engines in process and through Bun: a call at a time and 64 at once, reads by the callers at once, memory, a later commit measured against the round's for the two bounds it found, the SQLite build's shared page cache, whose flag cost reads by many callers 4.6–9.3×, a commit's callers waking one another, which gave 64 writers 1.3–1.5×, the mutex of SQLite's that holds two to four readers back, and a rented KVM server for how much of it is the host; then the Bun program's one thread, whose five commits read keys 2.5× and 1.19× again with 64 in flight, at 37% of a bare loop over the core, and a commit that does not wait for the disk, 22–96× to one writer and nothing to a thousand |
| [The protocol's codecs written out](rust-codecs-2026-10-10.md) | the codecs `crates/protocol` writes for the core and the Bun SDK, a tree of values and a table of fields before and a reader and a writer a message after: keys through Bun 1.05–1.08×, 25,000 rows 1.21–1.24×, and a bare loop over the core that fell to 0.70× with 256 in flight while answers grew their buffers under glibc's arena lock, and reads 1.07–1.12× once each message reserves its bytes |
| [What a store holds in memory](rust-memory-2026-10-10.md) | the Rust core's store beside Go's before it opens, open, after a case and after a rest, in process, inside Bun and as the server beside it: 3.4 MiB open to Go's 5.5, a server of 5.8 to 11 and 1.3–3.1× less at rest; an SQL database that never closed its idle readers, and memory glibc keeps that `malloc_trim` hands back |

## 11 October 2026 — the records port

| Report | Scope |
| --- | --- |
| [The Rust port against the Go engine](records-port-2026-10-11.md) | records of the `rust` branch beside the Go engine at `e81a050` on 1.71 million production records: 17.50 B a record against 17.64 without FSE, by column; each of the Go engine's codings turned off in turn, FSE worth 0.15 and typed quoted values 0.26; libzstd 1.5.7 against klauspost/compress on the same lines, 10.44 B a line at level 7 against 13.06; and the exact filter, single trace and absent context the port lost on 9 October, now 14.1, 0.17 and 1.9 ms against 18.5, 0.45 and 3.0, on Windows |

## 15 October 2026 — scaling research before implementation

| Report                                                         | Scope                                                                                                                                                                                                           |
| -------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [Applying SQLite pages](scaling-pages-2026-10-15.md)           | interim probe of SQLite 3.53.2: the two header counters that defeat raw byte equality, schema replacement in one statement, and the exact boundary of a canonical page checksum                                 |
| [Cascade, recovery and fan-out](scaling-cascade-2026-10-15.md) | paired measurements: 140 children, star versus 7 × 20, 20× lower root egress and 5% more total traffic; 100-state catch-up in 4 requests; page amplification for five engines and the cost of snapshot scanning |
| [Implementation handoff](scaling-handoff-2026-10-15.md)        | per-file ownership, a relay's local databases, embedded readers and pending intents, sync acknowledgements and fencing, commit and checkpoint seams, and the remaining product gates                            |

## 15 October 2026 — WAL capture and recovery

| Report | Scope |
| --- | --- |
| [WAL architecture and recovery boundaries](scaling-wal-design-2026-10-15.md) | interim design, native commit capture, FULL vs guarded feed, ACK and failure contracts before timing |
| [WAL capture, crash recovery and propagation](scaling-wal-2026-10-15.md) | paired snapshot/WAL comparison, 27 abrupt workers, sync/forward/apply ablations, batching and explicit reliability limits |

## 15 October 2026 — sustained WAL capture

| Report | Scope |
| --- | --- |
| [Sustained WAL experiment plan](scaling-wal-load-design-2026-10-15.md) | component controls, mixed workload, bounded cache, WAL/disk admission and explicit transaction-envelope limits |
| [Sustained WAL capture costs and bounds](scaling-wal-load-2026-10-15.md) | minute-long mixed controls, component ablations, RSS/WAL pressure, three-minute soak and sync attribution |

## 15 October 2026 — snapshots, retention and sender

| Report | Scope |
| --- | --- |
| [Replication Engine interim design](scaling-history-design-2026-10-15.md) | short-reader snapshot plus WAL overlay, segmented byte/age retention, persistent delivery and slow-peer feasibility limits |

## 15 October 2026 — Channels, Locks and index costs

| Report                                                             | Scope                                                                                                                                                               |
| ------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [Channels: fan-out and path subscriptions](channels-2026-10-15.md) | broadcast, shared ring and bounded queues; delivery/loss/p50/p99, slow subscribers, backlog RSS, exact/subtree routing, COMMIT order and stream credit              |
| [Locks: contention and fencing](locks-2026-10-15.md)               | transactional KV baseline, conditional SQL, wake-all and FIFO admission at 10/100/1000 clients; TTL/renewal/semaphores, SIGKILL, fairness and Jobs reuse boundaries |
| [FTS5 and R*Tree costs](indexes-2026-10-15.md)                     | 100k synthetic rows, insert/update/delete/query, per-object storage, WAL, held readers and monolithic rebuild; proposed chunked frontier algorithm                  |
| [Implementation handoff](channels-locks-handoff-2026-10-15.md)     | committed prototypes, raw evidence, runtime-neutral architecture, current-source traps and the gates still required before product implementation                   |

## Follow-up: first-principles architecture and integration

Incremental publication; static measurements are complete, concurrent matrices are in progress.

- [Indexes from first principles](index-foundations-2026-10-15.md)
- [Channels with real Bun receivers](channels-wire-followup-2026-10-15.md)
- [Locks with the actual grouped Core writer](core-locks-followup-2026-10-15.md)
- [Per-pass measurement tables](index-foundations-measurements-2026-10-15.md)
- [Additional research decision matrix and handoff](followup-handoff-2026-10-15.md)
- [Pingmon's metrics.db, and records' search by trigrams](pingmon-storage-2026-10-27.md)
- [A day of metrics by the hour, where its time went and what took it away](metrics-day-2026-11-24.md)
- [What a day of metrics costs to take from the file](metrics-day-reads-2026-11-24.md)
- [A count from its rows' own counts, tried on the walk's traits](walk-count-spike-2026-12-06.md)
- [What the walk changed, on a store anyone can write](walk-2026-12-06.md)
- [The walk under every metrics read, and the day's chart again](walk-2026-12-07.md)
