# Stories: books on groupbench.com

Each directory here is one book, served at `/story/<id>/` and rebuilt every hour on server-2.

```
stories/<id>/
  story.toml        title, lede, timeline lanes and markers, the parts (with their repositories),
                    the results table and the open questions
  chapters/NN-slug.md   one chapter each, in reading order (NN = 00, 01, …)
  data/             CSV tables for the interactive figures (served as JSON rows)
  media/            small images and video the chapters show
```

Check a book while writing it (renders every chapter offline, checks every figure's data and
columns, and runs every chart spec through spectacular's own validator):

    python story.py check <id>

It must print `clean` before a chapter is committed. `book.py`'s docstring is the full syntax.

Then review the prose with martial (profile `general`, 35-word sentence cap). Keep a copy of the
chapters before editing and pass it with `--against` to catch new numbers, citations or stronger
claims:

    python story.py martial <id> [NN-slug …] [--against <copy dir>]

The command blanks the front matter and points `.html` links at their source chapters, so
the report holds only real problems. Fix the `[agent]` problems. Never invent a number or
an expansion to clear one. Leave the `[author]` problems for the author.

## Voice

A science magazine's long-form feature (Quanta, Scientific American), not a diary:

- **Impersonal.** No "I", "we", "my". The work is the subject: "The model treats each leg as…",
  "The first version of the framework assumed…". The author appears in the third person, rarely,
  where a human decision matters ("The sprinter behind the programme ran with five devices…").
- **Explain the theory properly.** Each tool gets its ideas, its equations (LaTeX, `$…$` and
  `$$…$$`), what was computed from what, and why. Write for an educated reader who will follow a
  derivation if it is motivated; give the specialist the exact model in an `aside` or a note.
- **Attribute claims to the work.** "The derivation gives 9.56 s", "the framework proposes", not
  "Bolt's true time was 9.56 s". Where a repository's early aims were later dropped or turned out
  wrong, say so plainly and without apology; that is part of the record.
- **Cite the record.** Footnotes (`[^n]`) name the repository file, manuscript or commit a claim
  comes from. Numbers come from the repositories, never from memory.
- **Show, then tell.** Every chapter carries interactive figures: a reader should be able to brush
  a speed histogram and see where on the track those strides were. Each figure's caption says what
  to try.

## Figures

- Data files are CSV in `data/`. Each name starts with the `NN-` of the chapter that introduced
  it, followed by what it holds. Keep each under about 2 MB (downsample long series). Numeric codes that are categories are declared
  `nominal` in the spec's `fields`.
- A file can instead be read from a **public** repository at build time (`data = [...]` in the
  front matter), so the figure follows the repository as it changes.
- Charts are spectacular specs: `scatter`, `histogram`, `bars`, `density`, `scatter3d`, `strip`,
  `matrix`, `interval`, `layers`, `arc`, `sankey`, `network3d`. Several views over one table brush
  each other; that is the point of them.
- GPS tracks: never publish a start or finish near a residence; crop to the track or the route.
- Video: the author's own renders, overlays and animations only. Broadcast footage belongs to
  its rights holders and is not embedded. Large video is read from a public repository
  (`assets = [...]`), not committed here.
- Private repositories are described, not published: their code and data stay out of this
  directory. Figures for that work are computed from first principles (the physics is public).
