//! The tables of a text, as they stand in it.
//!
//! A table is read with what the text says of it: its caption, the heading it stands
//! under, its label, and the sentences elsewhere that refer to it. Markdown, LaTeX, CSV,
//! TSV and HTML are read. A LaTeX file is read with the files it brings in, and a macro
//! the text defines is replaced by what it stands for, so that a table whose numbers are
//! printed through macros is read with its numbers.

use std::collections::{BTreeSet, HashMap};
use std::path::Path;

use serde_json::Value;

use super::chars::{ch, chars, find, find_in, is_alpha, is_digit, is_space, lstrip, rfind_in, sl, squeeze, starts, strip, strip_c, text};
use super::FORMATS;

const ABBREVIATIONS: &[&str] =
    &["fig", "figs", "eq", "eqs", "tab", "sec", "ref", "refs", "e.g", "i.e", "cf", "vs", "al", "no", "approx", "ca", "resp"];
const TABULAR: &[&str] = &["tabular", "tabularx", "longtable", "array", "tabu", "supertabular", "tabulary", "xtabular"];
const WIDTH_FIRST: &[&str] = &["tabularx", "tabulary", "tabular*"];
const RULES: &[&str] = &[
    "toprule",
    "midrule",
    "bottomrule",
    "hline",
    "addlinespace",
    "cmidrule",
    "cline",
    "endhead",
    "endfirsthead",
    "endfoot",
    "endlastfoot",
    "rowcolor",
    "noalign",
];
#[rustfmt::skip]
const SYMBOLS: &[(&str, &str)] = &[
    ("pm", "\u{b1}"), ("times", "\u{d7}"), ("geq", "\u{2265}"), ("ge", "\u{2265}"), ("leq", "\u{2264}"), ("le", "\u{2264}"),
    ("textgreater", ">"), ("textless", "<"), ("approx", "~"), ("sim", "~"), ("textquotesingle", "'"), ("ldots", "\u{2026}"),
    ("dots", "\u{2026}"), ("circ", "\u{b0}"), ("textdegree", "\u{b0}"), ("textasciitilde", "~"), ("textpm", "\u{b1}"),
    ("textendash", "\u{2013}"), ("textemdash", "\u{2014}"), ("alpha", "\u{3b1}"), ("beta", "\u{3b2}"), ("gamma", "\u{3b3}"),
    ("delta", "\u{3b4}"), ("epsilon", "\u{3b5}"), ("theta", "\u{3b8}"), ("kappa", "\u{3ba}"), ("lambda", "\u{3bb}"),
    ("mu", "\u{3bc}"), ("pi", "\u{3c0}"), ("rho", "\u{3c1}"), ("sigma", "\u{3c3}"), ("tau", "\u{3c4}"), ("phi", "\u{3c6}"),
    ("chi", "\u{3c7}"), ("omega", "\u{3c9}"), ("Delta", "\u{394}"), ("Sigma", "\u{3a3}"), ("Omega", "\u{3a9}"), ("cos", "cos"),
    ("sin", "sin"), ("tan", "tan"), ("log", "log"), ("ln", "ln"), ("exp", "exp"), ("max", "max"), ("min", "min"),
];
const ACCENTS: &[char] = &['"', '\'', '`', '^', '~', '=', '.'];
const DROPPED: &str = "centering small footnotesize scriptsize normalsize large Large bfseries itshape hline toprule midrule \
    bottomrule addlinespace noindent raggedright arraybackslash quad qquad par newline strut displaystyle textstyle left right \
    protect relax";
const DROPPED_WITH_ARGUMENT: &str = "label cite citep citet citealp citeauthor citeyear ref cref Cref autoref eqref pageref footnote \
    index vspace hspace includegraphics input include caption";
#[rustfmt::skip]
const ENTITIES: &[(&str, &str)] = &[
    ("amp", "&"), ("lt", "<"), ("gt", ">"), ("nbsp", " "), ("plusmn", "\u{b1}"), ("ndash", "\u{2013}"), ("mdash", "\u{2014}"),
    ("quot", "\""), ("apos", "'"), ("times", "\u{d7}"), ("deg", "\u{b0}"), ("le", "\u{2264}"), ("ge", "\u{2265}"), ("minus", "-"),
    ("micro", "\u{b5}"), ("hellip", "\u{2026}"), ("euro", "\u{20ac}"), ("pound", "\u{a3}"),
];

/// How many columns one cell may be laid over. The reference has no such bound and fails
/// for want of memory beyond it.
const WIDEST: usize = 10_000;

/// A sentence of the text that is about a table: one of its caption, or one that refers to it.
#[derive(Clone, Debug, PartialEq)]
pub struct Mention {
    pub text: String,
    /// Where the sentence stands, as `file:line`.
    pub at: String,
    /// `caption` or `text`.
    pub source: String,
}

/// One table as it stands in a text, before its cells are read as anything.
#[derive(Clone, Debug, Default, PartialEq)]
pub struct Raw {
    /// The names of the columns.
    pub header: Vec<String>,
    /// The cells, one list for each row, as wide as the header.
    pub rows: Vec<Vec<String>>,
    /// Where the table begins, as `file:line`.
    pub at: String,
    /// The caption, or an empty text.
    pub caption: String,
    /// The heading the table stands under, or an empty text.
    pub heading: String,
    /// What the text calls the table when it refers to it.
    pub label: String,
    /// The sentences that are about the table.
    pub mentions: Vec<Mention>,
    /// What was left out in reading, each in a sentence.
    pub notes: Vec<String>,
}

fn listed(list: &str, word: &str) -> bool {
    list.split_ascii_whitespace().any(|w| w == word)
}

/// The format a file's name says it has. A name that says nothing is read as Markdown.
pub fn format_of(name: &str) -> &'static str {
    let name = name.to_lowercase();
    if name.ends_with(".spec.json") {
        return "spec";
    }
    const ENDINGS: &[(&str, &str)] = &[
        (".md", "md"),
        (".markdown", "md"),
        (".tex", "tex"),
        (".ltx", "tex"),
        (".csv", "csv"),
        (".tsv", "tsv"),
        (".tab", "tsv"),
        (".html", "html"),
        (".htm", "html"),
        (".json", "json"),
    ];
    ENDINGS.iter().find(|(ending, _)| name.ends_with(ending)).map_or("md", |(_, fmt)| fmt)
}

fn square(rows: Vec<Vec<String>>, width: usize) -> Vec<Vec<String>> {
    rows.into_iter()
        .map(|mut row| {
            row.resize(width, String::new());
            row
        })
        .collect()
}

/// Cuts a paragraph into sentences, each with the place of its first character in the
/// paragraph, counted in characters.
pub fn sentences(paragraph: &str) -> Vec<(usize, String)> {
    cut(&chars(paragraph))
}

fn cut(t: &[char]) -> Vec<(usize, String)> {
    fn keep(out: &mut Vec<(usize, String)>, t: &[char], a: usize, b: usize) {
        let piece = &t[a..b];
        let said = strip_c(piece);
        if !said.is_empty() {
            out.push((a + piece.iter().take_while(|c| is_space(**c)).count(), text(said)));
        }
    }
    let n = t.len();
    let mut out = vec![];
    let (mut start, mut i) = (0, 0);
    while i < n {
        if matches!(t[i], '.' | '!' | '?') && (i + 1 == n || is_space(t[i + 1])) {
            let mut j = i + 1;
            while j < n && is_space(t[j]) {
                j += 1;
            }
            let mut k = i;
            while k > start && (t[k - 1].is_alphanumeric() || t[k - 1] == '.') {
                k -= 1;
            }
            let before = text(&t[k..i]).to_lowercase();
            let opens = ch(t, j).is_some_and(|c| c.is_uppercase() || is_digit(c) || matches!(c, '\\' | '[' | '(' | '*' | '`'));
            if j == n || (!ABBREVIATIONS.contains(&before.as_str()) && opens) {
                keep(&mut out, t, start, i + 1);
                start = j;
            }
            i = j;
            continue;
        }
        i += 1;
    }
    keep(&mut out, t, start, n);
    out
}

/// `Table N` when a caption begins so.
fn table_label(caption: &str) -> String {
    if !caption.to_lowercase().starts_with("table") {
        return String::new();
    }
    let rest: String = caption.chars().skip(5).collect();
    let token: String = lstrip(&rest).chars().take_while(|&c| c.is_alphanumeric() || c == '-').collect();
    if !token.is_empty() && token.chars().any(is_digit) {
        format!("Table {token}")
    } else {
        String::new()
    }
}

/// Says whether a sentence names a table by its label, as a whole word.
fn names(said: &str, label: &str) -> bool {
    let s = chars(said);
    let width = label.chars().count();
    let mut at = find(&s, label, 0);
    while let Some(a) = at {
        if !ch(&s, a + width).is_some_and(|c| c.is_alphanumeric() || c == '-') {
            return true;
        }
        at = find(&s, label, a + 1);
    }
    false
}

// ── Markdown ───────────────────────────────────────────────────────────────────────────

/// A cell or a sentence of Markdown as the words a reader sees.
pub fn clean_md(cell: &str) -> String {
    let s = chars(cell);
    let n = s.len();
    let mut out = String::new();
    let mut i = 0;
    while i < n {
        let c = s[i];
        let next = ch(&s, i + 1);
        if c == '<' && next.is_some_and(|x| is_alpha(x) || x == '/') {
            if let Some(end) = find(&s, ">", i) {
                out.push(' ');
                i = end + 1;
                continue;
            }
        }
        if c == '\\' && matches!(next, Some('|' | '*' | '_' | '`' | '\\')) {
            out.push(s[i + 1]);
            i += 2;
            continue;
        }
        if c == '!' && next == Some('[') {
            i += 1;
            continue;
        }
        if c == '[' {
            if let Some(close) = find(&s, "](", i) {
                if let Some(end) = find(&s, ")", close) {
                    if !sl(&s, i + 1, close).contains(&'[') {
                        out.extend(sl(&s, i + 1, close));
                        i = end + 1;
                        continue;
                    }
                }
            }
        }
        if c == '`' || c == '$' {
            i += 1;
            continue;
        }
        if (c == '*' || c == '_')
            && (next == Some(c) || i == 0 || i + 1 == n || !(s[i - 1].is_alphanumeric() && s[i + 1].is_alphanumeric()))
        {
            i += 1;
            continue;
        }
        out.push(c);
        i += 1;
    }
    squeeze(&out)
}

fn split_row(line: &str) -> Vec<String> {
    let all = chars(strip(line));
    let mut s = &all[..];
    if s.first() == Some(&'|') {
        s = &s[1..];
    }
    if s.last() == Some(&'|') && !(s.len() >= 2 && s[s.len() - 2] == '\\') {
        s = &s[..s.len() - 1];
    }
    let mut cells = vec![];
    let mut cur = String::new();
    let mut code = false;
    let mut i = 0;
    while i < s.len() {
        let c = s[i];
        if c == '\\' && ch(s, i + 1) == Some('|') {
            cur.push_str("\\|");
            i += 2;
            continue;
        }
        if c == '`' {
            code = !code;
        }
        if c == '|' && !code {
            cells.push(std::mem::take(&mut cur));
        } else {
            cur.push(c);
        }
        i += 1;
    }
    cells.push(cur);
    cells
}

fn is_row(line: &str) -> bool {
    !strip(line).is_empty() && line.contains('|')
}

fn is_rule(line: &str) -> bool {
    if !line.contains('-') || !line.contains('|') {
        return false;
    }
    split_row(line).iter().all(|cell| {
        let c = strip(cell).trim_matches(':');
        !c.is_empty() && c.chars().all(|x| x == '-')
    })
}

/// Reads the pipe tables of a Markdown text.
pub fn read_md(source: &str, name: &str) -> Vec<Raw> {
    let source = source.replace("\r\n", "\n").replace('\r', "\n");
    let lines: Vec<&str> = source.split('\n').collect();
    let count = lines.len();
    let mut fenced = vec![false; count];
    let mut inside = false;
    for (n, line) in lines.iter().enumerate() {
        let mark = lstrip(line).starts_with("```") || lstrip(line).starts_with("~~~");
        fenced[n] = inside || mark;
        if mark {
            inside = !inside;
        }
    }
    let mut tables: Vec<(usize, usize)> = vec![]; // first line, line after the last
    let mut n = 0;
    while n + 1 < count {
        if !fenced[n] && is_row(lines[n]) && is_rule(lines[n + 1]) && !is_rule(lines[n]) {
            let mut end = n + 2;
            while end < count && is_row(lines[end]) {
                end += 1;
            }
            tables.push((n, end));
            n = end;
        } else {
            n += 1;
        }
    }
    let mut in_table = vec![false; count];
    for &(first, last) in &tables {
        for flag in &mut in_table[first..last] {
            *flag = true;
        }
    }

    let heading = |n: usize| -> String {
        let s = chars(lstrip(lines[n]));
        let level = s.iter().take_while(|&&c| c == '#').count();
        if (1..=6).contains(&level) && ch(&s, level) == Some(' ') {
            clean_md(strip(&text(&s[level..])).trim_end_matches('#'))
        } else {
            String::new()
        }
    };
    let plain = |n: usize| -> bool { n < count && !strip(lines[n]).is_empty() && !fenced[n] && !in_table[n] && heading(n).is_empty() };

    // paragraphs: runs of plain lines
    let mut paragraphs: Vec<(usize, usize)> = vec![];
    let mut n = 0;
    while n < count {
        if plain(n) {
            let mut end = n;
            while plain(end) {
                end += 1;
            }
            paragraphs.push((n, end));
            n = end;
        } else {
            n += 1;
        }
    }

    let mut out = vec![];
    for &(first, last) in &tables {
        let header: Vec<String> = split_row(lines[first]).iter().map(|c| clean_md(c)).collect();
        let rows = (first + 2..last).map(|n| split_row(lines[n]).iter().map(|c| clean_md(c)).collect()).collect();
        let mut raw = Raw { rows: square(rows, header.len()), header, at: format!("{name}:{}", first + 1), ..Raw::default() };
        for n in (0..first).rev() {
            if !heading(n).is_empty() && !fenced[n] {
                raw.heading = heading(n);
                break;
            }
        }
        let above = if first >= 1 && strip(lines[first - 1]).is_empty() { first as isize - 2 } else { first as isize - 1 };
        let below = if last < count && strip(lines[last]).is_empty() { last + 1 } else { last };
        let mut captioned: Option<(usize, usize)> = None;
        for &(a, b) in &paragraphs {
            if b as isize - 1 == above || a == below {
                let words = clean_md(&lines[a..b].join(" "));
                if words.to_lowercase().starts_with("table") {
                    raw.caption = words;
                    captioned = Some((a, b));
                    break;
                }
            }
        }
        raw.label = table_label(&raw.caption);
        if let Some((a, _)) = captioned {
            for (_, sentence) in sentences(&raw.caption) {
                raw.mentions.push(Mention { text: sentence, at: format!("{name}:{}", a + 1), source: "caption".into() });
            }
        }
        if !raw.label.is_empty() {
            for &(a, b) in &paragraphs {
                if Some((a, b)) == captioned {
                    continue;
                }
                let paragraph = chars(&lines[a..b].join("\n"));
                for (at, sentence) in cut(&paragraph) {
                    let said = clean_md(&sentence.replace('\n', " "));
                    if names(&said, &raw.label) {
                        let line = a + 1 + paragraph[..at].iter().filter(|&&c| c == '\n').count();
                        raw.mentions.push(Mention { text: said, at: format!("{name}:{line}"), source: "text".into() });
                    }
                }
            }
        }
        out.push(raw);
    }
    out
}

// ── LaTeX ──────────────────────────────────────────────────────────────────────────────

fn uncomment(line: &[char]) -> &[char] {
    let mut i = 0;
    while i < line.len() {
        if line[i] == '\\' {
            i += 2;
            continue;
        }
        if line[i] == '%' {
            return &line[..i];
        }
        i += 1;
    }
    line
}

/// Where the group that opens at `i` closes.
fn group(s: &[char], mut i: usize, opening: char, closing: char) -> Option<usize> {
    let mut depth = 0i64;
    while i < s.len() {
        if s[i] == '\\' {
            i += 2;
            continue;
        }
        if s[i] == opening {
            depth += 1;
        } else if s[i] == closing {
            depth -= 1;
            if depth == 0 {
                return Some(i);
            }
        }
        i += 1;
    }
    None
}

/// The name of the command whose backslash is at `i`: its letters.
fn command(s: &[char], i: usize) -> &[char] {
    let mut j = i + 1;
    while j < s.len() && is_alpha(s[j]) {
        j += 1;
    }
    sl(s, i + 1, j)
}

/// One line of a LaTeX text laid out with the files it brings in.
struct Line {
    file: String,
    number: usize,
    text: Vec<char>,
}

/// Lays a LaTeX text out in lines, with the files it brings in at the places they are brought in.
fn expand(
    source: &str,
    name: &str,
    base: Option<&Path>,
    depth: usize,
    seen: &mut Vec<String>,
    out: &mut Vec<Line>,
    notes: &mut Vec<String>,
) -> Result<(), String> {
    let source = source.replace("\r\n", "\n").replace('\r', "\n");
    for (k, line) in source.split('\n').enumerate() {
        let number = k + 1;
        let line = chars(line);
        let mut rest: Vec<char> = uncomment(&line).to_vec();
        loop {
            let mut at: Option<usize> = None;
            for brings in ["\\input{", "\\include{"] {
                if let Some(found) = find(&rest, brings, 0) {
                    if at.is_none_or(|a| found < a) {
                        at = Some(found);
                    }
                }
            }
            let Some(at) = at else { break };
            let Some(close) = find(&rest, "}", at) else { break };
            if !strip_c(&rest[..at]).is_empty() {
                out.push(Line { file: name.to_string(), number, text: rest[..at].to_vec() });
            }
            let opened = find(&rest, "{", at).unwrap_or(at);
            let wanted = strip(&text(sl(&rest, opened + 1, close))).to_string();
            rest = rest[close + 1..].to_vec();
            let Some(base) = base.filter(|_| depth < 8 && seen.len() < 400) else {
                notes.push(format!("{wanted} is brought in by the text and was not read."));
                continue;
            };
            let mut path = base.join(&wanted);
            if !path.is_file() {
                path = base.join(format!("{wanted}.tex"));
            }
            let found = path.is_file();
            let shown = if found {
                let inside = path.strip_prefix(base).map_err(|_| format!("{} is not in {}", path.display(), base.display()))?;
                inside.components().map(|part| part.as_os_str().to_string_lossy().into_owned()).collect::<Vec<_>>().join("/")
            } else {
                wanted.clone()
            };
            if !found || seen.contains(&shown) {
                if !seen.contains(&shown) {
                    notes.push(format!("{wanted} is brought in by the text and was not found."));
                }
                continue;
            }
            seen.push(shown.clone());
            let bytes = std::fs::read(&path).map_err(|e| format!("cannot read {}: {e}", path.display()))?;
            expand(&String::from_utf8_lossy(&bytes), &shown, Some(base), depth + 1, seen, out, notes)?;
        }
        out.push(Line { file: name.to_string(), number, text: rest });
    }
    Ok(())
}

/// The macros a text defines that take no argument, each with what it stands for.
fn macros(s: &[char]) -> HashMap<String, String> {
    let mut found = HashMap::new();
    let mut at = find(s, "\\", 0);
    while let Some(i) = at {
        let defines = text(command(s, i));
        let mut j = i + 1 + defines.chars().count();
        if matches!(defines.as_str(), "newcommand" | "renewcommand" | "providecommand" | "def") {
            if ch(s, j) == Some('*') {
                j += 1;
            }
            while ch(s, j) == Some(' ') {
                j += 1;
            }
            let braced = ch(s, j) == Some('{');
            if braced {
                j += 1;
            }
            if ch(s, j) == Some('\\') {
                let name = command(s, j);
                j += 1 + name.len();
                if braced && ch(s, j) == Some('}') {
                    j += 1;
                }
                while ch(s, j) == Some(' ') {
                    j += 1;
                }
                if !name.is_empty() && ch(s, j) == Some('{') {
                    if let Some(end) = group(s, j, '{', '}') {
                        found.insert(text(name), text(&s[j + 1..end]));
                    }
                }
            }
        }
        at = find(s, "\\", j.max(i + 1));
    }
    found
}

fn substitute(mut s: Vec<char>, macros: &HashMap<String, String>) -> Vec<char> {
    for _ in 0..6 {
        let mut out: Vec<char> = Vec::with_capacity(s.len());
        let mut changed = false;
        let mut i = 0;
        while i < s.len() {
            if s[i] == '\\' {
                let name = command(&s, i);
                if let Some(stands_for) = macros.get(&text(name)).filter(|_| !name.is_empty()) {
                    out.extend(stands_for.chars());
                    i += 1 + name.len();
                    if sl(&s, i, i + 2) == ['{', '}'] {
                        i += 2;
                    }
                    changed = true;
                    continue;
                }
                let step = 1 + name.len().max(1);
                out.extend(sl(&s, i, i + step));
                i += step;
                continue;
            }
            out.push(s[i]);
            i += 1;
        }
        s = out;
        if !changed {
            break;
        }
    }
    s
}

/// What stands for an escaped character, or `None` when the character stands for itself.
fn escaped(c: char) -> Option<&'static str> {
    Some(match c {
        ',' | ';' | ':' | ' ' | '\\' => " ",
        '!' | '$' | '{' | '}' => "",
        '%' => "%",
        '&' => "&",
        '_' => "_",
        '#' => "#",
        _ => return None,
    })
}

/// A cell or a sentence of LaTeX as the words a reader sees. A macro that is not known
/// stays as written.
pub fn clean_tex(written: &str, macros: &HashMap<String, String>) -> String {
    let s = substitute(chars(written), macros);
    let n = s.len();
    let mut out = String::new();
    let mut i = 0;
    while i < n {
        let c = s[i];
        if c == '\\' {
            let name = text(command(&s, i));
            if name.is_empty() {
                // an accent keeps its letter: H\"uckel is read as Huckel
                let marked = ch(&s, i + 1);
                if marked.is_some_and(|a| ACCENTS.contains(&a)) && ch(&s, i + 2).is_some_and(|b| is_alpha(b) || b == '{') {
                    i += 2;
                    continue;
                }
                if let Some(a) = marked {
                    match escaped(a) {
                        Some(stands_for) => out.push_str(stands_for),
                        None => out.push(a),
                    }
                }
                i += 2;
                continue;
            }
            i += 1 + name.chars().count();
            if ch(&s, i) == Some('*') {
                i += 1;
            }
            if let Some((_, symbol)) = SYMBOLS.iter().find(|(known, _)| *known == name) {
                out.push_str(symbol);
            } else if listed(DROPPED_WITH_ARGUMENT, &name) {
                while ch(&s, i) == Some('[') {
                    i = group(&s, i, '[', ']').map_or(n, |end| end + 1);
                }
                if ch(&s, i) == Some('{') {
                    i = group(&s, i, '{', '}').map_or(n, |end| end + 1);
                }
            } else if listed(DROPPED, &name) {
            } else if ch(&s, i) != Some('{') {
                out.push('\\');
                out.push_str(&name);
            }
            continue;
        }
        if c == '~' {
            out.push(' ');
        } else if c == '-' && sl(&s, i, i + 3) == ['-', '-', '-'] {
            out.push('\u{2014}');
            i += 2;
        } else if c == '-' && sl(&s, i, i + 2) == ['-', '-'] {
            out.push('\u{2013}');
            i += 1;
        } else if !matches!(c, '$' | '{' | '}') {
            out.push(c);
        }
        i += 1;
    }
    let mut out = squeeze(&out.replace("^\u{b0}", "\u{b0}").replace("()", ""));
    for mark in [".", ",", ";", ":"] {
        out = out.replace(&format!(" {mark}"), mark);
    }
    out
}

fn cut_rows(body: &[char]) -> Vec<Vec<char>> {
    let mut rows = vec![];
    let mut cur: Vec<char> = vec![];
    let mut depth = 0i64;
    let mut i = 0;
    while i < body.len() {
        let c = body[i];
        if c == '\\' && ch(body, i + 1) == Some('\\') && depth == 0 {
            rows.push(std::mem::take(&mut cur));
            i += 2;
            if ch(body, i) == Some('*') {
                i += 1;
            }
            if ch(body, i) == Some('[') {
                if let Some(end) = group(body, i, '[', ']') {
                    i = end + 1;
                }
            }
            continue;
        }
        if c == '\\' {
            cur.extend(sl(body, i, i + 2));
            i += 2;
            continue;
        }
        if c == '{' {
            depth += 1;
        } else if c == '}' {
            depth -= 1;
        }
        cur.push(c);
        i += 1;
    }
    rows.push(cur);
    rows
}

fn unruled(row: &[char]) -> Vec<char> {
    let mut out = vec![];
    let mut i = 0;
    while i < row.len() {
        if row[i] == '\\' {
            let name = command(row, i);
            if RULES.contains(&text(name).as_str()) {
                i += 1 + name.len();
                while let Some(opening @ ('[' | '(' | '{')) = ch(row, i) {
                    let closing = match opening {
                        '[' => ']',
                        '(' => ')',
                        _ => '}',
                    };
                    i = group(row, i, opening, closing).map_or(row.len(), |end| end + 1);
                }
                continue;
            }
            let step = 1 + name.len().max(1);
            out.extend(sl(row, i, i + step));
            i += step;
            continue;
        }
        out.push(row[i]);
        i += 1;
    }
    out
}

/// How many columns a `\multicolumn` says it is laid over.
fn width(part: &[char]) -> usize {
    let digits = text(strip_c(part));
    if !digits.is_empty() && digits.chars().all(|c| c.is_ascii_digit()) {
        digits.parse::<usize>().unwrap_or(WIDEST).min(WIDEST)
    } else {
        1
    }
}

/// Cuts a row at its `&`. Also says whether the row is one cell laid over several columns.
fn cut_cells(row: &[char]) -> (Vec<Vec<char>>, bool) {
    let mut cells: Vec<Vec<char>> = vec![];
    let mut cur: Vec<char> = vec![];
    let mut depth = 0i64;
    let mut i = 0;
    while i < row.len() {
        let c = row[i];
        if c == '\\' {
            cur.extend(sl(row, i, i + 2));
            i += 2;
            continue;
        }
        if c == '{' {
            depth += 1;
        } else if c == '}' {
            depth -= 1;
        }
        if c == '&' && depth == 0 {
            cells.push(std::mem::take(&mut cur));
        } else {
            cur.push(c);
        }
        i += 1;
    }
    cells.push(cur);
    let mut out: Vec<Vec<char>> = vec![];
    let mut spanning = false;
    for cell in &cells {
        let s = strip_c(cell);
        let mut laid = false;
        for over in ["\\multicolumn", "\\multirow"] {
            if !starts(s, over, 0) {
                continue;
            }
            let mut at = over.chars().count();
            let mut parts: Vec<&[char]> = vec![];
            for _ in 0..3 {
                while matches!(ch(s, at), Some(' ' | '*')) {
                    at += 1;
                }
                while ch(s, at) == Some('[') {
                    at = group(s, at, '[', ']').map_or(s.len(), |end| end + 1);
                }
                let end = if ch(s, at) == Some('{') { group(s, at, '{', '}') } else { None };
                let Some(end) = end else { break };
                parts.push(&s[at + 1..end]);
                at = end + 1;
            }
            if parts.len() == 3 {
                let wide = if over == "\\multicolumn" { width(parts[0]) } else { 1 };
                let mut held = parts[2].to_vec();
                held.extend(sl(s, at, s.len()));
                out.push(held);
                out.extend((1..wide).map(|_| vec![]));
                spanning = spanning || (wide >= 2 && cells.len() == 1);
                laid = true;
                break;
            }
        }
        if !laid {
            out.push(cell.clone());
        }
    }
    (out, spanning)
}

/// Says whether a sentence of LaTeX refers to a label, by a `ref` command or one of its kin.
fn refers(sentence: &str, label: &str) -> bool {
    let s = chars(sentence);
    let mut at = find(&s, "ref{", 0);
    while let Some(a) = at {
        if let Some(close) = find(&s, "}", a) {
            if text(sl(&s, a + 4, close)).split(',').any(|part| strip(part) == label) {
                return true;
            }
        }
        at = find(&s, "ref{", a + 1);
    }
    false
}

/// Reads the tables of a LaTeX text, in the order they stand in it.
///
/// `name` is what the file is called in a place such as `paper.tex:12`. `base` is the
/// folder the files it brings in are looked for in, or `None` to bring none in.
pub fn read_tex(source: &str, name: &str, base: Option<&Path>) -> Result<Vec<Raw>, String> {
    let mut laid: Vec<Line> = vec![];
    let mut notes: Vec<String> = vec![];
    expand(source, name, base, 0, &mut vec![name.to_string()], &mut laid, &mut notes)?;
    let mut full: Vec<char> = vec![];
    let mut starts_at: Vec<usize> = vec![];
    for (k, line) in laid.iter().enumerate() {
        if k > 0 {
            full.push('\n');
        }
        starts_at.push(full.len());
        full.extend(&line.text);
    }
    let place = |offset: usize| -> String {
        let (mut lo, mut hi) = (0, starts_at.len() - 1);
        while lo < hi {
            let middle = (lo + hi).div_ceil(2);
            if starts_at[middle] <= offset {
                lo = middle;
            } else {
                hi = middle - 1;
            }
        }
        format!("{}:{}", laid[lo].file, laid[lo].number)
    };
    let macros = macros(&full);

    // the floats that hold a table, each with its caption and its label
    let mut floats: Vec<(usize, usize, String, String)> = vec![];
    let mut at = find(&full, "\\begin{table", 0);
    while let Some(a) = at {
        let bounds = find(&full, "}", a).and_then(|close| {
            let env = text(sl(&full, a + 7, close));
            if env.trim_end_matches('*') != "table" {
                return None;
            }
            find(&full, &format!("\\end{{{env}}}"), close).map(|end| (close, end))
        });
        let Some((close, end)) = bounds else {
            at = find(&full, "\\begin{table", a + 1);
            continue;
        };
        let inner = &full[close + 1..end];
        let (mut caption, mut label) = (String::new(), String::new());
        if let Some(c) = find(inner, "\\caption", 0) {
            let mut j = c + "\\caption".len();
            if ch(inner, j) == Some('*') {
                j += 1;
            }
            if ch(inner, j) == Some('[') {
                j = group(inner, j, '[', ']').map_or(0, |e| e + 1);
            }
            if ch(inner, j) == Some('{') {
                if let Some(e) = group(inner, j, '{', '}') {
                    caption = text(&inner[j + 1..e]);
                }
            }
        }
        if let Some(lab) = find(inner, "\\label{", 0) {
            let close = find(inner, "}", lab).unwrap_or(inner.len().saturating_sub(1));
            label = strip(&text(sl(inner, lab + 7, close))).to_string();
        }
        floats.push((a, end, caption, label));
        at = find(&full, "\\begin{table", end);
    }

    // the text outside the floats, where sentences refer to a table by its label
    let mut prose = full.clone();
    for &(first, last, _, _) in &floats {
        for c in &mut prose[first..last] {
            if *c != '\n' {
                *c = ' ';
            }
        }
    }
    // and inside the document: what stands before it defines and sets up, and says nothing of a table
    let whole = prose.len() as isize;
    let (begins, ends) = (pfind(&full, "\\begin{document}", 0, whole), pfind(&full, "\\end{document}", 0, whole));
    let before = if begins >= 0 { begins as usize + "\\begin{document}".chars().count() } else { 0 };
    let after = if ends >= 0 { ends as usize } else { prose.len() };
    for k in (0..before.min(prose.len())).chain(after..prose.len()) {
        if prose[k] != '\n' {
            prose[k] = ' ';
        }
    }
    let mut paragraphs: Vec<(usize, &[char])> = vec![];
    let (mut begun, mut i) = (0, 0);
    loop {
        let ends = i + 1 < prose.len() && prose[i] == '\n' && prose[i + 1] == '\n';
        if ends || i + 1 >= prose.len() {
            let block = if ends { &prose[begun..i] } else { &prose[begun..] };
            if !strip_c(block).is_empty() {
                paragraphs.push((begun, block));
            }
            if !ends {
                break;
            }
            i += 2;
            begun = i;
        } else {
            i += 1;
        }
    }

    let mut out = vec![];
    let mut at = find(&full, "\\begin{", 0);
    while let Some(a) = at {
        let close = find(&full, "}", a);
        let env = close.map_or(String::new(), |c| text(sl(&full, a + 7, c)));
        let (Some(close), true) = (close, TABULAR.contains(&env.trim_end_matches('*'))) else {
            at = find(&full, "\\begin{", a + 1);
            continue;
        };
        let Some(end) = find(&full, &format!("\\end{{{env}}}"), close) else { break };
        let mut j = close + 1;
        let order: &[char] = if WIDTH_FIRST.contains(&env.as_str()) { &['{', '[', '{'] } else { &['[', '{'] };
        for &opening in order {
            while matches!(ch(&full, j), Some(' ' | '\n')) {
                j += 1;
            }
            if ch(&full, j) == Some(opening) {
                if let Some(e) = group(&full, j, opening, if opening == '[' { ']' } else { '}' }) {
                    j = e + 1;
                }
            }
        }
        let mut raw = Raw { at: place(a), notes: notes.clone(), ..Raw::default() };
        let mut spanning = 0;
        let mut rows: Vec<Vec<String>> = vec![];
        for row in cut_rows(sl(&full, j, end)) {
            let row = unruled(&row);
            if strip_c(&row).is_empty() {
                continue;
            }
            let (cells, spans) = cut_cells(&row);
            if spans {
                spanning += 1;
                continue;
            }
            rows.push(cells.iter().map(|cell| clean_tex(&text(cell), &macros)).collect());
        }
        if spanning > 0 {
            raw.notes.push(format!(
                "{spanning} {} the table as one cell {} left out.",
                if spanning == 1 { "row that spans" } else { "rows that span" },
                if spanning == 1 { "was" } else { "were" }
            ));
        }
        if !rows.is_empty() {
            raw.header = rows.remove(0);
            raw.rows = square(rows, raw.header.len());
        }
        for (first, last, caption, label) in &floats {
            if *first <= a && a < *last {
                raw.caption = clean_tex(caption, &macros);
                raw.label = label.clone();
                for (_, sentence) in sentences(&raw.caption) {
                    raw.mentions.push(Mention { text: sentence, at: place(*first), source: "caption".into() });
                }
            }
        }
        if !raw.label.is_empty() {
            for &(start, block) in &paragraphs {
                for (offset, sentence) in cut(block) {
                    if refers(&sentence, &raw.label) {
                        let said = clean_tex(&sentence.replace('\n', " "), &macros);
                        raw.mentions.push(Mention { text: said, at: place(start + offset), source: "text".into() });
                    }
                }
            }
        }
        if !raw.header.is_empty() {
            out.push(raw);
        }
        at = find(&full, "\\begin{", end);
    }
    Ok(out)
}

// ── CSV and TSV ────────────────────────────────────────────────────────────────────────

/// Reads a file of separated values as one table. Its first row names the columns.
pub fn read_csv(source: &str, name: &str, tabs: bool) -> Vec<Raw> {
    let source = source.trim_start_matches('\u{feff}').replace("\r\n", "\n").replace('\r', "\n");
    let first = source.split('\n').next().unwrap_or("");
    let count = |mark: char| first.chars().filter(|&c| c == mark).count();
    let mark = if tabs {
        '\t'
    } else if count(';') > count(',') {
        ';'
    } else {
        ','
    };
    let s = chars(&source);
    let mut rows: Vec<Vec<String>> = vec![];
    let mut row: Vec<String> = vec![];
    let mut cur = String::new();
    let mut quoted = false;
    let mut i = 0;
    while i < s.len() {
        let c = s[i];
        if quoted {
            if c == '"' && ch(&s, i + 1) == Some('"') {
                cur.push('"');
                i += 2;
                continue;
            }
            if c == '"' {
                quoted = false;
            } else {
                cur.push(c);
            }
        } else if c == '"' && strip(&cur).is_empty() {
            quoted = true;
            cur.clear();
        } else if c == mark {
            row.push(std::mem::take(&mut cur));
        } else if c == '\n' {
            row.push(std::mem::take(&mut cur));
            rows.push(std::mem::take(&mut row));
        } else {
            cur.push(c);
        }
        i += 1;
    }
    if !cur.is_empty() || !row.is_empty() {
        row.push(cur);
        rows.push(row);
    }
    let mut rows: Vec<Vec<String>> = rows
        .into_iter()
        .filter(|r| r.iter().any(|cell| !strip(cell).is_empty()))
        .map(|r| r.iter().map(|cell| squeeze(cell)).collect())
        .collect();
    if rows.is_empty() {
        return vec![];
    }
    let header = rows.remove(0);
    vec![Raw { rows: square(rows, header.len()), header, at: format!("{name}:1"), ..Raw::default() }]
}

// ── HTML ───────────────────────────────────────────────────────────────────────────────

/// A piece of HTML as the words a reader sees.
pub fn clean_html(piece: &str) -> String {
    clean_html_c(&chars(piece))
}

fn clean_html_c(s: &[char]) -> String {
    let mut out = String::new();
    let mut i = 0;
    while i < s.len() {
        let c = s[i];
        if c == '<' && ch(s, i + 1).is_some_and(|x| is_alpha(x) || x == '/' || x == '!') {
            if let Some(end) = find(s, ">", i) {
                out.push(' ');
                i = end + 1;
                continue;
            }
        }
        if c == '&' {
            if let Some(end) = find(s, ";", i).filter(|end| end - i <= 9) {
                let name = &s[i + 1..end];
                if let Some((_, stands_for)) = ENTITIES.iter().find(|(known, _)| *known == text(name)) {
                    out.push_str(stands_for);
                    i = end + 1;
                    continue;
                }
                let hex = matches!(sl(name, 0, 2), ['#', 'x' | 'X']);
                let digits = if hex {
                    &name[2..]
                } else if name.first() == Some(&'#') {
                    &name[1..]
                } else {
                    &[]
                };
                let radix = if hex { 16 } else { 10 };
                if !digits.is_empty() && digits.iter().all(|d| d.is_digit(radix)) {
                    let code = u32::from_str_radix(&text(digits), radix).unwrap_or(0);
                    if let Some(known) = char::from_u32(code).filter(|_| code > 0) {
                        out.push(known);
                        i = end + 1;
                        continue;
                    }
                }
            }
        }
        out.push(c);
        i += 1;
    }
    squeeze(&out)
}

/// `s.find(pat, start, end)` where a place may be -1, as Python reads it: counted from the end.
fn pfind(s: &[char], pat: &str, start: isize, end: isize) -> isize {
    let n = s.len() as isize;
    let from = |at: isize| (if at < 0 { (at + n).max(0) } else { at.min(n) }) as usize;
    if start > n {
        return -1;
    }
    find_in(s, pat, from(start), from(end)).map_or(-1, |at| at as isize)
}

/// `s[a:b]` where a place may be -1, as Python reads it.
fn psl(s: &[char], a: isize, b: isize) -> &[char] {
    let n = s.len() as isize;
    let from = |at: isize| (if at < 0 { (at + n).max(0) } else { at.min(n) }) as usize;
    sl(s, from(a), from(b))
}

/// Where the next `<th` or `<td` opens between two places, or -1. `<thead>` is not a cell.
fn next_cell(lower: &[char], start: isize, end: isize) -> isize {
    let mut at = pfind(lower, "<t", start, end);
    while at >= 0 {
        let a = at as usize;
        if matches!(ch(lower, a + 2), Some('h' | 'd')) && matches!(ch(lower, a + 3), Some(' ' | '>' | '\n' | '\t' | '/')) {
            return at;
        }
        at = pfind(lower, "<t", at + 2, end);
    }
    -1
}

/// Reads the tables of an HTML page. The first row of a table names its columns.
pub fn read_html(source: &str, name: &str) -> Vec<Raw> {
    let page = chars(source);
    let lower = chars(&source.to_lowercase());
    let whole = lower.len() as isize;
    let after_open = |at: isize| pfind(&lower, ">", at, whole) + 1;
    let mut out = vec![];
    let mut at = pfind(&lower, "<table", 0, whole);
    while at >= 0 {
        let end = pfind(&lower, "</table", at, whole);
        if end < 0 {
            break;
        }
        let line = psl(&page, 0, at).iter().filter(|&&c| c == '\n').count() + 1;
        let mut raw = Raw { at: format!("{name}:{line}"), ..Raw::default() };
        let c = pfind(&lower, "<caption", at, end);
        if c >= 0 {
            let c_end = pfind(&lower, "</caption", c, end);
            if c_end >= 0 {
                raw.caption = clean_html_c(psl(&page, after_open(c), c_end));
            }
        }
        let mut latest = -1;
        for level in "123456".chars() {
            let h = rfind_in(&lower, &format!("<h{level}"), 0, at as usize).map_or(-1, |h| h as isize);
            let h_end = if h >= 0 { pfind(&lower, &format!("</h{level}"), h, whole) } else { -1 };
            if h > latest && 0 <= h_end && h_end <= at {
                latest = h;
                raw.heading = clean_html_c(psl(&page, after_open(h), h_end));
            }
        }
        let mut rows: Vec<Vec<String>> = vec![];
        let mut r = pfind(&lower, "<tr", at, end);
        while r >= 0 {
            let r_next = pfind(&lower, "<tr", r + 3, end);
            let r_end = if r_next >= 0 { r_next } else { end };
            let mut cells: Vec<String> = vec![];
            let mut cell = next_cell(&lower, r + 3, r_end);
            while cell >= 0 {
                let opened = pfind(&lower, ">", cell, whole);
                let following = next_cell(&lower, opened, r_end);
                let closed =
                    [following, pfind(&lower, "</tr", opened, r_end), r_end].into_iter().filter(|&x| x >= 0).min().unwrap_or(r_end);
                cells.push(clean_html_c(psl(&page, opened + 1, closed)));
                let tag = psl(&lower, cell, opened);
                if let Some(span) = find(tag, "colspan", 0) {
                    let digits: String = sl(tag, span + 7, span + 14).iter().filter(|d| d.is_ascii_digit()).collect();
                    let wide: usize = digits.parse().unwrap_or(1);
                    cells.extend((1..wide).map(|_| String::new()));
                }
                cell = following;
            }
            if !cells.is_empty() {
                rows.push(cells);
            }
            r = r_next;
        }
        if !rows.is_empty() {
            raw.header = rows.remove(0);
            raw.rows = square(rows, raw.header.len());
            raw.label = table_label(&raw.caption);
            for (_, sentence) in sentences(&raw.caption) {
                raw.mentions.push(Mention { text: sentence, at: raw.at.clone(), source: "caption".into() });
            }
            out.push(raw);
        }
        at = pfind(&lower, "<table", end, whole);
    }
    out
}

// ── rows given as data ─────────────────────────────────────────────────────────────────

/// A number as Python's `repr` writes it: the fewest digits that give the number back,
/// with an exponent below 1e-4 and from 1e16 on, as in `1e-07` and `2.5e+20`.
pub(crate) fn written(v: f64) -> String {
    let scientific = format!("{:e}", v.abs());
    let (mantissa, exponent) = scientific.split_once('e').unwrap_or((&scientific, "0"));
    let exponent: i32 = exponent.parse().unwrap_or(0);
    let mut digits: Vec<u8> = mantissa.bytes().filter(u8::is_ascii_digit).collect();
    let n = digits.len();
    // Where two writings of the fewest digits lie equally near the number, Rust takes the
    // greater and Python the one that ends in an even digit.
    if n > 0 && digits[n - 1] % 2 == 1 {
        let all: Vec<u8> = format!("{:.*e}", n + 20, v.abs()).bytes().take_while(|b| *b != b'e').filter(u8::is_ascii_digit).collect();
        let mut lower = digits.clone();
        lower[n - 1] -= 1;
        let halfway = all.len() > n && all[..n] == lower[..] && all[n] == b'5' && all[n + 1..].iter().all(|d| *d == b'0');
        let gives_back = format!("{}e{}", String::from_utf8_lossy(&lower), exponent - (n as i32 - 1)).parse::<f64>() == Ok(v.abs());
        if halfway && gives_back {
            digits = lower;
        }
    }
    let digits = String::from_utf8_lossy(&digits).into_owned();
    let sign = if v.is_sign_negative() { "-" } else { "" };
    if (-4..16).contains(&exponent) {
        let whole = (exponent + 1).max(0) as usize;
        if exponent < 0 {
            format!("{sign}0.{}{digits}", "0".repeat((-exponent - 1) as usize))
        } else if digits.len() <= whole {
            format!("{sign}{digits}{}.0", "0".repeat(whole - digits.len()))
        } else {
            format!("{sign}{}.{}", &digits[..whole], &digits[whole..])
        }
    } else {
        let (first, rest) = digits.split_at(1.min(digits.len()));
        let point = if rest.is_empty() { "" } else { "." };
        format!("{sign}{first}{point}{rest}e{}{:02}", if exponent < 0 { '-' } else { '+' }, exponent.abs())
    }
}

/// A value of a data file as the cell it would be in a table.
pub fn cell_of(value: &Value) -> String {
    match value {
        Value::Null | Value::Array(_) | Value::Object(_) => String::new(),
        Value::Bool(b) => b.to_string(),
        Value::String(s) => squeeze(s),
        Value::Number(n) if n.is_f64() => {
            let v = n.as_f64().unwrap_or(0.0);
            if v == v.trunc() && v.abs() < 1e15 {
                format!("{}", v as i64)
            } else {
                written(v)
            }
        }
        Value::Number(n) => n.to_string(),
    }
}

/// Reads a list of records as one table. Its columns are the names the records use, in
/// the order of the alphabet.
pub fn read_rows(rows: &Value, name: &str) -> Result<Vec<Raw>, String> {
    let records: Option<Vec<_>> =
        rows.as_array().filter(|list| !list.is_empty()).and_then(|list| list.iter().map(Value::as_object).collect());
    let Some(records) = records else {
        return Err(format!("{name} is not a list of records"));
    };
    let header: Vec<String> = records.iter().flat_map(|row| row.keys().cloned()).collect::<BTreeSet<_>>().into_iter().collect();
    let cells = records.iter().map(|row| header.iter().map(|key| row.get(key).map_or(String::new(), cell_of)).collect()).collect();
    Ok(vec![Raw { header, rows: cells, at: format!("{name}:1"), ..Raw::default() }])
}

/// Reads the tables of a text, in the order they stand in it.
///
/// `fmt` is one of `md`, `tex`, `csv`, `tsv`, `html` and `json`. `name` is what the text
/// is called in a place such as `notes.md:12`. `base` is the folder a LaTeX text's files
/// are looked for in.
pub fn read_text(source: &str, fmt: &str, name: &str, base: Option<&Path>) -> Result<Vec<Raw>, String> {
    match fmt {
        "md" => Ok(read_md(source, name)),
        "tex" => read_tex(source, name, base),
        "csv" | "tsv" => Ok(read_csv(source, name, fmt == "tsv")),
        "html" => Ok(read_html(source, name)),
        "json" => read_rows(&super::exact(source).map_err(|e| format!("{name}: {e}"))?, name),
        _ => Err(format!("unknown format '{fmt}'; one of {}", FORMATS.join(", "))),
    }
}
