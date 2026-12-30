# Reports

lemmesee's dated rounds. A later round supersedes an earlier one by saying
so, never by editing the number it replaces.

- [What has been done before](literature-2026-10-27.md), round 0:
  the preliminary abstract search; its novelty assessment is superseded by the follow-up below.
- [A starting point after the abstract search](research-start-2026-10-27.md),
  round 0 follow-up: Metabase's scored templates, SeeDB's joins, ScaleViz's
  cheap tier, the engine-specific statistics contract and a proposed rules pilot; nothing run.
- [A wider reading](wider-reading-2026-10-27.md), round 0's second follow-up:
  facts and dimensions from a schema since 2002 and Auto-BI, VizDeck's keep and drop, Metabase's classifiers,
  labels matched from names, prediction under a test-time budget, what `pg_stats` hides, SQaLe 2's
  model-written schemas and rows, and 59 kept guessed panels before one-in-twenty can be shown; nothing run.
- [Guessing what a schema did not declare](declarations-2026-10-27.md), round 1b:
  on SchemaPile-Perm with its declarations hidden, boosted trees guess foreign keys at F1 0.65 against the rules' 0.45
  on unseen kinds of schema, and beat them at their own precision; closed lists pass the line on a label too weak to trust.
- [Keys from names, taken further](keys-2026-10-28.md), round 1b's second pass:
  letters, a graph stage and the graphics card take keys to F1 0.774 against the rules' 0.442 on the test, 0.875 on
  hard cases agents wrote; names stop near 0.8, past which the statistics of the data are next.
- [Questions a schema can be asked, ordered by what teachers ask](questions-2026-10-28.md), round 1c:
  the analytical question says 78 to 84 % of what two language-model teachers ask against round 1's 39 to 44 %,
  and a ranker of 56 KB learned from them picks what a teacher asks 1.8 times as often as round 1's rules on 240
  held-out schemas; two blind model judges keep 0.70 and 0.60 of its fives against 0.54 and 0.49.
- [The five learned, and a look at what it would show](look-2026-10-28.md), round 1d:
  penalties learned from the teachers' fives, and an 8.7 KB model of what a judge keeps read from each result; on
  28 databases five judges that taught nothing keep more of its fives than of round 1's, four clear of chance, and
  a teacher at 2.3 cents for 845 panels teaches it nearly as well as Sonnet.
- [The look taught at scale](look-scale-2026-10-28.md), round 1e: the look taught by three cheap judges over 41
  databases, reading more of each result, with the choice tuned on what is kept; on ten databases held out Sonnet
  and Gemini keep 3.4 and 3.3 of its fives against round 1d's 2.5 and 2.4, while on round 1d's 28 it only matches
  round 1d's look.
- [Twice the databases](scale-2026-10-28.md), round 1f: 42 BIRD databases loaded to PostgreSQL, the look taught on 81;
  on twelve held out Sonnet keeps 3.58 of five against round 1e's 3.17 and Gemini 3.83 as before, the learning
  curve is flat past forty databases, and the tuned penalties swing with two databases' labels.
- [What limits the look](limits-2026-10-28.md), round 1g: on 93 databases by family folds, neither capacity,
  objective nor the other candidates' context moves the look; the teachers' own five would keep a panel more, lost
  on what words mean; judged as sets, the gap shrinks to a tenth or two, repeats of one axis are the set's loss,
  and a five using each axis once is the round's best by Gemini, 4.28 of five against round 1's 3.62.
- [A student of names](names-2026-10-28.md), round 1h: a student of titles taught by Jev on 85 098 panels of
  2 886 SchemaPile schemas predicts its teachers at 0.85 within a schema, but alone meets the judges at only
  0.69–0.71, and the look reading it, or a lexicon of values, does no better by them.
- [What the look costs the database](cost-2026-10-28.md), round 1i: reading round 1c's best ten, a large table on a
  sample and half a second a statement keep the five by every judge and cut the database's time over 93 databases
  from 536 s to 16 s; the plan's estimate knows a statement's price, and on 44 million rows a sample must be a number
  of rows, not a share.
- [Meaning and results before the bottleneck](fusion-2026-10-28.md), round 1j: early fusion, residual corrections
  and the frozen title student's internal tree contributions establish no substantial consistent gain on the
  same 93 databases; dense features expose a threshold-packing fault, and a shared contextual encoder is
  specified as a separate next hypothesis.
- [Where the look stops](ceiling-2026-10-29.md), round 1k: the count sees 0.19 of a panel on 50 databases, so the
  43 never judged were judged and it sees 0.12–0.22 on 93; a pairwise count is two to three times less sensitive;
  Luna asked for a chance teaches as Jev does and DeepSeek and GLM can go; GitTables' panels, a name's head word and
  a summed column's spread each move the look by less than a tenth; a person's first click buys +0.17, z 4.0.
- [A weekly screen and its numbers](screen-2026-10-30.md), rounds 1l to 1o: teaching the product's question to the
  look's and the ranker's teachers moves nothing the judges count; on a bench of twelve living databases with planted
  stories a screen of roles shows 16 of 29 over time against round 1c's 10, +6 [+3, +9], and the owner chose it as the
  closest of four; a row of numbers read from the schema gives six of the eight on the owner's own dashboard and 53 %
  of the numbers Haiku wrote for the bench.
- [Keys on the databases others measured theirs on](keys-external-2026-11-01.md), round 1p: on Spider, BIRD and all of
  CTU round 1b's key model draws keys at F1 0.775 against the rules' 0.547; in SchemaPile's pair task it is right
  where its candidates reach and loses where they do not, and a variant widened on validation takes it to 0.913 /
  0.900 / 0.886; a T5 trained on related pairs cannot tell them from unrelated ones; Gemini 3.8 Flash is the ceiling;
  the model is a file of 938 KiB, checked against the libraries.
- [Closing on the language models](keys-closing-2026-11-01.md), round 1q: the threshold is not the gap; fast models
  reach F1 0.84–0.89 over every declared key of 398 databases against the widened model's 0.736, the gap mostly
  recall; a cascade asking Haiku about the model's unsure candidates reaches 0.787, below Haiku given the whole
  schema; the planner's sampled values add little on benchmarks; on the owner's busier database the model's
  undeclared keys are mostly real links, 21 of 36 through an alternate key, its precision 0.92–0.93 counted so; a
  database's own declared half finds its other half, 0.673 to 0.738.
- [Keys into any unique column, and decimal keys](keys-targets-2026-11-01.md), round 1r: a target for every unique
  column and `decimal` as a key kind, chosen on validation; once on test F1 0.736 against `both`'s 0.734 over every
  declared key and 0.911 against 0.906 in the pair task; on CTU's pairs 0.934 against 0.886, past the constrained
  T5; over every declared key of the external databases 0.727 against 0.734, precision lost.
- [The key model on fixed features, one protocol and a held-out set](keys-clean-2026-11-07.md), round 1s: the letter
  trigrams in a fixed order, a defect that moved the external F1 over 0.731–0.737; refitted, the widened model reads 0.731
  over every declared key of 398 databases and 0.736 on SchemaPile's test, the widening's gain off SchemaPile gone; a
  reader in Rust draws exactly the libraries' keys; four language models under one protocol 0.834–0.890; on
  LiveSQLBench, which nothing had read, the frozen model reaches F1 0.185 where the language models reach
  0.896–0.924.
- [The key model in another house style](keys-style-2026-11-08.md), round 1t: training on SchemaPile renamed into
  drawn house styles, cues that need no list of styles, and words split and expanded from lexicons language models
  wrote offline take LiveSQLBench from 0.185 to 0.587 and SchemaPile renamed from 0.515 to 0.794; on 80 GitHub
  schemas created after SchemaPile, read once, the chosen model reaches F1 0.792 against round 1s's 0.744, +0.048
  [+0.014, +0.084]; no threshold reaches 0.80 on CTU or LiveSQLBench, and schemas written or renamed by language
  models teach less than drawn styles. Added the next morning: on 177 more GitHub schemas, read once, +0.011
  [−0.016, +0.042], and over both sets +0.022 [−0.002, +0.047]; the chosen model's second stage had runaway leaves,
  bounded since, and reading a schema's own style takes LiveSQLBench to 0.671 on development data only. Added on
  9 November: on 100 clean GitHub schemas whose keys are not named `table_id`, read once, the paper's model reads
  0.670 against round 1s's 0.700, −0.030 [−0.060, −0.002]; their style is mostly a key word first, not LiveSQLBench's.
- [see's questions through a model's keys](keys-questions-2026-11-09.md), round 1u: with round 1t's frozen key model
  and no declaration, `see` still asks a database's questions that join through declared keys 0.886 / 0.808 / 0.814
  of the time on Spider, BIRD and CTU and 0.398 on LiveSQLBench, against 0.687 / 0.654 / 0.615 / 0.007 with round 1's
  rules; about one in eight of the model's questions goes through a key nobody declared, and the ranker's five keep
  0.72–0.91 of the declared five.
- [The key model mended, and a fresh set in another house style](keys-mended-2026-11-09.md), round 1t continued: a
  blind judge finds seven in ten of the "false" keys on the style set real (precision 0.92–0.95 counted so); the
  collector had hidden `decimal` keys and lost primary keys, and the set read again with both fixed puts the newer
  models level with round 1s's; one fit with every fix, `nine-mended`, made the paper's model before its numbers, reads
  a fresh clean set of 100 schemas once at 0.715 against round 1s's 0.738, −0.023 [−0.062, +0.020], and its macro F1
  0.775 against 0.725, +0.050 [+0.016, +0.092]; its hard negatives cost the keys named after their target.
- [The paper's final key model measured](keys-final-2026-11-09.md), round 1t continued: `nine-mended` over every
  declared key of the 398 external databases 0.755 [0.674, 0.829] (round 1's rules 0.500), 0.079–0.135 below round 1s's
  four language models, the gap recall; on the fresh GitHub set the four read 0.849–0.911 against its 0.715; its
  reader in Rust exact on 3.4 million pairs, 2.7–2.8 ms a database; 1 054 108 bytes with its lexicons, 619 676 with
  gzip; see keeps 0.79–0.87 of a database's joining questions through its keys; the GitHub sets read again with the
  fixed collector put it 0.055 above round 1s's over 452 schemas, but not on the set read once with that collector.
- [The key model against the size of a schema](keys-size-2026-11-10.md), round 1v: `nine-mended`'s F1 falls from 0.876
  in schemas under five tables to 0.601 at 40 to 99 on SchemaPile's own test, and its distance from Gemini 3.8 Flash grows
  from 0.08 to 0.29; a training schema of ten tables or more declares about two thirds of its keys, by round 1's rules and
  by two language models whose added keys a blind judge calls real nine times in ten; a first stage that reads a name
  against the whole schema, read once on 718 plain GitHub schemas, 0.757 against 0.702, +0.055 [+0.038, +0.074], and
  +0.087 in schemas of 40 tables or more; on 100 schemas in another house style, read once, +0.011 [−0.003, +0.025]; the
  teachers' keys taught raise recall and no F1 over declared keys; a seed alone moves a fit by 0.01.
- [The paper's key model measured whole](keys-paper-model-2026-11-14.md), round 1w: `eleven--wide`, the paper's model
  by the owner's choice, over every declared key of the 398 external databases 0.761 [0.671, 0.839] against
  `nine-mended`'s 0.755, +0.006 [−0.007, +0.019]; its reader in Rust exact on 3.4 million pairs, 3.1 ms a database,
  1 054 108 bytes with its lexicons, 1.76 GiB on a schema of 678 tables; seven language models asked again, on plain A,
  clean, five at 0.823–0.860 and GPT-6 Luna at 0.766 against its 0.757, the gap recall; on style 3, clean, 0.760–0.875
  against 0.734.
- [What reading the rows finds on Spider and BIRD](keys-values-2026-11-26.md), round 1x:
  four value-based methods from the papers over exact inclusion; the strongest, HoPF's foreign-key step with the
  keys given, reads 0.779 and 0.689 where the key model, reading no row, reads 0.885 and 0.829, +0.106 [+0.057, +0.160]
  and +0.140 [+0.055, +0.246]; BIRD's rows break 105 of its 601 non-empty declared keys.
- [The key model's labels corrected](keys-labels-2026-11-26.md), round 1y:
  a positive-unlabelled weighting by the label frequency draws 26 % more keys in schemas of 40 tables or more; F1 over
  declared keys does not move, 0.762 against 0.757; with the judge, recall 0.660 to 0.727 and precision 0.956 to 0.928,
  of which a lower threshold gives most; plain B left unread.
- [What stands between a megabyte and a remote language model](keys-small-models-2026-11-26.md), round 1z:
  on 718 clean schemas the key model at 0.757 is above a character network of 2.4 MB (0.595) and a fine-tuned encoder
  of 190 MB (0.727), above three local language models of 1.9 to 6.6 GB (0.061 to 0.658) and level with Gemma 4 12B at
  8.0 GB (0.751, +0.006 [−0.021, +0.036]); read with a target's column forgiven, GPT-6 Luna is 0.841 and not 0.766.
- [People read what the judge read](keys-people-2026-11-28.md), round 2a:
  three people answered the judge's question blind on 220 of its pairs; the key model's precision with their answers
  is 0.92 to 0.97 on plain A and 0.92 to 0.93 on style 3, against the judge's 0.96 to 0.97 and 0.92 to 0.93 on the same
  pairs; two of the three agree with the judge on 95 % of pairs, the third on 83 %. On 29 November a fourth reader,
  outside the work, read all 220: 0.964 and 0.921 against the judge's 0.966 and 0.927, agreement 88 %.
