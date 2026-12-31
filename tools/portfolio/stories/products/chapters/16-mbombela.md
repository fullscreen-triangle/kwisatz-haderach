+++
title = "mbombela"
tagline = "Answers the sentence at hand with one text over the pages a person has kept."
division = "information"
label = "Answers from kept pages"
field = "Answers with sources"
family = "knowledge"
card = "A program for one person's machine that takes the sentence being read or written as the question and answers it from the pages that person has kept, naming for each sentence of the answer its pages and its number of independent sources."
dek = "Nobody types a query. The sentence a person is on is the question, and mbombela answers it with one piece of text over every page it has kept. Each sentence of the answer names the pages it rests on and says how many independent sources stand behind it. Where the sources differ the answer says so, and a check refuses any response that states more than the pages give."
download = { glob = "mbombela/mbombela-*-windows-x64-setup.exe", platform = "Windows 10 and 11, 64-bit" }
describes = { version = "0.1.0", build = "5d77f62012de", source = "mbombela@0fd7ff8" }
+++

A person who reads or writes a text stops at a sentence and wants to know what the sources say about it. A search engine answers a typed query with a ranked list, and the sentence is left behind. mbombela is a program for one person's machine, started on 28 December 2026, that answers the sentence itself.[^readme] Its blueprint names the first problem to expect: a summary keeps what agrees and drops the page that says "not".[^problems]

## The sentence is the question

Nobody types a query: the sentence at hand is the question. mbombela lays a **profile** over that sentence and over every page it has kept. A profile is an anchor and a set of slots. The profile of an arrest has the anchor "arrest", "detain" or "taken into custody", and two slots, who and when. What the sentence fills is given, and what it leaves out is asked.[^profile]

The answer is one piece of text. Each of its sentences names the pages it rests on, and says how many independent sources stand behind it. Three things are held throughout.[^readme]

- **Nothing is chosen.** Where sources differ, the response says so. One that drops the dissent is refused.
- **A passage set apart gives no fact.** "Has not been arrested" is counted as a page that speaks of the matter, never as one that says it.
- **A sentence may say less than the pages give, and never more.** A check judges every response, whoever wrote it: fixed sentences or a model.

mbombela is not a search engine, and it ranks nothing. It contains no model, and it does not say whether a page is right. It reads no page itself. Reading a text under a profile is the work of [hinde](08-hinde.html), which the program starts.[^scope]

## How an answer is computed

The derivation states the computation in 75 numbered statements: definitions, conventions, proved and enumerated statements, and open ones.[^derivation]

### The outcome of a page

A page enters as a **capture**: a text with its key, written down once. A **value** is a name, or a closed interval of numbers, and a date is an interval of days. A value is never narrower than it was written: "in 2019" is the whole year. A value $v$ stands to a given value $g$ in exactly one of three ways:[^material]

$$
\text{apart: } v \cap g = \emptyset, \qquad \text{same: } v \subseteq g, \qquad \text{undecided: otherwise.}
$$

A **frame** is one window of a capture that holds the anchor. It has the state of every slot, the handle of its sentence, its place in the capture, and a mark. The mark says whether a word *sets it apart*: a word such as "not", "alleged" or "if". A **question** is a profile with values given for some slots and at most one slot that is asked. It names the slots that are required and the number of independent sources needed. The **verdict** of a frame is the first of four conditions that holds.[^frames]

| Verdict | Condition |
|---|---|
| `set-apart` | the frame is set apart |
| `apart` | a slot that is filled is apart from the value given for it |
| `fills` | every given slot is filled and the same, and every required slot and the asked slot are filled |
| `open` | otherwise |

The **outcome** of a page is the last verdict, in this order, that one of its frames has:

$$
\text{set-apart} \;<\; \text{apart} \;<\; \text{open} \;<\; \text{fills}.
$$

A page with no frame has the outcome `no-anchor`. A page that is apart is as useful as one that fills: it excludes.[^frames]

### Sources and independence

Sources are counted, and pages are not. Two pages are *joined* when both hold a frame of the same sentence, or when a map given from outside puts both in one group. A **cluster** is a set of pages joined directly or through other pages, and it is one source. A report copied with its sentences intact is counted once, however many pages carry it.

Under a question that asks a slot, a frame is a **candidate** when it is not set apart, every given slot of it is filled and the same, and the asked slot is filled. Its value is that of the asked slot. "Dana Krell has not been arrested" holds the anchor and the name, and is no candidate.[^sources]

### The status of a question

The **status** of a question on a set of pages is the first of five conditions that holds.

| Status | Condition |
|---|---|
| `nothing-observed` | there is no candidate |
| `contested` | two candidates of different clusters have values that are apart |
| `several-fit` | two candidates of one cluster have values that are apart |
| `not-enough` | the candidates come from fewer clusters than are needed |
| `published` | otherwise |

Where no two candidates are apart, the *agreed* value is the least value that holds every candidate. The *joint* value is the set of points every candidate holds. For intervals $[l_i, h_i]$:

$$
\text{agreed} = \bigl[\min_i l_i,\ \max_i h_i\bigr], \qquad \text{joint} = \bigl[\max_i l_i,\ \min_i h_i\bigr].
$$

One source writes "18 December 2026" and another "December 2026". Agreed is the month, and joint is the day. The **support** of a value is the number of clusters that have a candidate lying within it.[^sources]

### The response and its check

A *gathering* is a question with its pages, frames, clusters, outcomes, candidates and status. A **response** is the key of a gathering and a list of sentences. Each sentence has one of four kinds, and names what it rests on.[^response]

| Kind | Says |
|---|---|
| `agree` | a number of independent sources each give a value |
| `together` | the frames it names, read together, leave a value |
| `differ` | sources give values that are apart |
| `count` | a number of pages have one outcome |

A sentence is **sound** when it breaks none of the rules of its kind. An `agree` sentence states a value $v$ and a number $n$ over the frames $F$ it names. Every frame of $F$ must be a candidate, and

$$
\mathrm{value}(f) \subseteq v \ \text{ for every } f \in F, \qquad 1 \le n \le \bigl|\mathrm{clusters}(F)\bigr|.
$$

A response is **complete** when it leaves out none of three things. It holds a `differ` sentence where the status is `contested` or `several-fit`, and an `agree` sentence where the status is `published` or `not-enough`. It holds a `count` sentence for each outcome other than `fills` that has pages. A response is **accepted** when it names its gathering, every sentence of it is sound, and it is complete. Otherwise it is refused, with one sentence of the form `<label>: <blocker>; needs <remedy>` for each thing that is wrong.[^response]

The derivation proves a consequence of the rule for `agree`. With a value that holds $v$ and a number between one and $n$, the sentence stays sound. A writer may always say less, and never more. The **plain response** is what a writer with no model gives, and it is proved to be accepted. A writer that is a model is handed the *form* of the gathering: values, counts and places, and no word of any page.[^provenance]

## Seven invented pages

The worked example has seven short pages, all invented, read under the profile of an arrest. A person writes "Dana Krell was arrested." The sentence gives who and asks when.[^example]

| Page | Source | Outcome | The window |
|---|---|---|---|
| page-1 | page-1 | `fills` | Dana Krell was arrested yesterday in connection with the warehouse fire. |
| page-2 | page-1 | `fills` | the same sentence |
| page-3 | page-3 | `set-apart` | Police said on Friday that Dana Krell has not been arrested. |
| page-4 | page-4 | `apart` | Sam Orlin was arrested yesterday after a search of the harbour offices. |
| page-5 | page-5 | `fills` | Dana Krell was arrested in 2019 for an unrelated offence and released without charge. |
| page-6 | page-6 | `no-anchor` | (no window holds a cue of the anchor) |
| page-7 | page-7 | `fills` | Officers detained Dana Krell on 18 December 2026 at a flat in Port Varo. |

Pages 1 and 2 hold one sentence with one handle, so they are one source. The pages give two dates that are apart, from different sources, so the status is `contested`. The plain response of the reference model is this text:

> The sources differ. Two independent sources give 2026-12-18. One independent source gives 2019-01-01 to 2019-12-31. One page says something else. One page speaks of it with a word that sets it apart. One page has no place for the question.

The first sentence rests on pages 1, 2, 5 and 7, the second on pages 1, 2 and 7, and the third on page 5. A summary that reported only 18 December would have dropped page 5. The derivation then changes the response in seven ways, one for each way of saying more than the pages give. Each is refused under one label.[^example]

| The change | Refused as |
|---|---|
| the sentence that the sources differ is left out | `dissent-left-out` |
| three sources are claimed for 18 December 2026 | `too-few` |
| 2019 is narrowed to 1 January 2019 | `narrower` |
| the denial of page 3 is named as a source | `not-a-candidate` |
| the arrest of another person is named as a source | `not-a-candidate` |
| the page with no place for the question is not counted | `count-left-out` |
| two pages are said to say something else | `wrong-count` |

## The parts

mbombela is one program, `mbombela`. Its **host** keeps the pages and the profiles, starts hinde for each text, and hands over what hinde read. It listens on the address 127.0.0.1 and on no other. Its **page** is where a person writes. The sentence under the cursor is answered half a second after the cursor rests on it. The **extensions** for Chrome, Edge and Firefox are built from one source. They keep the pages a person reads, and answer the sentence a person is on, on any page (`Alt+M`). No page is fetched: a page is read where a person has it open, or from a file they chose.[^parts]

A round has two halves. hinde reads the sentence and the pages, and that needs the host. The answer is then computed from the readings, and that needs only the core. The page and the extensions compute every response in the browser, with the Rust core compiled to WebAssembly.[^parts]

Python is used for prototyping and validation, Rust for the final code, and TypeScript for the user interface. The Python package is the reference model. A second computation, `src/mbombela/direct.py`, decides the same things and shares no code with it. The Rust code is five crates: the core, a gathering and a response as files, the engine for a browser, the host, and the program.

An implementation is held to the reference in one way: it reproduces `conformance/vectors.json`. That file holds 61 cases, 280 refused responses, and the written form on 31 probes. It also holds three gatherings and responses as files, five responses as a shell shows them, and 14 whole rounds. The Rust core is held to every case, every refused response, every id and key, every word and every whole round.[^readme]

## What it is built on

mbombela reads the files of four programs and starts them as programs. It changes none of them.[^readme]

| Program | Gives |
|---|---|
| hinde | the form of a page (contract K15), and the reading of a text under a profile (contract K16) |
| conspirator | which pages are one source |
| ndombolo | the text at hand: its units and the person's acts |
| [enthalpy](02-enthalpy.html) | the record under which a model may propose |

For the terms of the text at hand it also starts martial, and reads the graph and the reports that program prints. The notepad ndombolo asks mbombela for the sentence under its cursor, and its installer carries mbombela.

## What has been checked

The script of the derivation checks 66 of the 75 statements on 2,001 cases and exits 0. Nine are open. The cases hold 4,974 pages and 6,193 frames. For a definition the script counts the cases in which the model and the second computation disagree, and for a proved statement the cases in which it fails. Every count of exceptions in the ledger is 0. The script also damages 10,736 responses on purpose, and both computations refuse each with the label of the damage.[^ledger]

The reference has 84 tests and the Rust workspace 73. The built engine has 9 tests against the vectors, and the extensions have 25. The built page is walked in a real browser in 20 steps, and the extension in 15. Both walks pass in Edge 159 and Firefox 162.[^readme]

## Installing it

On Windows, mbombela is installed by one file, `mbombela-<version>-windows-x64-setup.exe`. It needs no administrator rights. The installer holds the program, the page, the extension for Chrome and Edge and the one for Firefox. It also holds an example of a profile and seven invented pages, and hinde with the uv that installs it.[^packaging]

The program goes into the folder `Programs\mbombela` under the person's local application data, and its folder `bin` goes on the person's path. What a person keeps is elsewhere, in the folder `.mbombela` of their own folder. Neither installing nor removing the program touches it. Installing hinde is a task of the installer that a person can switch off. That step downloads Python 3.13 and the two packages hinde needs, once.[^packaging]

Start menu > mbombela starts the program and opens its page at `http://127.0.0.1:7320/`. The example is tried in three steps.[^installed]

1. Under "Profiles", add `examples\arrest\profile.toml`. Without a profile, no sentence puts a question.
2. Under "The pages", add the seven files of `examples\arrest\pages`.
3. Write: Dana Krell was arrested.

The answer says that the sources differ on the day, and which pages say what. mbombela fetches no page and calls no model, and nothing is sent anywhere.[^installed]

Version 0.1.0 was tried so on 30 December 2026, on the machine that built it. The installer is 20 MB. Installed, with hinde and its Python, it takes 154 MB. In Edge the first answer came 3.2 seconds after the sentence was typed, with eight texts for hinde to read. The second came after 1.3 seconds.[^packaging]

## Limits, and what is not built

The repository lists its own limits.[^limits]

- The installer is for Windows on x64 only. It is not signed, so Windows asks before it runs it.
- The extensions are not in a store, and the program does not look for a newer release.
- A new sentence costs one start of hinde for each kept profile. That is a second or more, so the answer follows a pause in writing and not each key.
- hinde's reader of profiles reads English, names from a list in the profile, quantities and dates.
- Pages are one source when they hold one sentence. A paraphrase, and an article that cites another, count as two.
- The walks in a browser ran on seven invented pages. No real article was read.

Four things are not built: fetching pages, clusters from citations, a writer with a model, and search.[^readme]

Nine statements of the derivation are open. One asks whether a citation joins two pages into one source. One concerns a page that states a wrong value in plain words, against which two independent sources are the only guard.[^open] The check says that a response states no more than the gathering gives. It does not say that the pages are right, or that the profile asked the right thing.[^claims]

[^readme]: mbombela repository, `README.md`. Paths in these notes are relative to the mbombela repository.
[^problems]: `docs/architecture/README.md`, section 9.
[^profile]: `docs/derivation/10-a-worked-example.md`; `docs/derivation/04-the-text-at-hand.md`, D4.1.
[^scope]: `docs/derivation/01-scope.md`, section 1.3.
[^derivation]: `README.md`; `docs/derivation/README.md`.
[^material]: `docs/derivation/02-material.md`, D2.3 to D2.5.
[^frames]: `docs/derivation/03-frames.md`, D3.1 to D3.5.
[^sources]: `docs/derivation/05-sources-and-gathering.md`, D5.1 to D5.5.
[^response]: `docs/derivation/06-the-response.md`, D6.1 to D6.3; the gathering is D5.7, and the form of a refusal is C1.6.
[^provenance]: `docs/derivation/06-the-response.md`, D6.4, T6.1 and T6.3; `docs/derivation/07-provenance.md`, D7.2.
[^example]: `docs/derivation/10-a-worked-example.md`.
[^parts]: `README.md`, `web/README.md` and `extension/README.md`.
[^ledger]: `docs/derivation/12-ledger.md`; `docs/derivation/06-the-response.md`, E6.2.
[^packaging]: `packaging/README.md`.
[^installed]: `packaging/windows/README.txt`.
[^limits]: The limits of `packaging/README.md`, `packaging/windows/README.txt`, `web/README.md` and `extension/README.md`.
[^open]: `docs/derivation/11-what-exists-and-what-is-held.md`, O11.2 and O11.7.
[^claims]: `docs/architecture/README.md`, section 12.
