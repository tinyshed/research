# People read what the judge read, 28 November 2026

Round 2a, as [its specification](../round-2a/README.md) set it on
27 November before any pair was shown, with its two dated changes: Russian
glosses for names that are not English, and more than one reader. The key
model's precision "with the judge" rests on one language model, Claude
Sonnet 5.5, which is also a baseline
([keys-size-2026-11-10.md](keys-size-2026-11-10.md) §6). This round has
three people answer the judge's question on the judge's pairs, blind. Raw
output in [data/keys-people-2026-11-28/](data/keys-people-2026-11-28/).

**Added on 29 November:** a fourth reader, outside the work, read all 220
pairs. §7 has that reading; the sections before it stand as they were
written from three readers, and §5's "one person read every pair, and that
person is an author" is no longer true. **Added on 30 November:** a fifth
reading was left out as not a person's, §8.

**Every figure here is a development reading**, on plain A and style 3,
which have been development data since 10 November. Nothing here was fitted
and no model was run: the round only reads answers.

| Question | Answer | What follows |
|---|---|---|
| **Do people read the question as the judge did?** | Yes. Of the declared controls the three readers called 25 real, 1 unsure and none not real; of the random controls 32 not real, 2 unsure and none real | the answers below are answers to the judge's question |
| **Does precision hold with a person in the judge's place?** | Yes. `eleven--wide` on plain A, counted as round 1v counted it: **0.968 [0.953, 0.981]** with the first author's answers, 0.927 and 0.920 with the other two, against the judge's 0.966 and 0.960 on the same pairs. Style 3: 0.934 [0.908, 0.956], 0.922 and 0.926, against 0.927, 0.922 and 0.926 | the judged precision is not one model's opinion; the lowest reader takes four points off it on plain A and none on style 3, and precision over declarations is 0.774 and 0.810 |
| **How often do a person and the judge agree?** | Where both gave yes or no: the first author 142 of 150 (95 %), the second author 40 of 42 (95 %), the third reader 33 of 40 (83 %). Cohen's kappa by set: 0.59 and 0.82, 0.63 and 1.00, 0.44 and 0.26 | two readers of three stand with the judge; the third is stricter |
| **Which way do they differ?** | The first author: 6 pairs real where the judge said not, 2 the other way. The other two: 1 and 8 | the judge is not more lenient than the author who chose the model, and it is more lenient than the two who did not |
| **Do people agree with each other?** | The two authors on 38 of 41 pairs (93 %, kappa 0.76). The third reader with each of them on 34 of 41 and 29 of 37 (83 % and 78 %, kappa 0.29 and 0.30) | people differ from each other more than two of them differ from the judge |
| **Is the question hard for a person?** | Yes. The first author answered unsure on 22 of 180 undeclared keys (12 %), the judge on 10 of the same (6 %); on style 3, 11 of 60 against 2. Of the 11 the author left unsure on style 3 the judge called 9 not real | the judge commits where a person does not; its "not real" on style 3 is firmer than a person's |
| **Does it hold when a person outside the work reads every pair?** (29 November, §7) | Yes. The fourth reader's answers give **0.964 [0.947, 0.977]** on plain A and **0.921 [0.896, 0.943]** on style 3, against the judge's 0.966 and 0.927 on the same pairs. Agreement where both gave yes or no: 127 of 145 (88 %) | the whole sample has now been read by an author and by a person who is not one, and both land within a point of the judge |
| **Did the glosses move the answers?** | Not visibly. The first author and the judge agree on 7 of 7 and 30 of 32 pairs shown with a gloss, plain A and style 3, and on 91 of 96 and 14 of 15 shown without | a model's translation beside the pair did not pull the reader toward or away from the judge |

## 1. What was shown

220 pairs drawn with seed 20261127 from round 1v's two packs for the clean
sets, before anyone answered: 120 of the 207 undeclared keys `eleven--wide`
drew in plain A's pack, 60 of the 162 in style 3's, and 20 declared and 20
random controls from plain A, shuffled. Each pair came with its two tables
exactly as the judge's packet printed them and the judge's question: does
this column hold references to the rows of that table, yes, no or unsure.
The page showed nothing else: not the kind of a pair, not the judge's
answer, not the repository. For 52 pairs whose names are not English, 49 of
them undeclared keys, it showed a Russian gloss of each name, written by
Claude Haiku 5.5 from the pairs alone (19 Portuguese, 17 Spanish, 8
Vietnamese, 4 German, 2 Polish, 2 Indonesian).

## 2. Who answered

| Reader | Pairs | When, UTC | Median time a pair |
|---|---|---|---|
| first author | 220 of 220 | 27 November, 13:11 to 13:59 | 4.8 s |
| third reader | the first 62 | 27 November, 14:17 to 14:36 | 6.1 s |
| second author | 61 of the first 62 | 28 November, 10:46 to 10:57 | 7.9 s |

The first author chose the model and knows which answer the paper would
like. The second author had not seen the pairs or the judge's answers. The
third reader is a person outside the work. The order is shuffled and the same for
everyone, so the first 62 pairs are a fair sample of the 220, and the two
shorter readings are of the same pairs: 34 undeclared keys of plain A, 18 of
style 3 and 10 controls. Both stopped by their own choice, and the third
reader said the pairs were hard to follow. Nobody saw another's answers or
any count before finishing.

## 3. Precision with a person's answers

Round 1v counts precision with the judge as the declared keys found plus the
judged share of the keys no declaration names, over all keys drawn, and
counts an "unsure" as not a key. The same counting, with each reader's share
of "yes" among the pairs they answered, and the judge's share on those same
pairs:

| | Pairs | Person | Judge, same pairs | Declarations |
|---|---|---|---|---|
| plain A, first author | 120 | 0.968 [0.953, 0.981] | 0.966 | 0.774 |
| plain A, second author | 34 | 0.927 [0.893, 0.960] | 0.960 | 0.774 |
| plain A, third reader | 34 | 0.920 [0.880, 0.953] | 0.960 | 0.774 |
| style 3, first author | 60 | 0.934 [0.908, 0.956] | 0.927 | 0.810 |
| style 3, second author | 17 | 0.922 [0.877, 0.967] | 0.922 | 0.810 |
| style 3, third reader | 18 | 0.926 [0.884, 0.968] | 0.926 | 0.810 |

Each interval is a 95 % percentile interval of 2 000 resamples of the
reader's pairs (seed 20261127) and holds the databases fixed. Round 1v's own
figures, the judge on its whole samples of 207 and 162 pairs, are 0.958 and
0.943; the judge on this round's 120 and 60 gives 0.966 and 0.927, so the
sample of pairs moves the figure by about as much as the reader does.

With "unsure" left out of the share, as the specification first said, the
figures are higher for everyone and tell the same story: 0.988, 0.959 and
0.940 on plain A, 0.961, 0.929 and 0.959 on style 3. `count.json` has both.

## 4. Agreement

| | Both said yes or no | Agree | Kappa | Person yes, judge no | Person no, judge yes |
|---|---|---|---|---|---|
| plain A, first author | 103 | 98 | 0.59 | 3 | 2 |
| plain A, second author | 27 | 25 | 0.63 | 0 | 2 |
| plain A, third reader | 27 | 23 | 0.44 | 0 | 4 |
| style 3, first author | 47 | 44 | 0.82 | 3 | 0 |
| style 3, second author | 15 | 15 | 1.00 | 0 | 0 |
| style 3, third reader | 13 | 10 | 0.26 | 1 | 2 |

Kappa is low on plain A beside a raw agreement of 95 %, because nearly every
answer there is "yes" and agreement by chance is high already; five
disagreements in 103 pairs bring it to 0.59. Between people, over the
undeclared keys both answered yes or no: the two authors 38 of 41, kappa
0.76; the first author and the third reader 34 of 41, kappa 0.29; the second
author and the third reader 29 of 37, kappa 0.30.

## 5. What this does not show

One person read every pair, and that person is an author. The other two read
about fifty undeclared keys each, so their intervals are wide and their
kappas rest on a handful of disagreements. The readers are students of
computing, not owners of these databases; nobody here knows what a column
was meant to hold. The pairs are `eleven--wide`'s only: the round says
nothing of the judge on the language models' keys, where it judges its own
family. And a gloss is a model's words beside the pair, though the table
above found no trace of it.

## 6. Reproduction

```sh
cd <repo>/lemmesee
python -I round-2a/prepare.py      # corpus/round-2a/items.json and hidden.json, from round 1v's packs
python -I round-2a/serve.py        # the page, http://127.0.0.1:8765
python -I round-2a/count.py --answers reports/data/keys-people-2026-11-28/answers \
    --out reports/data/keys-people-2026-11-28/count.json
python -I round-2a/count.py --answers reports/data/keys-people-2026-11-28/answers --first 62 \
    --out reports/data/keys-people-2026-11-28/count-first-62.json
```

| | |
|---|---|
| model | `eleven--wide` as round 1v froze it; its keys and the judge's answers from `corpus/round-1v/judge-plain-a` and `judge-style3` |
| judge | Claude Sonnet 5.5, answers of round 1v |
| glosses | Claude Haiku 5.5, 27 November |
| sample | `corpus/round-2a/items.json`, SHA-256 `d1f8fc12379b1d8f683b6e1c49637543d6d7b64dddd64c2372f3abf1dd72d9e2`; `hidden.json` `9e9420f608f2cf04efc1a2fec67cd8e3be4c41d6863a5250767c7b0e888ec027`; `glosses.json` `ac3793308623cb30f096b7e3e4701ed938344c10ffd8c93918a4d714425b999a` |
| software | Python 3.13.15, standard library only; the page ran in the readers' own browsers |
| repository | this one at `db6160d` plus this round |

`data/keys-people-2026-11-28/answers/` holds each reader's answers with the
seconds each took and the time it was given; `pairs.json` the kind of each
pair, its set and the judge's answer. The tables and the glosses are schemas
of repositories without a licence and stay in the corpus, named here by
their hashes.

## 7. A fourth reader, 29 November

After this report was written the page was opened again, so that a person
who is not an author could read the whole sample
([the round's specification](../round-2a/README.md), "An instruction, and a
second whole reading"). One did: all 220 pairs on 29 November, 08:00 to
08:34 UTC, at a median of 6.0 s a pair. This reader is outside the work, had
seen neither the model nor the judge's answers, and knew only that the
answers were for a paper. Unlike the first three, this reader first saw the page's
instruction: what a reference between tables is, and four made-up examples
of the three answers.

| | Pairs | Person | Judge, same pairs | Declarations |
|---|---|---|---|---|
| plain A, fourth reader | 120 | 0.964 [0.947, 0.977] | 0.966 | 0.774 |
| style 3, fourth reader | 60 | 0.921 [0.896, 0.943] | 0.927 | 0.810 |

Counted as §3 counts, with "unsure" as not a key. With "unsure" left out of
the share the figures are 0.980 and 0.965.

| | Both said yes or no | Agree | Kappa | Person yes, judge no | Person no, judge yes |
|---|---|---|---|---|---|
| plain A, fourth reader | 103 | 92 | 0.30 | 5 | 6 |
| style 3, fourth reader | 42 | 35 | 0.53 | 5 | 2 |

So the fourth reader agrees with the judge on 127 of 145 pairs (88 %),
between the two authors' 95 % and the third reader's 83 %, and differs from
it in both directions about equally: 10 pairs real where the judge said not,
8 the other way. With the first author, over the pairs both answered yes or
no, the fourth reader agrees on 125 of 135 (93 %, kappa 0.41); with the
second author on 32 of 37 (kappa 0.37) and with the third reader on 33 of 41
(kappa 0.25).

Two things set this reader apart. Of the 20 declared controls the fourth
reader called 16 real, 1 unsure and **3 not real**, where the first three
readers called none not real; of the 20 random controls, 18 not real, 2
unsure and none real. So this reader is stricter than the declarations
themselves, and still gives the model's undeclared keys the judge's
precision. And the reader answered unsure on 26 of the 180 undeclared keys,
9 on plain A and 17 of 60 on style 3, against the judge's 8 and 2: the
question on style 3 is hard for every person who read it.

With a gloss the reader and the judge agree on 6 of 7 and 22 of 27 pairs,
plain A and style 3, and without one on 86 of 96 and 13 of 15.

What §5 says of the readers now reads: two people read every pair, an
author and a person outside the work, and two more read about fifty
undeclared keys each. The rest of §5 stands.

`data/keys-people-2026-11-28/answers/fourth-reader.json` holds the answers
and `count-2026-11-29.json` the count of all four readers; its figures for
the first three are those of `count.json`. The first command of section 6, run now, counts four
readers; `count.json` was written when the folder held three.

```sh
python -I round-2a/count.py --answers reports/data/keys-people-2026-11-28/answers \
    --out reports/data/keys-people-2026-11-28/count-2026-11-29.json
```

## 8. A fifth reading, left out, 30 November

A fifth name answered all 220 pairs on 30 November, 09:32 to 09:48 UTC. We
do not count it, and no figure above includes it. The page records the
seconds between showing a pair and its answer, and 119 of these 220 answers
came in 0.1 to 0.8 s, too fast to read two tables; the other four readers
gave 2 such answers in 563. The fast answers arrived in runs between pauses,
and every one that can be checked agrees with the judge or with the control:
117 of 117, against 78 of 84 for the 101 answers that took a second or more.
All 40 controls were answered right, and "unsure" was given on 13 of the 180
undeclared keys, 1 of 60 on style 3, where the two whole human readings gave
11 and 17. Asked how the reading was done, the reader did not confirm
answering each pair in person. The likeliest account is a program or a
language model answering through the page, which is not what this round
measures, and a model's agreement with the judge would say nothing of
people.

For the record, counted as section 3 counts, these answers would give 0.953
on plain A and 0.934 on style 3 against the judge's 0.966 and 0.927. The
answers are in `data/keys-people-2026-11-28/excluded/fifth-reading.json`,
outside the folder `count.py` reads.
