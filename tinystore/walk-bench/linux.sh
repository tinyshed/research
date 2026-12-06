#!/bin/sh
# In a Linux container, from this folder: builds the three and runs run.sh,
# the builds and the stores on the volume at /perf, never on the bind mount.
#   docker run --rm -v <research>:/src -v tinystore-perf:/perf \
#     -w /src/tinystore/walk-bench rust:1.99 sh linux.sh
set -eu
export WALK_TARGET=/perf/walk-bench/target
for side in base before candidate; do
  (cd $side && CARGO_TARGET_DIR=$WALK_TARGET/$side cargo build --release)
done
rm -rf /perf/walk-bench/stores
rustc --version
uname -r
nproc
sh run.sh /perf/walk-bench/stores "${1:-9}"
