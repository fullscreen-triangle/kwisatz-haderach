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
