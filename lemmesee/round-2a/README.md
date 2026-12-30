# Round 2a: a person reads what the judge read

Written at about 13:00 UTC on 27 November 2026, before any pair was shown
to a person; the sample was drawn at 13:10 UTC.

The paper's precision "with the judge" rests on one language model, Claude
Sonnet 5.5, which is also one of the baselines
([keys-size-2026-11-10.md](../reports/keys-size-2026-11-10.md), §6;
[keys-labels-2026-11-26.md](../reports/keys-labels-2026-11-26.md)). Three
outside readings of the paper named this its weakest support. This round has
a person answer the same question on the same pairs, blind, so that the
judge's answers can be compared with a person's.

## What is shown

The pairs are those of round 1v's two packs for the clean sets,
`corpus/round-1v/judge-plain-a` and `corpus/round-1v/judge-style3`, with the
tables exactly as the judge's packets printed them and the judge's question:
does this column hold references to the rows of that table, yes, no, or
unsure. Nothing else is shown: not the kind of a pair, not the models that
drew it, not the judge's answer, not the repository's name.

`prepare.py` draws the sample with seed 20261127, before anything is
answered:

- 120 of the 207 undeclared keys that `eleven--wide` drew in plain A's pack,
- 60 of the 162 in style 3's pack,
- 20 of plain A's 60 declared controls and 20 of its 60 random controls,

220 pairs in all, shuffled. The controls are there to measure the person:
a person who calls declared keys real and random pairs not real is reading
the question as the judge did.

## What is counted

When the person has answered, `count.py` gives, with the pairs answered
`unsure` by either side reported separately and left out of the rates:

1. the person's rate of "real" on the model's undeclared keys of each set,
   beside the judge's on the same pairs, with a 95 % bootstrap interval over
   pairs;
2. agreement between the person and the judge on those pairs, raw and as
   Cohen's kappa;
3. the precision of `eleven--wide` on each set with the person's rate in
   place of the judge's, computed as round 1v computed the judge's;
4. the person's answers on the controls.

One person answers, the owner, who chose the model and knows what the paper
would like the answer to be; the report says so. The person may stop early:
the order is shuffled, so the first n answers are a fair sample, and the
report gives n.

## A change after the first pairs were shown

At 13:12 UTC on 27 November, after the owner had answered one pair (an
English one, at 13:11) and seen the second, he met a schema in Vietnamese
and could not read it.
The judge reads every language; a person does not. So the page now shows,
for a pair whose names are not English, a short Russian gloss of each table
and column name of its two tables, written by a language model (Claude
Haiku 5.5, an agent that read `items.json` and nothing else, and was told to
translate names and say nothing about keys). `corpus/round-2a/glosses.json`
holds them. The glosses are help in reading, and they are also a model's
words beside the pair: the report gives the person's answers separately for
pairs with a gloss and pairs without, so that their effect can be seen.

## More than one person

At about 13:35 UTC on 27 November, after the owner had answered 74 pairs,
the page was opened to other people: the second author and whoever else
agrees to read. Each gives a name, and the page keeps each person's answers
apart. They see the same 220 pairs in the same order with the same glosses.
`count.py` reports every person separately, and the agreement of every two
people on the pairs both answered. The page was also laid out for a phone at
that time; what it shows did not change.

## An instruction, and a second whole reading

On 28 November, after the report
([keys-people-2026-11-28.md](../reports/keys-people-2026-11-28.md)) was
written from three readers, the page was opened again so that a reader who
is not an author could read all 220 pairs. From 11:41 UTC a new reader
first sees an instruction: what a reference between tables is, and four
made-up examples of the three answers, none of them a pair of the sample.
The three earlier readers answered without it; the first author had the
same explanation in words. The report will say which readers saw it.

## Files

`prepare.py` writes `corpus/round-2a/items.json` and `hidden.json`, the kind
of each pair and the judge's answer, which the page never loads and the
server is never given. `serve.py` serves `page.html` and writes each answer
as it is given to `corpus/round-2a/answers/NAME.json`, so nothing is lost
when the page is closed. On a server it takes a random token that the
address must carry and answers every other path with a plain 404.

    python -I round-2a/prepare.py
    python -I round-2a/serve.py        # then open http://127.0.0.1:8765
    python -I round-2a/serve.py --host 0.0.0.0 --port 80 --token <random> --data <dir> --answers <dir>
    python -I round-2a/count.py        # --answers <dir> for files brought from a server
