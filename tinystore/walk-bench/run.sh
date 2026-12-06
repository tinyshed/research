#!/bin/sh
# Writes the store with the base build, gives each build a copy of it, and
# runs their reads and ingests in turn, twice: `sh run.sh <dir> [passes]`.
# Then the reads of one node alone, which 0.13 answered in one call, with the
# build before the walk copied payloads together between them, three times.
# WALK_TARGET names where the builds are when not beside their manifests.
set -eu
dir=${1:?a directory for the stores}
passes=${2:-15}
ext=""
[ -f base/target/release/walk-bench-base.exe ] && ext=".exe"
built() {
  if [ -n "${WALK_TARGET:-}" ]; then echo "$WALK_TARGET/$1/release/walk-bench-$1"
  else echo "$1/target/release/walk-bench-$1$ext"; fi
}
mkdir -p "$dir"
[ -f "$dir/written/end" ] || "$(built base)" write "$dir/written"
for side in base before candidate; do
  [ -d "$dir/$side" ] || cp -r "$dir/written" "$dir/$side"
done
for pass in 1 2; do
  for side in base candidate; do
    echo "== $side, pass $pass, $(date -u +%H:%M:%S) UTC"
    "$(built $side)" read "$dir/$side" "$passes"
    "$(built $side)" ingest "$dir/$side" "$passes"
  done
done
for pass in 1 2 3; do
  for side in base before candidate; do
    echo "== $side, one node, pass $pass, $(date -u +%H:%M:%S) UTC"
    "$(built $side)" read "$dir/$side" 31 "of one node, by"
  done
done
