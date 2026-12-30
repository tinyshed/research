"""Round 2a: the pairs a person will read, drawn from round 1v's packs for the clean sets.

    python -I prepare.py

Reads corpus/round-1v/judge-plain-a and judge-style3 (key.json and the packets as the
judge saw them) and writes corpus/round-2a/items.json: 220 pairs, shuffled, each with its
two tables as the packet printed them. The kind of a pair and the judge's answer stay in
corpus/round-2a/hidden.json, which the page never loads.
"""

import json
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "corpus"
OUT = ROOT / "round-2a"
SEED = 20261127
TAKE = {("judge-plain-a", "undeclared, drawn"): 120, ("judge-style3", "undeclared, drawn"): 60,
        ("judge-plain-a", "control: declared"): 20, ("judge-plain-a", "control: not a key"): 20}
MODEL = "eleven--wide"

TABLE = re.compile(r"- table `([^`]+)` \(primary key: ([^)]*)\): (.*)")
PAIR = re.compile(r"(\d\d-\d\d\d)\. database (\d\d-\d+): does `([^`]+)` hold references to the rows of `([^`]+)`\?")


def columns(text: str) -> list:
    """Split 'a int, b decimal(10, 2), c enum ('x', 'y')' at the commas outside brackets."""
    out, depth, cur = [], 0, ""
    for ch in text:
        depth += ch == "("
        depth -= ch == ")"
        if ch == "," and depth == 0:
            out.append(cur.strip())
            cur = ""
        else:
            cur += ch
    if cur.strip():
        out.append(cur.strip())
    cols = []
    for c in out:
        name, _, kind = c.partition(" ")
        cols.append([name, kind])
    return cols


def read_pack(folder: Path) -> dict:
    """pair number -> its two tables and its question, from the packets."""
    pairs = {}
    for f in sorted((folder / "packets").glob("packet-*.md")):
        db, tables = None, {}
        for line in f.read_text(encoding="utf-8").splitlines():
            if line.startswith("## Database "):
                db = line.split()[-1]
                tables[db] = {}
            m = TABLE.match(line)
            if m and db:
                name, pk, cols = m.groups()
                tables[db][name] = {"name": name, "key": [k.strip() for k in pk.split(",") if k.strip() and k.strip() != "none"],
                                    "columns": columns(cols)}
            m = PAIR.match(line)
            if m:
                number, d, source, target = m.groups()
                table, _, column = source.rpartition(".")
                pairs[number] = {"table": tables[d].get(table), "column": column, "target": tables[d].get(target),
                                 "target name": target, "table name": table}
    return pairs


def main() -> None:
    rng = random.Random(SEED)
    items, hidden = [], {}
    for (folder, kind), take in TAKE.items():
        d = ROOT / "round-1v" / folder
        key = json.loads((d / "key.json").read_text(encoding="utf-8"))
        answers = {}
        for f in sorted((d / "answers").glob("packet-*.json")):
            answers.update(json.loads(f.read_text(encoding="utf-8")))
        pack = read_pack(d)
        pool = sorted(n for n, v in key.items() if v["kind"] == kind and (kind != "undeclared, drawn" or MODEL in v["models"]))
        chosen = rng.sample(pool, take)
        for n in chosen:
            p = pack[n]
            if not p["table"] or not p["target"]:
                sys.exit(f"{folder} {n}: a table of the pair is not in its packet")
            ident = f"{folder}/{n}"
            items.append({"id": ident, "table": p["table"], "column": p["column"], "target": p["target"]})
            hidden[ident] = {"kind": kind, "set": folder, "judge": answers.get(n), "pair": key[n]["pair"]}
        print(f"{folder:16s} {kind:20s} {take} of {len(pool)}")
    rng.shuffle(items)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "items.json").write_text(json.dumps(items, ensure_ascii=False), encoding="utf-8")
    (OUT / "hidden.json").write_text(json.dumps(hidden, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(items)} pairs in {OUT / 'items.json'}; seed {SEED}")


if __name__ == "__main__":
    main()
