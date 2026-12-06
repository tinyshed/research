# walk-bench

What the reads of TinyStore's issues #123 to #126 cost before the walk and
after it, on a store the program writes itself: 438,000 log lines of 30 days
in one stream, their paths 5,896 different ones, and 1,424 counters of a
sample every five minutes for 17 days, 6,971,904 samples. The stores the
issues came from are private; this one has their shape and can be written
again by anyone.

One program, `src/main.rs`, built twice: `base/` against `../walk-base` and
`candidate/` against `../walk-candidate`, two worktrees of the submodule
`../source` at the commits compared. The submodule's own commit is not moved.

```sh
git -C ../source fetch origin
git -C ../source worktree add ../walk-base v0.13.1
git -C ../source worktree add ../walk-candidate <candidate commit>
(cd base && cargo build --release) && (cd candidate && cargo build --release)
sh run.sh <tmp>/walk-bench 15
```

`run.sh` writes the store once with the base build, so that both read what a
release wrote, gives each build a copy of it, and runs `read` and `ingest`
of each build in turn, twice. A line is a read: its least and its median
time over its runs, how many runs, the pages it took and what it answered,
which is how two builds' answers are held together. A read is run 15 times,
or for 40 s and three times at least: a walk of 13 s is not run 15 times.

| Command  | What it does                                                                    |
|----------|---------------------------------------------------------------------------------|
| `write`  | writes the lines and the counters, and packs both                               |
| `read`   | counts and aggregates of the lines; a counter's increase by the hour, in pages  |
| `ingest` | one series' 90,000 samples in a call, and six series' 98,000, a new store a run |

`.cargo/config.toml` carries SQLite's flags, which TinyStore's workspace
sets for itself only.
