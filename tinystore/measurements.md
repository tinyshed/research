# The measurements

Every number this design rests on, with what produced it. A figure without its
environment is an anecdote, so each section says what the fixture was, how many
samples it held and what was excluded from the file it measured.

Unless a section says otherwise: `linux/amd64`, Go 1.27, `modernc.org/sqlite`
v1.59, `klauspost/compress` v1.19, on a Ryzen 7 7700. Every SQLite file was
measured after `pragma wal_checkpoint(truncate)`, or the number would include
whatever the write-ahead log happened to be holding. Heavy measurements run in
a linux container, or they cannot be compared with the rest:

```sh
docker run --rm -v <repo>:/src -w /src -e TINYSTORE_SPIKE=1 golang:1.27   go test ./spike -run <name> -v -count=1
```

The codec's own gates need no container and no flag:

```sh
go test ./codec
go test ./codec -run '^$' -fuzz FuzzDecode -fuzztime=20s -parallel=2
```

## The adaptive codec against the one it replaced

Docker `golang:1.27`, linux/amd64, modernc SQLite 1.59.0, zstd 1.19.0. The codec
fixture uses 64 seeded blocks per workload and compares identical inputs with
the original varint-time/raw-float/zstd encoder. Times are averages of 200 calls,
not concurrent throughput. Payload figures include the new envelope and checksum.

| 240-sample workload          | old payload B/sample | adaptive | encode / decode |
|------------------------------|----------------------|----------|-----------------|
| constant                     | 0.171                | 0.142    | 3.81 / 1.22 us  |
| integer walk                 | 1.266                | 0.671    | 23.96 / 1.66 us |
| integer counter              | 1.424                | 0.808    | 22.18 / 1.93 us |
| temperature, tenths          | 1.719                | 1.792    | 25.67 / 5.38 us |
| sine                         | 8.117                | 7.946    | 15.26 / 8.47 us |
| noisy float walk             | 7.415                | 6.644    | 18.01 / 7.11 us |
| random IEEE-754 bits         | 8.142                | 8.108    | 15.53 / 1.71 us |
| integer walk, jittered times | 3.538                | 2.590    | 23.11 / 2.47 us |

At 8/16 samples, integer payloads changed from 7.342/4.793 to 5.230/2.625
bytes per sample. Temperature changed from 9.125/6.312 to 10.625/7.085. That
regression was real, and it was the hole scaled decimals were written to close;
the section below is the same fixture after they existed. Chimp and lossy
transforms are still not implemented.

The SQLite comparison writes 10 000 blocks of 240 samples per case, with foreign
keys and expiry/reference indexes enabled. Main-file sizes are measured after
checkpoint and exclude registry, head and WAL. The shared-key candidate changes
the clustered block table to a rowid table with a unique `(series_id,start_ts)`
index, and gives the payload the same integer PK with `ON DELETE CASCADE`:

| workload        | old codec, existing schema | adaptive, existing schema | adaptive, shared key |
|-----------------|----------------------------|---------------------------|----------------------|
| integer walk    | 1.809 B/sample             | 1.152                     | 1.101                |
| integer counter | 1.966                      | 1.263                     | 1.212                |
| noisy float     | 9.124                      | 9.124                     | 9.062                |

The noisy payload shrank, but both sizes still occupy the same number of SQLite
pages in this fixture. Summary scans of 10 000 blocks averaged 0.761/0.776 ms
for integer existing/shared-key tables, 0.768/0.781 ms for counters and
0.897/0.904 ms for noisy floats. Cascade cleanup was checked. Shared keys are a
promising schema candidate; these are not production migrations or range-query
benchmarks, and changing clustering still needs representative range reads.

## Decimals as the integers they were written as

Sizes are platform-independent and were measured on Windows, on the same
fixtures as the section above; the times were measured there too and are
comparable only with each other, not with the docker numbers.

| 240-sample workload | before the scaled path | after | what it chose |
|---------------------|------------------------|-------|---------------|
| temperature, tenths | 1.792 B/sample         | 0.379 | scaled        |
| everything else     | unchanged              |       | unchanged     |

Five decimal shapes, 240 samples each, all of which the encoder chose the
scaled representation for and every one of which round-trips bit for bit:

| written as             | payload        |
|------------------------|----------------|
| tenths of a degree     | 0.379 B/sample |
| hundredths, walking    | 0.258          |
| money, two places      | 0.287          |
| a percentage in tenths | 0.229          |
| thousandths, walking   | 0.275          |

What it costs to look for a scale, measured against the same code without it,
300 encodes of a 240-sample block on a Ryzen 7 7700:

| workload | encode before | after   |
|----------|---------------|---------|
| integer  | 23.6 us       | 25.0 us |
| float    | 18.0 us       | 18.9 us |

Decoding is unchanged: a scaled sample costs one division more than an integer
one. The product is rounded rather than truncated, and that is not a detail:
573 of the 9999 two-place decimals multiply to just under the integer they were
written as, so truncating would refuse a 240-sample block of them with
probability about one minus seven in ten million. The first version of this had no ceiling on the scale, and a noisy float
walk — where every value happens to have a thirteen-digit decimal form that
divides back exactly — took **95.9 us** to encode a block it then discarded for
being too large. Capping the scale at nine places returned that to 15.3 us and
changed no payload size anywhere, which is the measurement behind the ceiling
rather than a taste for round numbers.

In the file, with the schema unchanged and both maintenance indexes still in
place, `TestWhatASummaryCostsWhenItIsNotWholeNumbers` on 10 000 blocks:

| workload            | before         | after |
|---------------------|----------------|-------|
| temperature, tenths | 2.342 B/sample | 0.865 |

Dropping the foreign-key index, which is the removal that owes nothing, puts
that at 0.783; dropping the expiry index as well would put it at 0.682, with
the debt described in [research.md](open-questions.md).

## Immutable microchunks against a row head

Small historical blocks and microchunks have different overhead. The new
experiment stores a microchunk inline in one `WITHOUT ROWID` row with
`series_id,start_ts,end_ts,count,body`, without full summaries or a payload table.
Both use the implemented codec. Only strictly safe samples are packed, and
`sealed_before` advances with the move from head to chunk in one transaction.

The experiment runs 10 000 synchronised daily series for 90 days with 30-day
retention and the same integer values as the head baseline. It uses 500-series
transactions, one per-series GC timestamp covering both head rows and chunks,
and validates exact retained samples from a snapshot throughout the run.
Encoding is inside the writer in this serial prototype; optimistic off-writer
compaction and concurrent late arrival are not established by this experiment.

| representation     | physical peak | projection to 1M + old registry | WAL bytes/input sample | warm read p50/p99 |
|--------------------|---------------|---------------------------------|------------------------|-------------------|
| row head           | 6.375 MiB     | 771.8 MiB                       | 641.4                  | 24.9 / 87.7 us    |
| immutable chunk=8  | 4.859 MiB     | 620.2 MiB                       | 268.5                  | 21.0 / 80.7 us    |
| immutable chunk=16 | 5.027 MiB     | 637.0 MiB                       | 297.9                  | 27.0 / 113.0 us   |

The projection adds the earlier 134.3 MiB registry; that registry was not rebuilt
here. WAL autocheckpoint is disabled for accounting, each simulated day starts
with a truncated WAL, and the file length before the next checkpoint is summed.
These are serialized WAL bytes under that batching policy, not SSD write bytes
or a proposed production checkpoint schedule. Reads are 100 warm single-series
queries at the end; they do not establish concurrent query p99. The run takes
8.4/11.0/9.6 seconds for head/chunk8/chunk16, respectively.

Chunk8 saves about 20% total projected disk and 58% of WAL bytes on this fixture.
That is useful but below the research's hoped-for 35% total disk reduction; it
does not justify making a third storage level mandatory yet. It remains a spike
until sparse-to-dense transitions, idle-series expiry, concurrent late writes
and mixed values prove the complexity worthwhile. Mutable BLOBs are unmeasured.

## Where the value stream still has meat

`TestWhereTheValueStreamStillHasMeat`, 64 blocks of 240 samples per workload,
the same fixtures as everywhere else, measured on Windows. Every column is bits
per delta over the block's ZigZag deltas, and every compressed column includes
whatever table or frame that coder needs, one per block — because one per block
is what the codec writes.

| workload            | simple8b | fixed width | zstd | huff0 | order-0 entropy | distinct symbols |
|---------------------|----------|-------------|------|-------|-----------------|------------------|
| integer walk        | 4.26     | 4.00        | 8.44 | 3.36  | 3.17            | 9                |
| integer counter     | 5.36     | 5.00        | 8.44 | 3.77  | 3.46            | 11               |
| temperature, tenths | 1.87     | 2.00        | 2.74 | 1.71  | 1.56            | 3                |
| integers, jittered  | 4.24     | 4.00        | 8.44 | 3.36  | 3.17            | 9                |

Four things.

**Simple8b pays for the widest value in each word**, so a fixed width over the
whole block is 0.26 to 0.36 bits a delta cheaper on three of the four. On
temperature it is the other way round, because long runs of narrow values let
the selector take a more capacious word. Neither wins everywhere, which is an
argument for both being candidates rather than for replacing one with the other.

**zstd refuses to entropy-code a block this small.** Fed one byte per delta it
returns 8.44 bits a delta — the 239 bytes stored raw plus a 13-byte frame. So
"let the general compressor do the entropy coding" does not work at 240 samples,
which is worth knowing before anyone proposes it again.

**`huff0` lands within 6 to 9 percent of the order-0 entropy, table included**,
and it is not a new dependency: it is a package of `klauspost/compress`, which
is already in the module for zstd. On a counter that is 5.36 bits a delta down
to 3.77, which is 0.199 bytes a sample off the payload.

**The bound itself is the news.** The gap between what we write and the order-0
entropy of the delta alphabet is 20 to 35 percent, on alphabets of three to
eleven symbols. That is larger than anything the XOR-family candidates are
expected to find on the same data.

Two corrections to this measurement, both caught by rerunning it rather than by
reading it. The first version compared the width of each delta on its own,
which is not what Simple8b charges; the second compressed all 64 blocks as one
stream, so zstd found repetition between blocks that a per-block encoder cannot
have, and reported a triumphant 0.05 bits a delta for temperature.

## The whole file, after the night of 21 September

Ten thousand blocks of 240 samples a class, one thousand series, measured after
a checkpoint with `dbstat` dividing the file by object. The schema is the one
the retention measurement chose — no foreign key, retention that walks series —
with a summary shaped by the kind of series and a span in place of the absolute
last timestamp. [night-log.md](reports/night-log.md) has every step that got here,
including the ones that failed.

| class             | at the start of the night | 4 KiB pages | 8 KiB pages |
|-------------------|---------------------------|-------------|-------------|
| integer walk      | 1.147                     | 0.727       | **0.720**   |
| integer counter   | 1.258                     | **0.746**   | 0.761       |
| decimal gauge     | 0.865                     | **0.521**   | 0.532       |
| noisy float       | 9.119                     | 8.909       | **7.281**   |
| the four averaged | 3.097                     | 2.726       | **2.324**   |

Where an integer walk's 0.720 goes:

| part       | bytes a sample | what it is                                          |
|------------|----------------|-----------------------------------------------------|
| payload    | 0.455          | 3.38 bits a delta, against an entropy bound of 3.17 |
| metadata   | 0.213          | 51 bytes of block row                               |
| indexes    | 0.017          | one entry a series                                  |
| page waste | 0.034          | bought and unused                                   |

Eight kibibyte pages looked like fifteen percent of a mixed file until the
write-ahead log was measured beside them: they cost an integer workload 47
percent more journal, 2.84 bytes a sample against 4.19, for a file that is
slightly larger. The float class's waste is better removed by closing its
blocks at about 1300 bytes, where three rows fill a 4 KiB page instead of two —
that alone takes it from 8.958 to 7.574 with no extra journal at all.

## Where a dense block's bytes actually are

`TestWhereADenseBlocksBytesAre`, 10 000 blocks of 240 whole-number samples,
1 000 series, written in one transaction and measured after a checkpoint. The
breakdown is `dbstat`, which reports each b-tree's own pages, so it is a
division of the file rather than a difference between runs. Sizes do not depend
on the platform, so this one was run on Windows; the timings are warm local
runs of `select sum(count), sum(sum) from blocks`, twenty of them, and are
comparable only with each other.

| layout                                         | file           | summary scan |
|------------------------------------------------|----------------|--------------|
| as measured                                    | 1.147 B/sample | 0.73 ms      |
| summary columns declared `integer`             | 1.147          | 0.73 ms      |
| no summary columns                             | 1.044          | n/a          |
| payload keyed by the block, not by a surrogate | 1.147          | 0.75 ms      |
| the same, without the expiry index             | 1.046          | 0.80 ms      |
| without either maintenance index               | **0.964**      | 0.74 ms      |
| body inside the block row                      | 1.094          | 2.13 ms      |
| the same, without the expiry index             | 0.993          | 2.16 ms      |
| key and body only                              | 0.833          | n/a          |

The 275.3 bytes a block of the first row divide like this:

| object                                           | bytes a block | bytes a sample |
|--------------------------------------------------|---------------|----------------|
| `payloads`, of which 160.8 is the payload itself | 176.5         | 0.736          |
| `blocks`                                         | 54.5          | 0.227          |
| `block_expiry`, over `end_ts`                    | 24.2          | 0.101          |
| `block_payload`, over the foreign key            | 19.7          | 0.082          |
| schema                                           | 0.4           | 0.002          |

Three results, each against an expectation.

**SQLite already stores an integral value in a `real` column as an integer, in
a `STRICT` table too.** Declaring the summary columns `integer` changed nothing,
byte for byte. What the summary really costs is the difference against dropping
it, and that depends on the data rather than on the declaration —
`TestWhatASummaryCostsWhenItIsNotWholeNumbers`, same fixture:

| values             | `blocks` b-tree | the summary's share |
|--------------------|-----------------|---------------------|
| whole numbers      | 54.5 B/block    | 24.6                |
| tenths of a degree | 60.6            | 30.7                |
| noisy `float64`    | 91.3            | 61.4                |

Eight bytes a column when the value is not integral, which is 0.256 bytes a
sample for a noisy series.

**Giving the payload the block's own key saves nothing.** It removes the
19.7-byte foreign-key index and 3.3 bytes of `payload_id`, and the composite
key it puts in the payload table costs 23. The earlier 0.051 came from a
different schema — a rowid block table with a unique index — and does not
generalise.

**The body inside the block row is worse on both counts.** It is larger
(0.993 against 0.964) and its summary scan is three times slower, and the page
counts say why rather than leaving it to a story: the block b-tree grows from
54.5 to 238 bytes a block, so a scan that wants eleven columns turns four times
as many pages.

What reaches 0.964 is neither a codec nor a clustering change: it is dropping
two maintenance indexes, and the two are not equally free. `block_payload`
exists only so that deleting a payload can find the block pointing at it, which
two deletes in one transaction do for nothing, so `1.046` is available against
one gate — that no payload outlives its block. `block_expiry` finds expired
blocks across the whole file, and removing it is a claim about a retention pass
that walks series instead, which is not measured here. Until it is, `0.964` is
a number with a debt against it and `1.046` is the one to quote.

## A million series

The design target is that the format and the query model hold about a million
active series without being redesigned, which is not the same as letting an
embedded installation have a million. Two shapes of the same million, generated
as telemetry would really send them — fifty thousand installations, twenty
series each, one label of enormous cardinality beside three small ones —
measured in a `golang:1.27` container on linux/amd64:

|                                     | in memory | in SQLite |
|-------------------------------------|-----------|-----------|
| register a million series           | 461 ms    | 8.51 s    |
| index 3.25M postings                | included  | 5.51 s    |
| heap the registry holds             | 171.2 MiB | 1.8 MiB   |
| file                                | —         | 134.3 MiB |
| resolve one series, the ingest path | 157 ns    | 4.51 µs   |
| select `kind=mysql`, 62 500 series  | 2 µs      | 8.86 ms   |
| intersect two labels, 33 340        | 7.28 ms   | 41.6 ms   |
| select one installation, 20 series  | 2 µs      | 111 µs    |
| open cold and count                 | —         | 17 ms     |
| select after that cold open         | —         | 102 µs    |

The file splits 91.1 MiB of strings and series against 43.3 MiB of postings.
RSS is not in the table because the million generated series dominate it in
both runs; it measures the harness, not the registry.

The row that decides the shape is not in the table at all: **loading every
posting list back into memory costs 961 ms and 20.4 MiB**. Postings are cheap
to hold and the fingerprint index is what costs — 171.2 minus those 20.4 is a
map from a label set to a series id, and it is the part that does not fit a
small container.

So the split follows the measurement rather than taste. SQLite holds the truth,
which is what the tables in [design.md](https://github.com/tinyshed/tinystore/blob/0936f0f6487202923315178fb0a4976e59f28f05/docs/design.md) already said and what
a 17 ms cold open makes free. Postings are held in memory, because 20 MiB buys
a selector four thousand times faster. Resolving a label set to a series id is
a bounded cache over the file, because at an embedded twenty thousand series it
holds everything and at a million it holds the working set.

What that leaves is one number per workload rather than one promise:

```text
telemetry, 11 samples/s    4.51 µs uncached is 0.005% of a core
a 15s scrape, 66k/s        4.51 µs uncached is 30% of a core, so the cache is
                           what makes that rate possible at all
```

The harness is `spike/`, skipped unless `TINYSTORE_SPIKE` is set, so
re-measuring costs one command rather than an argument.

## A block, a head and a reader at the same time

The second spike packs what arrives, and runs a writer, a compactor and a
reader against one file at once. Same container, linux/amd64.

### What a block costs at each size

One synthetic gauge, 30 720 samples, cut into blocks of different sizes. The
payload is varint timestamps, raw float bits and zstd; the overhead is what
SQLite adds on top of it.

| samples per block | on disk per sample | payload per sample | overhead |
|-------------------|--------------------|--------------------|----------|
| 60                | 12.00 B            | 8.54 B             | 41%      |
| 120               | 9.87 B             | 7.78 B             | 27%      |
| 240               | 9.60 B             | 7.44 B             | 29%      |
| 480               | 9.47 B             | 7.33 B             | 29%      |
| 960               | 9.20 B             | 7.28 B             | 26%      |
| 1920              | 8.13 B             | 7.26 B             | 12%      |

Small blocks are expensive and large ones are not: the curve falls all the way
to 1920 samples. That contradicts the four-hour row in the table above, which
measured 86% against an hour's 16%, and the contradiction is not resolved — the
two harnesses differ in what they store, so what this says is that **the byte
ceiling is not protecting the disk**. It protects what a query pays: a block is
decompressed whole, so one point out of a 1920-sample block costs all 1920.

The payload here is 7.3 B a sample against the 2.61 B the codec table reports
for a noisy gauge, and the difference is the data rather than the code. This
generator walks a `float64` by a random step, so every mantissa bit is noise
and `zstd` has nothing to find. A real gauge — bytes, a count, a percentage
with one decimal — carries far fewer significant bits and compresses the way
the codec table says. **What a sample costs therefore depends on how many
digits the number really has**, which is a property of the workload and not of
the format, and neither number is wrong. What is missing is the realistic
middle, and that is a measurement rather than an argument.

### A writer, a compactor and a reader on one file

Ten seconds, 200 series, blocks closed at 240 samples, a reader taking
snapshots in a loop the whole time:

```text
wrote              303 800 samples in 10.0s        30 364 samples/s
packed             192 000 samples into 800 blocks
still in the head  111 800 samples
reads               71 202 snapshots
file                 6.0 MiB
```

The head keeps more than it packs because the compactor seals only what the
watermark allows; the tail is what something late is still permitted to land
in. The log is left out of this run on purpose — its reader never pauses, which
is a load generator's habit and not a panel's, and the run below is where the
log is actually measured.

The invariant held on every one of those 71 202 reads: what one snapshot holds
— packed plus head — equalled what the same snapshot said had been written,
exactly, and the totals agreed at the end. Writing the block and deleting what
it packed in one transaction, and reading both sides in one read transaction,
is enough; nothing else was needed.

The last number wanted care rather than a conclusion, and a second run took it
apart. Forty seconds, the same writer and compactor, read the way a dashboard
reads — one reader a second, one every five, one holding half a second — and at
ten seconds a reader that holds a single snapshot open for twenty:

```text
 0–8s    4.0 → 7.7 MiB     the ordinary readers; the log barely moves
10s      9.1 MiB           the long reader arrives
12–28s   33 → 202 MiB      about 10 MiB a second, while the snapshot is held
30s+     221.1 MiB, flat   it left; writing continues and the file stops growing

passive checkpoint   419 frames in the log, 419 of them copied
the file after it    221.1 MiB
truncate             the log is 0.0 MiB and the database is 2.0 MiB
```

Two hundred and twenty megabytes of file held under two megabytes of live log. The
file size and the log's contents are different facts, and the first one alone
proves nothing — which is what the earlier run's 109 MiB was, a file size
mistaken for a diagnosis.

What governs the log is **the oldest open read transaction**, not how often
anybody reads. Three readers behaving like panels left it at 4 to 9 MiB; one
reader holding a snapshot for twenty seconds took it to two hundred. The moment
that reader left, growth stopped, because a checkpoint could advance again and
the space inside the file was reused.

Latency did not notice any of it:

```text
a reader every second      p50 293 µs, p95 546 µs, p99 562 µs, worst 647 µs
a reader every five        p50 431 µs, p95 495 µs, p99 495 µs
a write round              p50 1.43 ms, p95 10.17 ms, p99 12.69 ms, worst 42.6 ms
```

So the rule this store needs is about duration rather than frequency: a read
transaction gets a deadline, the log gets a size limit, and giving the file
back needs a `truncate` checkpoint at a moment with nobody reading. A panel
refreshing every second is not the thing to defend against; an export, a stuck
query or a paused debugger holding one snapshot is.

At 30 000 samples a second through one writer connection with a hundred and
fifty transactions a second, the embedded target of a few thousand has room;
the 66 000 a second that a million fifteen-second series would need is within
reach of the same path and has not been measured.

### What a query pays for a block size

The disk stopped arguing for a ceiling, so the ceiling had to be argued for by
the reader. A block is decompressed whole, so a panel asking for an hour of a
fifteen-second series — 240 samples — pays for whatever the block around it
holds:

| samples per block | payload | decode  | per sample | held     | decoded for 240 wanted |
|-------------------|---------|---------|------------|----------|------------------------|
| 60                | 509 B   | 2.8 µs  | 47.1 ns    | 2.0 KiB  | 240, over four blocks  |
| **240**           | 1774 B  | 6.4 µs  | 26.5 ns    | 6.7 KiB  | **240, in one**        |
| 480               | 3516 B  | 12.9 µs | 26.9 ns    | 13.5 KiB | 480                    |
| 960               | 6968 B  | 23.7 µs | 24.6 ns    | 27.0 KiB | 960                    |
| 1920              | 13879 B | 37.2 µs | 19.4 ns    | 54.0 KiB | 1920                   |

Below the window the per-sample cost doubles and the disk overhead was 41%;
above it every sample beyond the window is decompressed and held for nothing —
eight times over at 1920. The two costs meet where the block matches the window
a panel asks for, which is 240 samples and about 1.7 KiB, and that is where the
thresholds are set:

```text
targetSamples   240
maxBytes        2 KiB
```

An hour of one series then costs 6.4 µs and 6.7 KiB, so a panel over twenty
series holds 134 KiB while it draws. The hour in the original table was right;
what was wrong was the reason given for it, which was the disk.

### What a sample costs, and what that depends on

The codec table reports 2.61 bytes for a noisy gauge and 1.96 for a counter.
Measuring four shapes at 240 samples a block says the axis is not the kind of
metric at all:

| the values are         | bytes per sample |
|------------------------|------------------|
| a constant             | 0.18             |
| whole numbers          | 1.25             |
| a noisy `float64` walk | 7.43             |
| a counter of `float64` | 8.13             |

A counter coming out worst than a gauge is the giveaway. Both of the expensive
rows are full-entropy `float64`: every mantissa bit is noise, and `zstd` has
nothing to find. The cheap rows are numbers with few significant digits — which
is what bytes, request counts, connection totals and a percentage with one
decimal actually are.

So the honest sentence is a range with its reason rather than a number:
**between about 0.2 and 8 bytes a sample, decided by how many significant
digits the values carry**. Integer-like operational metrics measured 1.25
bytes; real metrics also include stable and noisy floating-point values. The
codec table's 1.96 for a counter was measured on integers; nothing disagrees,
the two were counting different data.

### What deleting raw would make a query forget

A summary for an adaptive block cannot answer a range that cuts the block in
the middle. Five-minute buckets only move that boundary error from the whole
block to five minutes. So the storage saving was measured against the semantic
cost rather than treated as a free retention step.

Thirty days of fifteen-second series, stored as block rows and payload blobs in
SQLite, projected to 30 million samples:

| values          | raw for 30d | 7d raw + 23d five-minute | summaries only |
|-----------------|-------------|--------------------------|----------------|
| whole numbers   | 45.6 MiB    | 37.4 MiB                 | 6.2 MiB        |
| noisy `float64` | 255.8 MiB   | 130.7 MiB                | 10.9 MiB       |

These are blocks and their blobs, not the whole `metrics.db`: the series
registry, live head and WAL are outside the measurement. The integer-like tier
saves only 8.2 MiB over a million samples a day, while making arbitrary range
edges inexact.

Nor is a rollup automatically smaller. The same five-minute encoding over
whole-number values costs 66% of raw at a fifteen-second interval, 155% at one
minute, 393% at five minutes and 174% at one day. A sparse series would pay more
to remember less.

The first version therefore keeps raw for the lifetime of its block. A query
uses the summary for whole blocks and decodes blocks cut by its boundaries, so
the answer stays exact. A later coarse tier may trade that property for space,
but its effective resolution has to be visible to the caller, and a sparse
block keeps raw when its rollup would be larger.

### Capacity after raw and block got the same lifetime

The density measurement held the sample count at 2.4 million and changed only
the interval. At 240 samples per block, interval does not affect storage; at a
daily interval the thirty-day span closes a block at thirty samples and row
overhead becomes visible:

| values                       | 15s / 1m / 5m / 1h | 1d             |
|------------------------------|--------------------|----------------|
| whole numbers, payload       | 1.23 B/sample      | 3.57 B/sample  |
| whole numbers, full SQLite   | 1.55 B/sample      | 5.74 B/sample  |
| noisy `float64`, payload     | 7.41–7.42 B/sample | 9.13 B/sample  |
| noisy `float64`, full SQLite | 8.94 B/sample      | 12.99 B/sample |

Here full SQLite means blocks, payloads, summaries, `series_state` and page
overhead, not the registry, live head or WAL. At fifteen seconds and thirty
days that projects to 511 MiB or 2.88 GiB for 2 000 series, and 2.49 GiB or
14.39 GiB for 10 000, depending on value entropy. The durable head measured
18.72 bytes per row; reserving one open 240-sample block per series plus the
registry moves the physical envelopes to about 520 MiB–2.89 GiB and
2.54–14.43 GiB respectively.

The earlier sparse numbers were component fixtures: 311.1 MiB for forced
monthly blocks plus registry, 843.3 MiB after adding a separately measured head,
and 2.51 GiB for forced singleton blocks. The 843.3 MiB figure was incorrectly
called a measured physical high-water. Those fixtures did not simulate live
sparse expiry and used zero-valued frontiers; they are not capacity guarantees.

The corrected design leaves a quiet tail in the durable head. Query and ingest
both enforce the retention cutoff independently of the sealed frontier. GC
deletes expired head rows directly and wholly expired blocks. A boundary block
can physically contain expired samples while every query clips them out before
aggregation. No rewrite and no one-hour forced sealing are needed.

Ninety-day daily-head simulations at 20 000 and 100 000 series, with populated
frontiers, identifiers spread up to one million and a per-series expiry index,
plateaued at 12.695 and 63.488 MiB respectively. Each holds 31 samples per series
immediately after arrival because cutoff equality is retained. Both produced
zero blocks: expiry overtook the packing threshold. Projections to one million
series plus the prior 134.3 MiB registry are 769.1 and 769.2 MiB. This excludes
WAL and remains a workload projection, not a million-series whole-process run.

The ninety-day churn run did settle. With thirty live days, whole-number data
went from a 32.7 MiB live file on day 30 to a 33.9 MiB physical file on day 90,
holding 0.9 MiB free. Noisy floats went from 188.8 MiB to 195.3 MiB, holding 6.1
MiB free. SQLite keeps the pages and reuses them; it does not keep growing.

### Which simplifications actually saved resources

The block layout comparison writes 20 000 blocks per case with matching samples,
correct payload timestamps, changing series values, populated state, enabled
foreign keys and indexes for block expiry and payload references. It measures
the physical main file after checkpoint, including page overhead:

| workload                 | separate payload B/sample | inline rowid | inline without rowid |
|--------------------------|---------------------------|--------------|----------------------|
| 240 integer-like samples | 1.858                     | 1.807        | 1.958                |
| 240 noisy floats         | 9.132                     | 8.708        | 19.565               |
| 1 daily sample           | 129.229                   | 108.134      | 101.990              |
| 7 daily samples          | 22.499                    | 19.573       | 18.900               |
| 14 daily samples         | 12.961                    | 11.469       | 11.396               |
| 30 daily samples         | 7.011                     | 6.335        | 6.485                |

Summary scans of 20 000 dense blocks took 2.45/3.00 ms for separate integer/float
payloads, versus 5.43/14.85 ms for inline rowid. These are warm local timings,
not throughput promises. Inline storage saves little on dense data and slows
summary reads; inline `without rowid` is especially expensive for noisy blobs.
Keep summaries and payloads separate. The new figures include maintenance
indexes missing from the earlier 1.55/8.94-byte fixture.

Packing sparse data earlier also did not win on this workload. A 20 000-series,
ninety-day lifecycle with safe-prefix packing, enabled foreign keys and the same
maintenance indexes logged these physical peaks:

| packing span              | samples per packed block | measured peak | 1M projection + registry |
|---------------------------|--------------------------|---------------|--------------------------|
| 7 days                    | 8                        | 16.188 MiB    | 943.7 MiB                |
| 14 days                   | 15                       | 13.801 MiB    | 824.3 MiB                |
| 30 days, head expiry wins | no blocks                | 12.695 MiB    | 769.1 MiB                |

The first two rows are the completed case results from `TestSparsePackingSpans`;
the third is the independently completed `TestSparseHeadLifecycle`. Stored
samples were decoded and compared with expected values throughout the packing
cases. Retention is logically exact in each case. A shorter span is therefore
not a default disk optimisation for these integer-like daily series.

The largest measured RAM saving was in codec configuration. At GOMAXPROCS=16,
after warm-up and GC, the live Go heap added by an encoder/decoder pair was:

| settings                                       | live heap delta | encode / decode per 240-sample block |
|------------------------------------------------|-----------------|--------------------------------------|
| defaults                                       | 25.451 MiB      | 17.19 / 7.59 microseconds            |
| one encoder and decoder worker                 | 1.601 MiB       | 16.25 / 6.52 microseconds            |
| one worker, 8 KiB window, lower encoder memory | 1.338 MiB       | 14.28 / 6.96 microseconds            |

Each setting produced 1779-byte float and 296-byte integer payloads and passed
the exact round trip. Timings average 2 000 sequential calls; this does not
measure parallel throughput or total process RSS. One shared writer codec and a
bounded reader pool are appropriate for the single-writer design. The bounded
8 KiB setting must agree with the production format's maximum decoded size;
the spike alone does not establish compatibility with every future block.

## Rust and native SQLite evaluation, 7–8 October 2026

The [final synthesis](reports/rust-research-summary-2026-10-08.md) links all five
rounds and their raw data. The first four were uncommitted exploratory runs;
the final round commits its harness before measurement. Ratios below are
within the final session, not products of earlier speedups.

| Final workload | Go, ms | Previous optimized Rust, ms | New serial Rust, ms | PGO + LTO, ms | PGO + Rayon 2, ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Read16 | 5.2531 | 2.3561 | 1.9749 | 1.6565 | 1.3387 |
| Cut avg | 2.5398 | 0.9232 | 0.7297 | 0.5583 | 0.6135 |
| Wide cut sum | 5.2648 | 2.1542 | 1.8226 | 1.4538 | 1.7874 |
| Scrape100 ingest | 6.3312 | 2.5106 | 2.6740 | 2.5135 | 2.5693 |

Five interleaved passes, 42 cases, 2070 operation timings and 90 peak-RSS
processes ran on Linux/AMD EPYC 9V74 with 3 visible vCPUs, quota 2 CPUs and
8 GiB RAM; Go1.27.1, Rust1.99.0. Fixtures fit the 1 MiB SQLite cache. SQLite
3.53.4 and zstd were embedded statically; system runtime libraries remained
dynamic. The synchronous Rust prototype omits production concurrency and
lifecycle contracts. These are single-request latency measurements.

Requested Rust allocation bytes for wide Read fell about 37% against control,
while peak RSS stayed near 27–28 MiB for all optimized Rust serial variants.
Those counters exclude native C allocations and do not establish a total RAM
budget. PGO helped read/decode-heavy work, but scrape100 showed no additional
benefit over previous Rust; Rayon helped Read16 and slowed several aggregates.
Every pass and compiler/switch comparison is in the
[deep round](reports/metrics-deep-2026-10-08.md).

## SQLite adapter followup, 8 October 2026

The [adapter and rusqlite report](reports/sqlite-adapter-2026-10-08.md) retains
two exploratory sessions on local Linux/Docker Desktop/WSL2, Ryzen 7 7700,
Rust 1.99.0, Go 1.27.1 and pinned native SQLite 3.53.4. These use their own
remeasured Rust baselines and cannot be compared numerically with the EPYC
figures above. Harnesses were uncommitted during collection by user request;
source/binary hashes, minimal crate patches and every pass are preserved.

An owned payload arena plus metadata borrowing reduced Rust allocation
requests per Read16 from 7,495 to 7,162 and per wide Read from 9,305 to 8,860,
without a useful RSS saving or a general whole-query improvement. Raw selected
row loops were initially 1.12–1.17× faster for 64/240 rows; small rusqlite inline
and scoped column-count-cache patches did not close that gap or establish a
general engine gain. FULL scrape latency was materially unchanged.

Larger lookaside increased tracked SQLite memory by 418.25 KiB per connection
pair. One mutable-head full8 read improved by about 19% against its original
Rust baseline in each of two sessions, but combining it with metadata borrowing
lost the difference. Inclusive instrumentation located most of the change in
post-snapshot processing; allocator/buffer placement remains a hypothesis.
Keep this as a specific followup question rather than a default pool setting.

## Records algorithms and native slice, 8 October 2026

The [records followup](reports/records-native-2026-10-08.md) compares the real
public Go API at `e307c48a40126aad0e2873b6bf3aaedef8115483` with a synchronous
Rust/native-SQLite slice. Six balanced passes ran on the local Ryzen 7 7700
Docker Desktop/WSL2 environment, using Go 1.27.1, Rust 1.99.0 and the same
pinned SQLite 3.53.4 archive. These are within-session exploratory ratios;
the harness was uncommitted during collection by user request.

The typed 4096-record full-head scan took 7.155 ms in Go and 3.994 ms in Rust
(1.79×). Reading the same native-produced compatible sealed bytes took
8.457/3.242 ms (2.61×), while a filtered sealed scan took 1.324/3.881 ms and
Follow127 took 0.305/1.493 ms: production Go's pruning and Follow cache matter.
The native decoder accepts production heads and its raw-fallback sealed
representation, not arbitrary production Go sealed codecs. The sealed-read
ratio is conditional on that shared representation, not a complete port.

Longer calibrated kernel passes retained identical output bytes and showed
the word reader improving width64 decode from 15.89 to 3.84 µs in Go and
11.20 to 2.88 µs in Rust. Width1 and Rice variants regressed with that reader.
An explicit arrival-key index sort reduced Go's selected stable ordering
kernel from 88.01 to 44.22 µs; this is not a measured public-engine change.

Retaining 64 results of 4096 records retained 45.0 MiB of logical content;
inclusive current RSS was about 269–286 MiB for Go and 336 MiB for native Rust.
No general native-memory saving followed. The faster fallback native seal
also produced 49,536 block payload bytes versus Go's 29,863, so its time is
reported beside payload/file/dbstat costs rather than as an equivalent-codec
speedup. The report preserves Apache/typed fixtures, complete page/follow
walks, late publication, corruption/index guards, allocation samples and all
passes. Runtime, cancellation, shared admission, retention and holder merges
remain outside the slice.

## KV algorithms and native slice, 8 October 2026

The [KV followup](reports/kv-native-2026-10-08.md) keeps the same production
baseline and matched native SQLite 3.53.4 on the local Ryzen/WSL2 host. Its
quiet window ran separately from records, pinned to CPU 2. Calibration chose
equal fixed counts, followed by six balanced passes. The following figures
are medians of same-pass Go/native elapsed ratios, not ratios assembled from
different rounds or multiplied kernel gains.

| Synchronous public path | Paired Go/native ratio |
| --- | ---: |
| Typed 256-byte Get | 1.80× |
| Raw Get | 1.78× |
| GetEntry / Has | 1.76× / 1.79× |
| 4 KiB Get / typed JSON Get | 1.90× / 1.89× |
| Scan100 | 3.08× |
| Set256 / Set4KiB | 0.97× / 0.72× |
| CAS / durable counter Add | 1.02× / 0.93× |

Read paths favored this native/backend/runtime slice. Post-run review found
that native Set additionally constructs and copies an owned Entry while Go
Set returns only an error; the Set/CAS/recreation timings need equal-result
remeasurement before attributing their differences. The short native
SQL-only safe-rusqlite/FFI control differed by 1.05×, which is not a general
wrapper or engine multiplier. Revisions, expiry, values, spill references and
orphan counts matched after every paired mutating workload.

Bulk-copy key escaping improved the selected Go loop kernel 2.61× and Rust
1.21×; the resulting Go implementation was faster than the Rust one in this
fixture. The JSON kernel favored Rust 4.75× but omits SQL and the complete
typed engine. Native allocation diagnostics use a separate binary and exclude
SQLite C allocations; process RSS includes startup and cache effects.

The retained slice verifies 56 semantic commands, physical row snapshots,
32 native value rewrites reopened through Go types, exact float/uint64 bits,
default TTL and version rules, branch clear/expiry, page/value bounds and a
proven failed-Take guard. It omits concurrent/grouped scheduling, lifecycle,
shared admission, general user transactions, custom codecs and arbitrary-byte
keys, plus config/watch/once/limiter/quota/sliding/relaxed-counter runtimes.
These exploratory local timings establish neither production readiness nor
bare-Linux or concurrent-throughput guarantees.

## KV work normalization, 9 October 2026

The [KV optimization round](reports/kv-optimization-2026-10-09.md) remeasures
public Go, the archived native slice, explicit no-result/borrowed-result
writes, precomputed branch paths and cached transaction commands in six
balanced same-session passes on the local Ryzen/WSL2 host. The no-result
path removes two Rust allocations and 263 requested bytes per Set256,
4,103 bytes per Set4KiB. Go's Set invokes SetEntry internally but reuses the
caller's key/value; the old native path deep-cloned that input.

Removing that work scarcely changed durable-write elapsed time: paired
old/normalized ratios were 0.994× for Set256 and 1.001× for Set4KiB. A separate
instrumented build attributed 98.2–99.4% of native write phase time to FULL
COMMIT. Path reuse improved the selected point read by about 4%; the combined
variant's Go/native ratios were 1.79× for Get256, 1.89× for Get4KiB and
3.11× for Scan100. Durable Set256 was 1.10×, Set4KiB about parity and CAS
1.09× in this session. These ratios do not explain changes from older sessions.

The additional 64 KiB overwrite took 1.737 ms in Go and 2.638 ms in native
Rust despite normalized return work. Separate whole-process syscall traces
found Go using fdatasync and the native amalgamation build using fsync, with
near-identical sync/write counts. This identifies a specific Unix-VFS build
candidate; its effect must be measured independently rather than attributed
to the return-copy change. The report retains fixed traces, phase/counter
diagnostics, source/binary hashes and matching committed states for all
variants. Production source remains unchanged.

An independent six-pass supplement holds the Rust source and native flags
fixed except for SQLite's documented Linux `HAVE_FDATASYNC=1` selection.
Go/native-fsync/native-fdatasync medians are 1.881/2.696/1.812 ms for 4 KiB
Set and 1.794/2.759/1.703 ms for 64 KiB Set. Native sync counts and pwrite
counts are unchanged; syscall tracing confirms only fsync becomes fdatasync.
All variants read back WAL/FULL and autocheckpoint 1000 and commit identical
states. Small Set is essentially tied with Go. This isolates a Unix-VFS build
effect in the local Linux/WSL2 environment, rather than a Rust-language or
return-copy effect. It does not substitute for power-loss validation or
establish a portable default on other operating systems.

## Records query and ownership changes, 9 October 2026

The [records optimization round](reports/records-optimization-2026-10-09.md)
compares public Go, the archived/unchanged native reader and a new native
reader on the same Go-head and compatible native-sealed files. It adds lazy
query-column decoding, ready-before-return owned spans, shared dictionaries,
bounded page selection, indexed Follow block fetching and explicit raw/off/
decoded cache variants. Results remain valid after closing the engine and
moving to another thread. The old codec restrictions remain explicit.

Six balanced same-session passes show typed full-head read improving from
4.002 ms in previous Rust to 1.370 ms in the new reader (Go 7.041 ms), and
full sealed read from 3.191 to 1.259 ms (Go 8.003 ms). Typed sealed page read
improves from 3.203 to 0.577 ms. Its filtered read improves from 3.872 to
1.519 ms but still trails Go's 1.294 ms. Turning the heap off actually helps
the full scan; changes are retained individually rather than declared
universally beneficial.

Warm repeated Follow127 is about 4.95 µs with the decoded cache, but that
is an explicit cache/ownership result. The raw-only cache is about 0.309 ms
and no cache 0.315 ms. Fresh-handle Follow127, with engine setup excluded on
all paths, is 0.557/1.642/0.403 ms for Go/old/new. The cold advancing
4096-record walk is 13.003/51.482/1.653 ms. Warm/cold and advancing/repeated
cursor scenarios are separate, with fast-cache supplementary pairs retained.

Keeping the same 64 results and 44.94 MiB logical content takes about
272–289 MiB Go RSS, 335 MiB previous-native RSS and 141.5 MiB new-native RSS.
Detaching new results into old String/Vec records raises it to about 291 MiB.
Full sealed Rust allocation requests fall from 88,819 to 649 per operation.
These observations concern the named owned representation and fixture, not
a complete process-memory budget.

The first fastest-candidate count plan was interrupted and retained
separately. The completed plan keeps identical counts within each comparison
but caps the slowest pilot's projected time at one second; fast variants can
therefore have short samples. A separate cache-only group uses its own shared
counts. Raw counts, durations and all six samples are preserved. The report
also retains the allocation-binary execute-mode repair and diagnostic-only
completion; successful timings were not repeated. Original code/fixture/
binary hashes remain intact, and production source is unchanged.

## Current metrics physical layout, 9 October 2026

The [group/inline/page study](reports/metrics-layout-2026-10-09.md) starts from
production e307c48 files with current v4 exact summaries, shared clocks,
32-slot groups and inline16. Public Go APIs build and bitwise-check all
5,090,400 TSBS and 12,431,885 Alibaba samples, including durable quiet heads.
The original complete files occupy 4,665,344 and 7,843,840 bytes respectively.
Heavy work runs serially in the same local Ryzen7 7700 Linux/WSL2 environment,
with pinned native SQLite3.53.4/rusqlite0.40.1 and exact source/input hashes.

Fresh original-byte controls occupy 4,534,272/6,774,784 bytes. Alibaba's large
original-to-fresh difference is chiefly series_state occupancy after growing
and shrinking heads: 1,253,376 to 188,416 bytes with identical rows, not a
layout gain or nonzero freelist. Its WITHOUT ROWID groups own 1,904,640
overflow-page bytes, of which 1,590,552 are unused.

Changing only the groups table to ROWID plus its charged composite UNIQUE
index gives 5,324,800 bytes on Alibaba, 21.40% below its fresh control; TSBS
instead grows 0.45%. Rowid plus experimental inline32 gives 5,230,592 bytes
on Alibaba, including a separately controlled native metadata-compression
effect. Wider thresholds regress there; no universal page/group/inline winner
is established. All microblock value/clock/exact-summary bytes remain checked.
The study retains 126 density files, 504 read timings, 126 publication and
126 retention traces, each timed candidate with six balanced passes, plus
15 production Go public-API cross-reads of compatible formats. Retention
reports live visibility, stable payload addresses, WAL, freelist and VACUUM
separately. These synchronous layout operations omit production scheduling.

The [payload-pack study](reports/metrics-payload-2026-10-09.md) has its own
fresh controls and must not be multiplied into those layout percentages.
The initial0x50 directory wraps old references; compact0x51 replaces obsolete
IDs inside one compressed stream, with same-format unpacked and rowid controls.
All120 variants replay immutable encoded bodies/clocks; eight full replays
also check independent Go sample hashes and exact summaries. Sixteen Rust
tests cover CRC/address swaps, extent bounds, immutable publication and
snapshot/owned-buffer lifetime. Final sealed-query comparisons retain720
timings in120 six-pass cells with identical per-case counts and digests.

TSBS compact-count8 is 4,476,928 versus4,501,504 fresh bytes (0.55% smaller).
Alibaba rowid-compact-count32 is5,419,008 bytes, larger than its simpler
rowid-unpacked5,320,704-byte control; its saving versus WITHOUT ROWID is not
a packing win. Nonsparse rowid-compact-count8 reaches3,559,424 versus4,571,136
fresh bytes, but this is a specific fixture/row-occupancy result. Incremental
BLOB copies are separate from SQLite cache misses and physical I/O claims.
At50% sealed-prefix expiry, TSBS compact-count8 retains1,294,988 dead bytes
beside1,299,371 live; Alibaba rowid-compact-count32 retains1,303,151 beside
1,289,142. No unmeasured repacking saving or universal pack policy is credited.

Both experiments remain exploratory uncommitted collection under the user's
explicit waiver, with source/binary/lockfile/corpus hashes and raw output.
Production schema/code and the previous round's measured files are unchanged.

## Records of the Rust port, 11 October 2026

The [records port round](reports/records-port-2026-10-11.md) measures the Rust
engine of TinyStore's `rust` branch beside the Go engine at `e81a050` on the
same production records, cut into the same segments: a block and its
segment's row take 17.500 B a record against 17.639 on 1,713,543 records,
178,796 of them JSON and logfmt lines with fields, and 17.297 against 17.506
on their 1,534,747 lines of text, the port without FSE. Turned off one at a
time on the records, the Go engine's codings are worth: FSE 0.154 B a record,
quotes taken off with every quoted type 0.264 (uuids 0.163), integers that
count time 0.101, dictionaries of integers 0.021, radix words 0.001, hex 0.001.
The port's own dictionaries of integers are worth it 0.202, where the Go
engine's FSE takes the same. On the same 1,535 blobs of lines, libzstd 1.5.7
at level 7 makes 10.44 B a line and klauspost/compress's
`SpeedBetterCompression` 13.06. These are payload bytes; the file was not
divided.

On 65,536 generated requests packed, medians of fifteen runs of ten on Windows,
the Go engine first and the port after: an exact filter 18.535 against 14.106
ms, a single trace 0.450 against 0.171, an absent context value 2.999 against
1.942. Not yet run in the Linux container.

## WAL capture and cascading propagation, 15 October 2026

The [WAL round](reports/scaling-wal-2026-10-15.md), Linux EPYC container with
2 CPU quota / 8 GiB, SQLite 3.53.2 FULL, three same-session rotated passes,
compares the frozen snapshot pipeline with native WAL capture. On the
1,130,496-byte file, guarded write+capture p50 is 0.250–0.329 ms against
3.170–3.904 ms for snapshot capture; on 8,978,432 bytes it is 0.281–0.296 ms
against 24.373–25.846 ms. Uncaptured p50 is 0.221–0.273 ms; capture is not free.
4096 updates / 64 callers retain 54.6–77.1% of same-pass uncaptured throughput.

Through three real loopback TCP connections, early forwarding with separate
apply gives durable receipt p50 0.764–0.974 ms, versus 2.212–2.956 ms serially.
With an injected 5 ms in each direction per hop, it is 31.478–31.735 ms versus
30.853–30.989 ms echo (2.0–2.5% excess). This is a delay-injected local model,
not a geographical WAN measurement; source write/capture adds more latency.
128 updates use about 308 KB per edge at batch=1 and 50.9 KB at batch=32,
excluding initial snapshot, ACKs and TCP overhead. Every final image is
verified. Thirty-three abrupt-worker scenarios pass; real power loss and
production memory/retention/fencing remain unverified. See raw output, commits
and reproduction commands in the round before quoting these numbers.

A threshold-only follow-up retains 64.1–85.0% of its own uncaptured grouped
controls at 4 MiB rather than 256 KiB: p50/p95 improve in all six paired cases,
throughput in five, with one 4.9% regression. It changes retention/checkpoint
frequency, not durability; it is a candidate policy rather than a release default.

## Sustained mixed-load WAL capture, 15 October 2026

The [sustained follow-up](reports/scaling-wal-load-2026-10-15.md) compares
committed `31b10e4` product seams and `b09de68`/`3654372` research harnesses in
one Linux 2-CPU-quota / 8-GiB container, SQLite 3.53.2 FULL. Three rotated
60-second cases per mode use a 8,978,432-byte synthetic database, 64 writers,
eight readers and periodic 100-ms pinned snapshots. Candidate writes/s are
12,823; 12,854; 12,873 versus legacy 10,750; 10,572; 10,790 and uncaptured
14,225; 14,008; 14,389. This retains 89.5–91.8% of same-pass uncaptured write
throughput, a 19.3–21.6% increase over the instrumented legacy control. Read
rates are reported separately because this is a client-concurrency workload,
not a fixed read/write request ratio.

Sampled RSS falls from 373–384 MiB to 52–54 MiB; a separate 180-second soak
completes 2,358,498 ACKed writes at 13,102/s, with RSS maximum 56.68 MiB,
native WAL peak 7,350,112 bytes and cache reservation below 8 MiB. RSS still
drifts upward slowly; this proves neither a whole-process native memory cap
nor hour-scale stability. The feed reaches 618,542,270 bytes; retention remains
unbuilt and a 2-GiB disk guard eventually backpressures writers.

Component controls show 4.2–5.7x lower encode wall time per group, three-to-one
explicit payload copies and fewer branch hashes, but individual throughput
gains change sign. Additional feed sync every group reduces same-pass write
rate by 16.8–26.7%; native FULL is preserved. A strict arbitrary-SQL WAL/disk
cap remains open: pre-BEGIN admission assumes a declared transaction reserve,
and over-reserve native commits return OutcomeUnknown and require recovery.
Eight parent tests and 16 abrupt workers pass; every measured case verifies
ACK counts, source/feed roots and SQLite integrity. Product CI still has an
unresolved Linux SDK events teardown timeout. Raw data and precise reliability
limits accompany the report.

## Channels, local leases and index costs, 15 October 2026

The [phase-5 handoff](reports/channels-locks-handoff-2026-10-15.md) reviews
TinyStore rust `76b844c` with standalone Rust prototypes at research `65dfba8`.
Linux 6.18.44, Xeon Platinum 8573C, three visible CPUs/two-CPU quota, 8 GiB
outer/6 GiB container memory, Rust 1.99.0, Tokio 1.53.2, SQLite 3.53.2,
release, FULL WAL on a disk-backed overlayfs volume. These are not product or
SDK rates. Main comparisons rotate three passes; controls alternate twice.

[Channels](reports/channels-2026-10-15.md): at 1000 publications/s and 1000
subscribers all three algorithms deliver without loss in the short paced
cases. Burst shared-log publication can exceed a million/s while losing
about 95% of logical deliveries; do not quote it as delivery capacity. With
1000 consumers parked, 1024 slots and 64-byte shared payloads, backlog RSS is
4.37; 4.68 MiB for broadcast, 4.63; 4.63 for the mutex ring and 14.36; 14.28
for separate bounded queues. At 100100 selector registrations, the prebuilt
exact-plus-prefix lookup fixture gives 10,343; 10,807 list scans/s versus
6,490,079; 6,664,617 segment-trie lookups/s. Churn and broad fan-out are not
measured by that routing comparison.

[Locks](reports/locks-2026-10-15.md): with 1000 clients on one hot resource,
SQL polling needs 1146.8; 1169.6; 1152.8 acquire attempts/grant, whereas FIFO
admission needs one. Hot hold is a 2 ms timer and TTL 1 s. The memory gate
can cost commit grouping at lower concurrency; spread rates are too variable
to rank direct SQL against the serialized-KV baseline. Three uncommitted and
three committed SIGKILL owners recover correctly under injected time. This
is not power-loss, wall-clock or distributed fencing evidence.

[Indexes](reports/indexes-2026-10-15.md): for the same 100k deterministic
synthetic documents and coordinates, in batches of 1000, native insert WAL
is 12.35 MiB plain, 34.93 MiB FTS5, 209.67 MiB R*Tree in each pass. B-tree
bytes are assigned with dbstat in the report, not inferred from WAL. A second
index build preserves an old reader but holds the sole writer for its full
transaction and prevents checkpoint progress past the held snapshot. The
proposed chunked frontier build and protocol/SDK throughput remain unmeasured
in that earlier round; the follow-up below supersedes that evidence boundary.

## Real recipients and grouped lease admission, 16 October 2026

The [follow-up handoff](reports/followup-handoff-2026-10-15.md) retains the same
Core revision `76b844c`, Linux two-CPU quota/six-GiB lab and separate paired
passes. [Channels](reports/channels-wire-followup-2026-10-15.md) completes
108 fresh Bun processes through embedded, Unix and TCP. It uses a private
research route around Core with unchanged SDK internals, not a public Channels
module. No stable shared-log advantage over standard broadcast is established.
At 1000 connections, paced fast cases deliver all one million logical events
in both passes; multiplexed and burst cases can lag or lose data. See the
transport-specific delivered counts, gaps and memory budgets before quoting rates.

[Locks](reports/core-locks-followup-2026-10-15.md) completes 24 processes against
the real Core grouped writer. On one resource with 1000 synchronous callers,
polling needs 592.09/599.60 attempts per grant; notify-all FIFO needs one but
takes 6.414/6.382 seconds including cancellation drain, versus 3.133/3.098 for
polling. Targeted admission is a design candidate, not a measured faster queue.
A delayed-writer correctness probe returns an already-expired ten-millisecond
lease after roughly 100 ms, proving that execution-time clock/predicate logic
is needed inside the writer. Persistent fences and unknown-outcome handling
remain product requirements.

[Indexes from first principles](reports/index-foundations-2026-10-15.md) has
96 completed static cases and concurrent rebuild evidence at 100k/1m. Its
publication remains incremental; the report identifies outstanding cohorts.
It does not justify a universal Index Engine. Ordinary SQL B-tree covers the
measured secondary lookup, while online rebuild exchanges writer occupancy
for additional WAL and needs workload-specific budgets.

## Multilingual Search, 16 October 2026

The [Search round](reports/search-2026-10-16.md) addresses a separate product
requirement from universal secondary indexing. Both actual FTS5 callbacks and
Tantivy use the same ICU4X/normalized surface/RU-EN stem analyzer. Whole stripped
Linux research executables are 2.458 MiB for SQLite alone, 4.963 with ICU/stems
and 8.486 with Tantivy and that analyzer. These are not product binary deltas.

On the pinned NoMIRACL judged passage pool, mixed 88,175 documents / 600 natural
RU/EN/ZH questions, pass 1; pass 2: `auto` FTS5 ranked top-10 ID p99 is
225.780; 168.015 ms versus Tantivy 6.453; 4.009 ms. FTS5 nDCG@10/Recall@10 is
0.5109/0.6969 versus 0.5040/0.6844. Same-term membership controls are separate
from ranking. These are literal OR queries with common terms, not every search
workload or a proof FTS5 cannot be improved. Unjudged results are not confirmed
false positives. Native Unicode61's Chinese Recall@10 is 0.005 versus ICU's
0.597; Russian does not show the same blanket ICU advantage.

The separate authoritative-store experiment charges both candidates for raw
documents and field hydration. At 100k, FTS5 stores 193.4 MiB and Tantivy
116.1 MiB; hydrated p99 is 135.066; 118.623 versus 4.257; 5.758 ms. Complete
individual synchronous SET p99 is 22.145; 23.769 versus 246.224; 52.784 ms,
100 samples/pass. Query samples here are 60 RU questions over a mixed corpus;
large-scale rows repeat the source pool. Consult the report for 1m measurements,
memory including retained input, WAL and the distinct one-batch diagnostics.

At 1m, hydrated query p99 is FTS5 1474.205; 1144.953 ms versus Tantivy
67.579; 47.364 ms. Stores are 1777.75 versus about 1014.10 MiB; process HWM
is about 1032 versus 2470 MiB, including the retained input. FTS5 bulk WAL
file length reaches 1788.19 MiB. These 60-query samples have p99 equal to
their maximum under the recorded estimator. A paired 600-query mixed-pool
bootstrap puts the nDCG difference's 95% interval across zero; the small
observed difference does not establish a relevance winner.

The evidence supports separate SQL-projection and standalone-store contracts,
not an automatic winner on every cost. Standard stemming misses suppletion and
some derivations and creates known collisions. An original diagnostic fixture
also reproduces raw/stem token namespace collisions in both adapters: term
encoding needs correction and remeasurement before product use. Actual Core admission, format
recovery, backup, bounded memory and Wire/SDK search remain implementation gates.

## A day of metrics by the hour, 24 November 2026

The [round](reports/metrics-day-2026-11-24.md) reads a day of 600 series of a
sample a minute, TinyStore `9d6eb149` against `8cca207e`, the least of 31
runs in each of two passes, on a Ryzen 7 7700 under Windows 11 and in the
`rust:1.99` container on the same machine.

| Read, noisy counters | Windows, before | Windows, now | Container, before | Container, now |
|---|---|---|---|---|
| increase by the hour | 33.04; 34.76 ms | 20.97; 20.22 ms | 28.96; 29.12 ms | 16.59; 17.17 ms |
| increase, one number | 14.37; 14.76 ms | 11.13; 10.97 ms | 10.53; 11.05 ms | 7.74; 8.40 ms |
| increase by a calendar's day | 21.97; 21.57 ms | 12.16; 11.43 ms | 17.91; 17.65 ms | 8.38; 8.88 ms |
| increase by 5 minutes | 50.06; 49.19 ms | 40.55; 38.96 ms | 44.13; 44.35 ms | 38.85; 41.10 ms |

Decoding and counting a sample more costs 13 ns on Windows, from 27; taking a
series from the file about 13 µs; a bucket of a series about 100 ns. Blocks
of an hour for a minute's series, tried and not built, took the file from
0.60 to 1.42 B a sample on ramps and from 2.86 to 3.23 on noisy counters.

The [next round](reports/metrics-day-reads-2026-11-24.md), `731d8298` against
`9d6eb149`, batched a snapshot's block bodies and checked a directory's sums
without building them: a day by the hour on noisy counters 16.88; 16.87 →
15.58; 15.81 ms in the container. A metrics reader's page cache of 1 MiB is
what most of taking a series from the file is left waiting on; 8 MiB or a map
of the file gave about 7 % in the container and was not built.

[The walk](reports/walk-2026-12-06.md), `d7cd9151` against the release
0.13.1 on a store the bench writes, in the container, `first pass; second
pass`: a count of 438,000 lines 412.85; 405.46 → 0.13; 0.14 ms, their
aggregate by the hour 474.66; 453.16 → 8.61; 8.78, by path 552.76; 556.63 →
216.84; 209.78. One group of 1,424 counters over 17 days by the hour, in
pages of 1000 buckets, 10,148.81; 10,114.98 ms in 343 pages → 174.05; 178.75
in one. A day of 576 series by the hour, one call on both, 8.1 → 8.6 ms, and
10.1 → 11.6 on Windows: slower, and where is not found.

[The round after it](reports/walk-2026-12-07.md), `f02d20cc`, found where:
the rows of the series read in the order of the groups, a seek each, and the
payloads copied 64 KiB a statement. With the rows read ahead in the order of
their ids and the payloads a mebibyte a statement, the day's chart is 8.47
ms on both builds in the container and 10.22 → 10.73 on Windows. A `read`,
a `latest` and a comparison walk too: the 2,820,096 samples of 576 series
over 17 days, which 0.13.1 refused, are read in 61.10; 65.59 ms in the
container, and the newest sample of 1,424 series in 7.33; 7.13.
