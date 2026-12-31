# martial

martial reviews prose that an AI agent has been asked to improve. The agent writes and martial judges.
It reads a manuscript or a software document and reports what is unclear, unsupported or unresolved, by `file:line:col` and a stable code.
With the version an edit started from, it also reports what the edit made untrue.
There is no model inside, so the same text always gets the same report.
An agent can therefore tell whether its edits helped, and two agents reviewing one text agree.

## Handing martial a task

```bash
martial check paper.tex --profile manuscript
martial check README.md --profile software-doc --repo .
martial check README.md --against README.orig.md --json
martial check README.md --terms field.txt --own-terms docs/glossary.md
martial claims paper.tex --skeleton
martial describe
```

A user asks an agent to improve a text; the agent runs this loop:

1. Pick the profile for the task (table below) and keep a copy of the file.
2. Run `martial check`. Fix the problems marked `[agent]`, top of the list first.
3. For every cited claim, add an evidence entry to the sidecar whose quote is copied from the source file.
4. Run it again with `--against` the copy. Drift problems catch numbers, citations and claim strength the edit changed.
5. Stop when the verdict is `clean`, or when only `[author]` problems remain. Report those to the user as they are.

The agent never invents a citation, a number or an expansion to make a problem go away.
`martial describe` prints the whole contract: the loop, every code, the sidecar schema and every word list.

| Profile | Use for | Checks |
|---|---|---|
| `manuscript` | papers, theses, reports, abstracts | structure, citations, clarity, claim support, verbatim quotes from sources |
| `software-doc` | READMEs, guides, API and command-line docs | structure, clarity, claim support, and that every named path, identifier, flag and command exists in the repository |
| `general` | letters, notes, posts | structure and clarity |

## What comes back

Each problem has a location, a code, a status, who can resolve it, a message saying what resolves it, and an excerpt:

```text
examples/manuscript/sections/results.tex:10:13 violated unknown_citation [agent]
  > \citet{smith2021}
  "smith2021" is not a key in the bibliography; did you mean "smith2020"?
```

- `violated`: a decidable check failed. `undecided`: the check fired but cannot decide, and the message says what would.
- `[agent]`: the agent can resolve it from the text, the repository and the sources. `[author]`: only the author knows the answer.
- The list is ranked. Violations come first, then problems in sections the document refers to most.

The verdict is `clean`, `violated`, `undecided` or `incomplete`, with exit codes 0, 1, 3 and 3.
Exit code 2 means the input could not be read.
`incomplete` means a required check could not run, for example quote verification without a sources directory, and is never a pass.
`clean` means every required check ran and found nothing; it is not a judgement that the text is good.
With `--json` the report carries the same fields, plus the SHA-256 of the judged text as `stage`.

## The sidecar

The sidecar is where an agent states support, and martial checks every entry.
It sits beside the document as `<stem>.martial.json`; for example `paper.martial.json` sits beside `paper.tex`.

```json
{
  "version": "martial/v0",
  "profile": "manuscript",
  "sources": "sources",
  "terms": { "WAL": "write-ahead log; the readers run databases" },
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

- `quote` must occur in the source text `sources/<key>.txt`, and the sentence must cite that key, because a reader cannot see the sidecar.
- `within` must name a label or heading anchor of the document.
- `not_a_claim` is refused for a sentence that uses a closing verb such as `proves`, `demonstrates`, `establishes` or `guarantees`.
  Words in inline code are mentioned, not used, so martial does not read them as claims.
- A waiver applies only to codes marked waivable, stays visible in the report, and becomes a problem itself once nothing matches it.

## Terminology

A text is written for readers who hold some terms and not others.
martial takes that as a graph of terms in two scopes and reads the text against it.

```bash
martial check README.md --terms field.txt --own-terms docs/glossary.md
martial terms docs/glossary.md --scope own --uses-from docs
```

- `--terms` names the terms the readers accept. A sentence that defines or expands one is reported as `accepted_term_explained`.
- `--own-terms` names the project's own terms. A term the text uses before introducing it is reported as `term_not_introduced`.
- A word in both scopes is the author's to settle, and is reported as `accepted_term_redefined`.

A text introduces a term by setting it off in a sentence that uses it, or by naming a section after it.
It can also say so in words, as in "we call these adapters bridges", or link to the file that defines the term before the first use.

A graph is read from a Markdown glossary table, LaTeX glossary entries, a plain list of terms, or an N-Triples file of labels and definitions.
A document given as a source contributes the terms it defines.
`martial terms` prints the graph as JSON, with each term's meanings and sentences that use it, and writes no file.
The sidecar key `terminology` names the graphs, so that `martial check` finds them without options.

martial reads no meaning. It decides whether a word is used as the term by the words around it.
A use counts when its sentence shares a content word with one of the term's meanings.
The meaning that shares most is the sense the report gives, and the report lists every other use as not judged.
With `--json` the report names, for each term the text uses, its state, the place of the use that state is about, and the sentence.
A program that reads many texts can count from this in how many a term is used without an introduction.
With an accepted graph, `undefined_acronym` is not reported for a short form the readers hold.
A word that the project's graph and the readers' graph give the same meaning is the readers': it needs no introduction.

## Tables

A number in a table says nothing alone. It says something against the numbers beside it, for rows that are alike in the other columns.
`martial numbers` turns each table of a text into statements about its rows, and tests each statement against every row before it prints it.

```bash
martial numbers examples/numbers/results.md
martial numbers examples/numbers/isomers.csv --question "what separates the isomers"
```

The second command prints one sentence as what the table says:

```text
5a, 6a and 7a agree in 3 columns (molar mass, g/mol, heavy atoms and rings) and differ in conversion (5.0, 97.4, 0.6) and isomer.
```

- It reads Markdown tables, CSV and TSV files, the tables of an HTML page and a JSON list of records.
It reads LaTeX tables with the files and the macros the text brings in, and a chart spec with its data file.
- A cell is an interval. `97.4 ± 1.9` and `> 99` are read as what they say, and two cells are ordered only when their intervals do not overlap.
- The statements a caption asks for come first, or those that `--question` asks for. With `--terms`, a word of the question reaches a row through the meaning a glossary gives its name.
- When nothing asks for one statement, the first three are given and the answer says that nothing chose them.

The sentences of the text that are about a table are read as claims and tested the same way.
In `examples/numbers/results.md` the text says that yield is highest for run d, and the table gives run c 71 ± 2 against 68 ± 4.
The record does not order those two, so the claim is left open and nothing is reported.
The text also says that purity falls as temperature rises, and every row carries that.
A claim that a row goes against makes `martial numbers` exit with 1, and `martial check` reports the sentence as `table_claim_flipped`.
That problem is the author's, because the sentence or the table is wrong and the text does not say which.

There is no model here either. The statements are true of the rows as recorded.
They do not say what the author meant the table to show, and a new row can overturn one.

## Calling it from an agent

[AGENT_GUIDE.md](AGENT_GUIDE.md) is written for an agent that has never seen martial.
It covers when to use it, the loop, what to do with every code, the rules an agent must not break, and how to report to the user.
The binary carries it: `martial guide` prints it, and the Model Context Protocol (MCP) tool `martial_guide` returns it.

The binary has no network access and opens no port.
`martial mcp` serves MCP on stdin and stdout with five tools: `martial_check`, `martial_claims`, `martial_terms`, `martial_guide` and `martial_describe`.
Register it with an agent:

```bash
claude mcp add --scope user martial -- martial mcp
```

or in any client's server list, as in [integrations/vscode/mcp.json](integrations/vscode/mcp.json):

```json
{ "mcpServers": { "martial": { "command": "martial", "args": ["mcp"] } } }
```

[integrations/claude-skill/SKILL.md](integrations/claude-skill/SKILL.md) is a Claude Code skill that tells an agent when to reach for martial; copy it to `~/.claude/skills/martial/`.
Agents without MCP call the command line with `--json`. A document can also arrive on stdin with `-` and `--format md` or `--format tex`.

## In CI

`--annotate github` prints GitHub Actions annotations, so each problem appears on its line in a pull request.
Other repositories can use the action in [action.yml](action.yml):

```yaml
- uses: fullscreen-triangle/kwisatz-haderach/martial@main
  with:
    files: README.md docs/guide.md
    profile: software-doc
    fail-on: violated
```

It builds martial from the referenced version, annotates every problem, and writes each report to the job summary.
It fails the step when a file reaches the `fail-on` verdict, and sets the output `verdict` to the worst verdict over all files.

## Install and develop

```bash
cargo install --path .
cargo test
cargo clippy --all-targets -- -D warnings
```

The only dependencies are `serde` and `serde_json`. Readers, checks, SHA-256 and the MCP server are written here.

The examples are part of the contract. Each one in [examples](examples) must produce exactly the problems that `tests/examples.rs` lists, in that order:

| Example | Shows |
|---|---|
| [software-doc](examples/software-doc/repo/README.md) | missing flags, scripts, examples and make targets; terms and a waiver |
| [manuscript](examples/manuscript/paper.tex) | `\input` files, bibliography keys, verified and failed quotes, abstract claims |
| [drift](examples/drift/after.md) | an edit that strengthened claims, changed numbers and added a citation |
| [terminology](examples/terminology/note.md) | own terms used before they are introduced, accepted terms explained, a word in both scopes |
| [clean](examples/clean/note.md) | a clean verdict |

CI runs the tests on Linux, macOS and Windows, and runs martial on this README, the agent guide and the skill.
It also runs the action on clean documents, which must pass, and on the drift example, which must fail.
`tests/guide.rs` fails when the agent guide's code table disagrees with the binary's codes.

## Status

Working:
- Markdown and LaTeX readers, including `\input`, theorem-like environments, floats, footnotes and code.
- The `manuscript`, `software-doc` and `general` profiles, with the sidecar, drift checks, the command line and the MCP server.
- Term graphs and the terminology check, for Markdown and LaTeX texts.
- `martial numbers`: what a table shows, for Markdown, LaTeX, CSV, TSV, HTML, JSON records and chart specs, and the `numbers` check on sentences about a table.

Not yet:
- reStructuredText and plain-text readers.
- Sources other than plain text, such as PDF.
- Calibrated thresholds for the word lists.
- Terminology in LaTeX tables, and term graphs from Turtle or other serialisations than N-Triples.
- A reading of sense beyond shared words: a term used in an unlisted sense is not detected.
- Equations. A table is read, and a chart through the table behind it; an equation is not.
- Statements about a distribution, or about a trend that some rows go against. A statement is printed only when no row goes against it.
- A sentence about a table that names a column by another word than the table does. It is not read as a claim.
