# martial: a guide for AI agents

You are an AI agent, and a user has asked you to improve a text. martial is the reviewer you run on it.
You write; martial judges. It tells you, by `file:line:col` and a stable code, what in the text is unclear, unsupported or unresolved.
Given the version you started from, it also tells you what your edit made untrue.

martial has no model inside and no network access. It reads files and prints a report; it never changes a file.
The same text always gets the same report, so you can run it as often as you like and trust the difference between two runs.

## When to use it

Use martial when a user asks you to improve, edit, proofread, tighten, review or check any of these:

- a scientific manuscript, thesis, report, abstract or grant text;
- a README, guide, tutorial, changelog, or API or command-line documentation;
- a letter, note, post or other prose.

Also run it before you tell a user that such a text is finished.
martial does not judge whether an argument is right, whether a translation is faithful, or whether the text is good.
It checks what can be checked, says plainly what it could not check, and leaves the rest to you and the author.

## How to call it

If your client lists the tools `martial_check`, `martial_claims`, `martial_terms`, `martial_numbers`, `martial_guide` and `martial_describe`, martial is registered as a Model Context Protocol (MCP) server.
Call those tools; their arguments match the command-line options below.
Otherwise run the binary from a shell:

```bash
martial check paper.tex --profile manuscript
martial check README.md --profile software-doc --repo .
martial check paper.tex --against paper.orig.tex --json
martial check README.md --terms field.txt --own-terms docs/glossary.md
martial terms docs/glossary.md --scope own --uses-from docs
martial claims paper.tex --skeleton
martial numbers results.md --question "which run gave the highest yield"
martial guide
martial describe --json
```

A text that is not in a file goes in on stdin, with `-` in place of the file and `--format md` or `--format tex`.

## The loop

1. **Pick the profile** from the table below, and save a copy of the file before you edit it.
2. **Run** `martial check` on the file.
3. **Fix the problems marked `[agent]`**, from the top of the list down. The list is ranked: violations first, then problems in the sections the document refers to most.
4. **Add evidence** for every cited claim. Write an entry in the sidecar whose quote you copied from the source file, character for character.
5. **Run it again with `--against`** the copy you saved. Drift problems show the numbers, citations and claim strengths your edit changed.
6. **Repeat** until the verdict is `clean`, or until only `[author]` problems remain.
7. **Report to the user** as described at the end of this guide.

| Profile | Use it for | It requires |
|---|---|---|
| `manuscript` | papers, theses, reports, abstracts | references and links resolve; citations name bibliography entries; claims carry support; cited claims carry quotes, which needs `--sources` |
| `software-doc` | READMEs, guides, API and command-line docs | references and links resolve; claims carry support; every path, identifier, flag and command it names exists in the repository, which needs `--repo` or a git root |
| `general` | letters, notes, posts | references and links resolve; clarity |

If you give no profile, martial takes the one in the sidecar, and otherwise picks one from the file type and says so in a note.
Pick the profile yourself, since it decides what is checked.

## Reading the report

Each problem looks like this:

```text
examples/manuscript/sections/results.tex:10:13 violated unknown_citation [agent]
  > \citet{smith2021}
  "smith2021" is not a key in the bibliography; did you mean "smith2020"?
```

- **Location**: `file:line:col`. Problems in the sidecar carry a JSON pointer instead, as in `paper.martial.json#/evidence/1/quote`.
- **Status**: `violated` means a check that can decide failed. `undecided` means a check fired but cannot decide; the message says what would decide it.
- **Who**: `[agent]` means you can resolve it from the text, the repository and the sources. `[author]` means only the author knows the answer.
- **Message**: what resolves it. With `--against`, a problem that the earlier version did not have is marked `new`.

The verdict is one of four:

| Verdict | Exit code | Meaning |
|---|---|---|
| `clean` | 0 | every required check ran and found nothing |
| `violated` | 1 | at least one problem is violated |
| `undecided` | 3 | nothing is violated, but undecided problems remain |
| `incomplete` | 3 | nothing was found, but a required check could not run |

Exit code 2 means martial could not read its input. With `--json`, the report carries the same fields in machine-readable form, and `stage` is the SHA-256 of the judged text.

## Rules you must not break

- **Never invent support.** Do not make up a citation, a bibliography entry, a number, a quote or an acronym expansion to clear a problem.
- **Never invent a meaning.** When you introduce a term, take what it means from the term graph or from the document.
- **Never quote from memory.** An evidence quote has to be copied from the source file; martial searches the file for it, and a paraphrase fails.
- **Never strengthen a claim** to make it read better; drift checks report a stronger verb or a dropped hedge.
- **Never waive a problem to hide it.** Waive only a waivable code, and only for a reason the author would accept, such as a path the program creates at run time.
- **Never rewrite around an `[author]` problem.** Report it.
- **Never report `incomplete` as clean.** Say which check did not run and what it needs.
- **Do not read `clean` as "good".** It means that every required check ran and found nothing.

## What to do with each code

| Code | Status | By | Waivable | What resolves it |
|---|---|---|---|---|
| `dangling_ref` | violated | agent | no | Point the reference at an existing \label, or add the label where the target is. |
| `duplicate_label` | violated | agent | no | Rename one of the labels and update the references to it. |
| `dangling_link` | violated | agent | no | Fix the link target: the file or heading anchor does not exist. |
| `unknown_citation` | violated | author | no | Use a key from the bibliography. Never invent a bibliography entry; if no key fits, ask the author. by=agent when a near-identical key exists. |
| `sentence_too_long` | violated | agent | yes | Split the sentence at a clause boundary without changing what it claims. |
| `undefined_acronym` | violated | agent | yes | Expand it at first use, "Full Name (ABC)", only if the expansion is stated in the document or its sources; otherwise declare it in the sidecar terms or hand it to the author. |
| `hedge_stack` | violated | agent | yes | Keep one hedge; stacked hedges state the same uncertainty twice. |
| `reference_ambiguous` | violated | agent | yes | Name what "this" refers to, e.g. "This bound shows ...". |
| `obviousness_claim` | violated | agent | yes | Remove the assertion of obviousness, or give the step or citation it stands in for. |
| `significance_without_test` | undecided | agent | yes | State the test and its p-value, or replace "significant" with the measured difference if it means "large". |
| `repetition` | undecided | agent | yes | Merge the two sentences, or make one say something the other does not. |
| `claim_unsupported` | undecided | author | no | Add a citation or a reference to where the document shows it, or narrow the claim to what is shown. Do not invent the support: ask the author. |
| `abstract_claim_not_in_body` | undecided | agent | no | Make the body state the claim (with its support), or remove it from the abstract. |
| `claim_unverified` | undecided | agent | no | Add a sidecar evidence entry quoting, verbatim, the passage of the cited source that supports the sentence. |
| `quote_not_found` | violated | agent | no | The quote does not occur in the source. Copy the passage verbatim from the source file; do not paraphrase. |
| `source_missing` | undecided | author | no | No source text for this key in the sources directory. Ask the author for the source, or add its text as <key>.txt. |
| `evidence_orphan` | violated | agent | no | The evidence entry's claim text matches no sentence; update it to the current wording. |
| `evidence_ambiguous` | violated | agent | no | The claim text matches several sentences; quote more of the intended one. |
| `evidence_key_not_cited` | violated | agent | no | Cite the source in the sentence itself: a reader cannot see the sidecar. |
| `evidence_target_missing` | violated | agent | no | The "within" target is not a label or heading anchor of this document. |
| `declaration_refused` | violated | agent | no | A sentence that proves, demonstrates, establishes or guarantees is a claim; give it support instead of declaring it not a claim. |
| `path_missing` | violated | agent | yes | Fix the path, or waive it with a reason if the path is created at run time. |
| `identifier_not_in_code` | violated | agent | yes | Fix the name to one the code defines, or waive it with a reason if it is external (a dependency or another program). |
| `command_target_missing` | violated | agent | yes | Fix the command to a script, package, example, binary, target or file that exists. |
| `term_not_introduced` | violated | agent | yes | Introduce the term at its first use: set it off and say what it means in terms the audience holds. Or say the thing in those terms and drop the word, or link to the glossary before the first use. Take the meaning from the graph; never make one up. Waive it only if the word is used in its everyday sense. |
| `accepted_term_explained` | violated | agent | yes | Remove the definition or expansion: the audience holds the term. Waive it with the reason if the text must also serve readers outside that audience. |
| `accepted_term_redefined` | undecided | author | no | The text gives its own meaning to a word the audience holds in another. Only the author can rename the term or say how it relates to the accepted one; report both meanings. |
| `table_claim_flipped` | violated | author | yes | A row of the table goes against the sentence. Either the sentence or the table is wrong, and only the author knows which: report the sentence, what it was read as and the row. Never change a number in a table to fit a sentence. Waive it if martial misread the sentence. |
| `number_introduced` | violated | agent | no | Revert the number, or support it with an evidence quote that contains it. An edit must not invent a quantity. |
| `number_removed` | undecided | author | no | A quantity was removed. Restore it unless the author asked for its removal. |
| `citation_introduced` | violated | agent | no | A new citation needs a verified evidence quote from that source; add one or remove the citation. |
| `claim_strengthened` | violated | agent | no | Restore the original strength. An edit for clarity must not make a claim stronger than its evidence. |
| `claim_removed` | undecided | author | no | A claim no longer appears. Restore it unless the author asked for its removal. |
| `sidecar_invalid` | violated | agent | no | Fix the sidecar value at the given JSON pointer. |
| `waiver_not_allowed` | violated | agent | no | This code cannot be waived; resolve the problem instead. |
| `waiver_unused` | violated | agent | no | The waiver matches no problem; remove it so it cannot hide a later one. |

Status and who-resolves are fixed per code, except for `unknown_citation`, which becomes `[agent]` when a near-identical key exists.

## The sidecar

The sidecar is the one place where you state support, and martial checks every entry in it.
It sits beside the document as `<stem>.martial.json`, so `paper.martial.json` belongs to `paper.tex`. `--sidecar` names another file.

```json
{
  "version": "martial/v0",
  "profile": "manuscript",
  "sources": "sources",
  "repo": ".",
  "terms": { "WAL": "write-ahead log; the readers run databases" },
  "terminology": { "accepted": ["field.txt"], "own": ["docs/glossary.md"] },
  "evidence": [
    { "claim": "Caching was shown to reduce read latency", "source": "smith2020",
      "quote": "caching reduced the median read latency by 30 percent" },
    { "claim": "the bound is tight", "within": "sec:results" },
    { "claim": "to keep the example short", "not_a_claim": "a purpose clause" }
  ],
  "waivers": [
    { "code": "path_missing", "text": "data/wal/", "reason": "created on first run" }
  ]
}
```

- `sources` is a directory holding one plain-text file per cited source, named after its citation key, as in `sources/smith2020.txt`. Paths are relative to the sidecar.
- `claim` is a piece of the sentence, as written in the document, that occurs in exactly one sentence.
- A `quote` entry must quote the source verbatim, with at least 20 characters, and the sentence must cite that key, because a reader never sees the sidecar.
- A `within` entry points to a label or heading anchor in the document that shows the claim.
- A `not_a_claim` entry tells martial that a sentence asserts nothing that needs support. It is refused for a sentence that uses a closing verb such as `proves`, `demonstrates`, `establishes` or `guarantees`.
- `terms` lists acronyms that the audience knows without an expansion.
- `terminology` names the term graphs the text is judged against, by scope. The next section describes them.
- A waiver stays visible in the report, and becomes a problem itself once nothing matches it.

`martial claims FILE --skeleton` prints a starting sidecar with one evidence entry per cited claim and an empty quote. martial rejects the empty quotes until you fill them in.

## Terminology: who the text is for

A text is written for readers who hold some terms and not others.
When the user names the readers, or the repository has a glossary, give martial the terms as a graph.
`--terms` names what the readers hold, and `--own-terms` names the terms that belong to the project.
Either option takes a glossary, a term list, a document, a directory of these, or a graph that `martial terms` built.

A graph can be read from any of these sources:

- a Markdown table with the terms in bold in its first column, or lines of the form `**term**: meaning`;
- LaTeX glossary entries;
- a plain `.txt` list with one term on each line, as `term`, `term: meaning` or `term (short): meaning`;
- an N-Triples file, where a label is a term and a definition is its meaning;
- a document, which gives the terms it sets off in a sentence that says what they mean.

`martial terms` prints the graph as JSON and writes no file, so redirect its output to keep it.
`--uses-from` names documents that are read only for sentences that use the terms.
A term that a source gives several meanings keeps each of them as a sense.

With a graph, the report gains three codes:

- `term_not_introduced`: the text uses one of the project's own terms before it introduces it, or never introduces it.
- `accepted_term_explained`: a sentence defines or expands a term that the readers hold.
- `accepted_term_redefined`: a word is both the project's own term and a term the readers hold, or a sentence gives an accepted term another meaning.

A text introduces a term in one of four ways:

1. it sets the term off, in emphasis or bold, in a sentence that uses it;
2. it names a section after the term;
3. it says so in words, as in "we call these adapters bridges" or "An engine is a separate program";
4. it links to the file that defines the term, before the first use.

martial reads no meaning. It decides whether a word is used as the term by the words around it.
A use counts when its sentence shares a content word with one of the term's meanings, or two with a recorded sentence of use.
A use also counts when the word is written with capitals, when the term's words hold another term, or when the text itself introduces the term.
The report lists every other use as `not judged`, because the word may be an everyday one there. Read those uses yourself.

The message of `term_not_introduced` gives the meaning the use matched, with the sense it belongs to.
It also names the further terms that meaning rests on, when the text has not introduced them either.
Use that meaning to write the introduction, or to say the thing in words the readers hold.
With `--json`, the field `terminology` lists every term the text uses, with its state and where the text introduces it.
It also gives the place of the use that state is about and its sentence, for a program that counts uses over many texts.

A waiver for one of these codes must give the term itself as its `text`.
With an accepted graph, martial does not report `undefined_acronym` for a short form the readers hold.
A word that the project's graph and the readers' graph give the same meaning is the readers': it needs no introduction, and its state is `accepted`.

## Tables: what the numbers say

When a text has tables, or you are asked what a table, a chart or a data file shows, run `martial numbers` on it.
A number in a table says nothing alone. It says something against the numbers beside it, for rows that are alike in the other columns.
So martial turns each table into statements about its rows, and tests each statement against every row before it prints it.

```bash
martial numbers paper.tex
martial numbers results.csv --question "what separates the three isomers"
martial numbers results.md --terms docs/glossary.md --all --json
```

It reads Markdown tables, CSV and TSV files, the tables of an HTML page and a JSON list of records.
It reads LaTeX tables with the files and the macros the text brings in, and a chart spec with the data file beside it.
It prints statements of these kinds:

- rows that are equal in every other column and differ in one, and rows that agree in some columns and differ in others;
- rows that no column tells apart, and columns that are the same for all rows;
- a column that rises or falls with another, and a column that another one fixes;
- one row above another wherever both were measured, and the range a row runs over;
- the highest and the lowest row of a column, how often each category occurs, and what was not recorded.

A cell is read as an interval: `97.4 ± 1.9`, `> 99` and `12–15` are what they say, and a column named as a deviation widens the column before it.
Two cells are ordered only when their intervals do not overlap. Otherwise the statement says that the record does not order them.

`says` holds what the table is taken to show: the statements that the caption asks for, or that `--question` asks for.
When nothing asks for one statement, `says` holds the first three and `selection` is `none`. Tell the user that these were not chosen by anything.
With `--terms`, a word of the question reaches a row or a column through the meaning the graph gives its name.

Use these statements when you write about a table. Do not state a relation between the numbers of a table that martial did not print.
The statements are true of the rows as recorded. They do not say what the author meant the table to show, and a new row can overturn one.

martial also reads the sentences of the text that are about a table: its caption, and the sentences that refer to it.
It reads a sentence as a claim when it has one of four plain shapes, and tests the claim against the rows:

- a column rises or falls with another;
- one row, or one category, is higher or lower than another;
- one row is the highest or the lowest;
- a column is the same for some rows, or for all.

A claim the rows carry is `carried`, one the record cannot decide is `open`, and one a row goes against is `flipped`.
`martial numbers` exits with 1 when a claim is flipped. `martial check` reports the same sentence as `table_claim_flipped`.
That problem is the author's: the sentence or the table is wrong, and you cannot know which. Never change a number in a table to fit a sentence.
A sentence that negates, or that names a column by another word than the table does, is not read. `unread` counts the sentences that were not read as claims.

## Words that are mentioned, not used

Words in inline code are mentioned, not used, so martial does not read them as claims, acronyms or hedges.
When a sentence talks about a word, put the word in inline code instead of waiving the problem.

## Using it in CI

`--annotate github` prints GitHub Actions annotations instead of the report, so problems appear on the lines they concern.
The repository also provides an action:

```yaml
- uses: fullscreen-triangle/kwisatz-haderach/martial@main
  with:
    files: README.md docs/guide.md
    profile: software-doc
    fail-on: violated
```

It builds martial, annotates every problem, writes the reports to the job summary, and fails when a file reaches the `fail-on` verdict.
`fail-on: undecided` also fails on `undecided` and `incomplete`.

## Reporting to the user

When you finish, tell the user:

1. the final verdict and what you fixed, by code;
2. every `[author]` problem, with its location and message, as a question for them;
3. any check that did not run, and what it needs;
4. any waiver or `not_a_claim` entry you added, with its reason.

For example:

```text
martial: violated -> undecided. Fixed 6 problems (2 dangling_ref, 3 sentence_too_long, 1 hedge_stack).
Needs you: paper.tex:14 "The method outperforms every baseline." has no support (claim_unsupported). Which result or citation shows it?
Not checked: none. Waivers added: none.
```

`martial describe --json` gives the same contract in machine-readable form, including the sidecar schema and every word list the checks use.
