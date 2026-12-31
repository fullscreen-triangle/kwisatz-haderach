# The newsletter

A story of the newsletter is written when the public record fills a profile, and not before.
No model decides what is news. A model writes a story only from a sheet of facts that was computed, and martial holds what it wrote against that sheet.

## The loop

```bash
python newsletter.py gather        # the public records, written down as captures and readings
python newsletter.py stories       # which stories are ready, which are open, and what each needs
python newsletter.py brief KEY     # the sheet of facts of a ready story
# an agent writes newsletter/issues/<slug>.md from the sheet
python newsletter.py check newsletter/issues/<slug>.md
```

The site builder publishes every issue in `issues/` at `/newsletter/`, and the newest on the research page.

## What each step does

1. **Gather.** Each record is written down once as a capture: its address, its text, and the key of that text.
   A capture has units, and each unit has a handle computed by hinde's rule of contract K15.
   Each capture is also written as a reading: one Turtle file, in conspirator's form, with the frames it fills.
   The release profile reads three records for each product: its page, the files the site serves (in `/download/index.json`), and its update channel, a JSON file that stands beside the installer on the site.
2. **Stories.** conspirator is asked, as a separate program, which fillings of the profile exist and on which witnesses each slot rests.
   A story exists for each value of the profile's key. It is `ready` when every required slot has one value and enough independent witnesses.
   Otherwise it is `open`, and the list names what it needs.
3. **Brief.** The sheet of facts states every filled slot as a sentence, with the records it rests on.
4. **Write.** An agent writes the issue from the sheet.
5. **Check.** Every number of the issue must stand in the sheet. martial then reads the issue as an edit of the sheet, so a new number or a new citation is a problem.
   A fact of the sheet that the issue leaves out is no problem, because a story selects.

## Rules for the agent that writes

- Write from the sheet and from nothing else. Do not open the product's documentation for more to say.
- Write no number, date, version or name that the sheet does not have.
- Do not explain what the notes of a release mean. Say what they say.
- Never expand a short form that the sheet does not expand. Set a format's name in code instead.
- Say which facts rest on two records and which on one.
- Link the product's page as `../../product/<id>/`.
- An open story is not written. Its need is met in the record: for a release, in the product's update channel.
- Commit the issue with its sheet. The sheet is what the issue is held against later.

## A product's page, kept true of its build

A product's page says in its front matter what it was written about:

```toml
describes = { version = "0.2.0", build = "5c3a3967ab87", source = "closure@1a2b3c4" }
```

`version` is the version of the product. `build` is the start of the SHA-256 of the installer. `source` is the repository and the commit the page was read against.
The site holds this against the file it offers. A page that describes another version says so to its reader, in one sentence, until the page is revised.

```bash
python offer.py FOLDER --send           # a new build: its file and its manifest, checked and sent
python newsletter.py gather
python newsletter.py pages              # each page: current, behind, undeclared, or with no build
python newsletter.py brief page/<id>    # the sheet of the build, and a copy of the page as it is
# an agent revises stories/products/chapters/NN-<id>.md and sets its describes line
python newsletter.py check page/<id>
python story.py check products
```

- **A build is offered with its manifest.** `offer.py` refuses a build whose manifest and file disagree in name, version, size or hash. It says when the manifest lacks the day or the notes, because then the story stays open.
- **A page is revised from a whole record.** `brief page/<id>` refuses while the release story of the build offered is open. The same profile that makes a story makes a page due.
- **A number rests on something.** `check page/<id>` holds every number of the page against four places. They are the text files of the source at the commit named, the sheet of the build, the page's own front matter, and the page as it was before the revision. A number in none of them is a problem.
- **The prose is an edit.** martial then reads the page as an edit of the copy, so a new number, a new citation or a stronger claim is reported.
- **A page that does not say what it describes is `undeclared`.** Read it against the build first, then set the line. Do not set it unread.
- The sheet and the copy are kept under `.state/`, outside the repository: the sheet can hold the subjects of commits of a private repository.
- The checks read the checkout of the source on this machine. tracker's federation names it, or a folder of the repository's name under the documents folder.
- A page gains a new section only for what the build does. A plan, or a commit that the build offered does not carry, is not on the page.

## An issue

`issues/<slug>.md` has front matter in TOML between `+++` lines: `title`, `date`, `dek`, `profile`, `story` and `corpus`.
The body is written in the dialect of the books (`book.py`). `issues/<slug>.facts.md` is its sheet.

## A profile

`profiles/<id>.toml` names the slots of one kind of story.
`key` lists the slots that say which story a record belongs to.
A slot has an `id`, and may have `required`, `witnesses`, `kind` and `label`.
A new profile also needs a function in `newsletter.py` that gathers its records, entered in `GATHERERS`.

## The two programs beside it

Both joins are file formats, and neither program is imported.

- **hinde.** The handle of a unit follows contract K15. `fixtures/hinde-handle-vectors.json` is a copy of hinde's vectors, taken at commit `5ddcb1a`. `python newsletter.py vectors` checks the rule against them.
- **conspirator.** It is found through `CONSPIRATOR_DIR`, or as the repository that tracker's federation calls conspirator. It is run with `--no-llm` and `--no-deposit`, so it asks no model and writes nothing to its record. Without it, `stories` says "not connected" and the readings are still written.

Three things this use met and did not change:

- conspirator has no required slot. The profile here holds that.
- `ask --json` gives the verdict and the witnesses of an asked slot and not its value. The values are taken from `profile --json`.
- hinde's reader of profiles (contract K16) fills a frame from one sentence. The records read here are files of fields, so their frames are written directly.
