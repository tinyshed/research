"""Round 2a: each person's answers beside the judge's.

    python -I count.py [--answers <dir>] [--first N]

Reads corpus/round-2a/hidden.json (the kind of each pair and the judge's answer), each
<answers>/NAME.json the page wrote, and round 1v's count.json of each set, and prints for
every person: the answers on the controls, the rate of "real" on the model's undeclared
keys of each set beside the judge's on the same pairs, the agreement with the judge, raw
and as Cohen's kappa, and the model's precision with the person's rate in place of the
judge's, counted as round 1v counted it. Pairs either side answered "unsure" are counted
apart and left out of the rates. Pairs shown with a Russian gloss are also given apart.
Then the agreement of every two people on the pairs both answered. Writes
corpus/round-2a/count.json.
"""

import argparse
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "corpus"
DATA = ROOT / "round-2a"
MODEL = "eleven--wide"
DRAWN = "undeclared, drawn"
SETS = {"judge-plain-a": "plain A", "judge-style3": "style 3"}
SEED = 20261127
DRAWS = 2000


def kappa(pairs: list) -> float | None:
    """Cohen's kappa of two yes/no answers over the pairs both gave one."""
    n = len(pairs)
    if not n:
        return None
    agree = sum(a == b for a, b in pairs) / n
    pa, pb = sum(a == "yes" for a, _ in pairs) / n, sum(b == "yes" for _, b in pairs) / n
    chance = pa * pb + (1 - pa) * (1 - pb)
    return None if chance == 1 else round((agree - chance) / (1 - chance), 3)


def interval(values: list, rng: random.Random) -> list | None:
    """A 95 % bootstrap interval of the mean of 0/1 values, over pairs."""
    if not values:
        return None
    n = len(values)
    means = sorted(sum(rng.choices(values, k=n)) / n for _ in range(DRAWS))
    return [round(means[int(0.025 * DRAWS)], 3), round(means[int(0.975 * DRAWS) - 1], 3)]


def rates(ids: list, mine: dict, hidden: dict, rng: random.Random) -> dict:
    """The person and the judge on these pairs of undeclared keys."""
    answered = [i for i in ids if i in mine]
    sure = [i for i in answered if mine[i] != "unsure"]
    both = [i for i in sure if hidden[i]["judge"] in ("yes", "no")]
    person = [int(mine[i] == "yes") for i in sure]
    return {"answered": len(answered), "of": len(ids),
            "person": {a: sum(mine[i] == a for i in answered) for a in ("yes", "no", "unsure")},
            "judge on the same": {a: sum(hidden[i]["judge"] == a for i in answered) for a in ("yes", "no", "unsure")},
            "person's rate of real": round(sum(person) / len(person), 3) if person else None,
            "its 95 % interval": interval(person, rng),
            "judge's rate of real on the same": (round(sum(hidden[i]["judge"] == "yes" for i in both) / len(both), 3)
                                                 if both else None),
            "both sure": len(both),
            "agreement": round(sum(mine[i] == hidden[i]["judge"] for i in both) / len(both), 3) if both else None,
            "kappa": kappa([(mine[i], hidden[i]["judge"]) for i in both]),
            "person yes, judge no": sum(mine[i] == "yes" and hidden[i]["judge"] == "no" for i in both),
            "person no, judge yes": sum(mine[i] == "no" and hidden[i]["judge"] == "yes" for i in both)}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--answers", type=Path, default=DATA / "answers")
    ap.add_argument("--out", type=Path, help="where to write the counts; corpus/round-2a/count.json by default")
    ap.add_argument("--first", type=int, help="count only the first N pairs of the shuffled order")
    a = ap.parse_args()
    hidden = json.loads((DATA / "hidden.json").read_text(encoding="utf-8"))
    order = [i["id"] for i in json.loads((DATA / "items.json").read_text(encoding="utf-8"))][:a.first]
    glossed = set(json.loads((DATA / "glosses.json").read_text(encoding="utf-8"))) if (DATA / "glosses.json").exists() else set()
    people = {}
    for f in sorted(a.answers.glob("*.json")):
        got = json.loads(f.read_text(encoding="utf-8"))
        got = got.get("answers", got)  # a file saved from the page's export wraps them
        people[f.stem.removeprefix("answers-")] = {i: v["answer"] for i, v in got.items() if i in set(order)}
    res = {"pairs": len(order), "people": {}, "between people": {}}
    for who, mine in people.items():
        rng = random.Random(SEED)
        out = {"answered": len(mine), "controls": {}, "sets": {}}
        for kind in ("control: declared", "control: not a key"):
            ids = [i for i in order if hidden[i]["kind"] == kind and i in mine]
            out["controls"][kind] = {x: sum(mine[i] == x for i in ids) for x in ("yes", "no", "unsure")}
        for folder, name in SETS.items():
            ids = [i for i in order if hidden[i]["kind"] == DRAWN and hidden[i]["set"] == folder]
            r = rates(ids, mine, hidden, rng)
            r["with a gloss"] = rates([i for i in ids if i in glossed], mine, hidden, rng)
            r["without a gloss"] = rates([i for i in ids if i not in glossed], mine, hidden, rng)
            m = json.loads((ROOT / "round-1v" / folder / "count.json").read_text(encoding="utf-8"))["models"][MODEL]
            if r["person's rate of real"] is not None:
                prec = lambda share: round((m["declared keys found"] + share * m["keys no declaration names"]) / m["drawn"], 3)  # noqa: E731
                r["precision, declarations"] = m["precision, declarations"]
                r["precision, with the judge's share (round 1v, every sampled pair)"] = m["precision, with the judge's share"]
                r["precision, with the person's share"] = prec(r["person's rate of real"])
                # round 1v counted an "unsure" as not a key; the same counting for both, on these pairs
                n = max(r["answered"], 1)
                r["precision, unsure as not a key: person"] = prec(r["person"]["yes"] / n)
                r["precision, unsure as not a key: judge on the same"] = prec(r["judge on the same"]["yes"] / n)
                r["precision, unsure as not a key: person, 95 % interval"] = [
                    prec(x) for x in interval([int(mine[i] == "yes") for i in ids if i in mine], random.Random(SEED))]
                r["that precision's 95 % interval"] = [prec(x) for x in r["its 95 % interval"]]
            out["sets"][name] = r
        res["people"][who] = out
    names = sorted(people)
    for x in range(len(names)):
        for y in range(x + 1, len(names)):
            p, q = people[names[x]], people[names[y]]
            both = [(p[i], q[i]) for i in order if i in p and i in q and hidden[i]["kind"] == DRAWN
                    and "unsure" not in (p[i], q[i])]
            res["between people"][f"{names[x]} and {names[y]}"] = {
                "both sure, undeclared keys": len(both),
                "agreement": round(sum(u == v for u, v in both) / len(both), 3) if both else None, "kappa": kappa(both)}
    (a.out or DATA / "count.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
