//! Term graphs: the terminology a text is judged against.
//!
//! A graph holds terms of two scopes. An `accepted` term is one the audience holds: a
//! text may use it without saying what it means. An `own` term belongs to the project
//! the text comes from: a text may use it only after introducing it. Each term carries
//! its definition and sentences that use it, and those decide the edges: two terms are
//! joined when the definition or a recorded use of one names the other. The terminology
//! check reads the edges to tell a word used as a term from the same word used as an
//! everyday word, and to say which further terms an introduction would rest on.
//!
//! Nothing here reads meaning. A term is a sequence of words; a use is that sequence in
//! a sentence; a sense is the set of terms that stand beside it.

use std::collections::{BTreeSet, HashMap};
use std::path::{Path, PathBuf};

use serde::{Deserialize, Serialize};

use crate::checks::clarity::acronym;
use crate::doc::{Document, EnvClass};
use crate::lexicon::{DASHES, DEFINING_AFTER, DEFINING_BEFORE, DEFINING_OBJECT, MEANING_HEADERS, SHORT_HEADERS, STOPWORDS, TERM_HEADERS};

pub const VERSION: &str = "martial-terms/v0";
/// The most sentences of use a built graph keeps per term.
pub const MAX_USES: usize = 3;
const MAX_TERM_WORDS: usize = 8;
const MAX_TEXT: usize = 400;

#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "lowercase")]
pub enum Scope {
    /// The audience holds the term.
    Accepted,
    /// The term is the project's own.
    Own,
}

impl Scope {
    pub fn name(self) -> &'static str {
        match self {
            Scope::Accepted => "accepted",
            Scope::Own => "own",
        }
    }
    pub fn parse(s: &str) -> Option<Scope> {
        match s {
            "accepted" => Some(Scope::Accepted),
            "own" => Some(Scope::Own),
            _ => None,
        }
    }
}

/// One of several meanings a source gives a term, with the context it holds in.
#[derive(Clone, Debug, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Sense {
    #[serde(rename = "in")]
    pub context: String,
    pub meaning: String,
}

#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Term {
    pub term: String,
    /// Other forms of the same term: synonyms and short forms.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub also: Vec<String>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub scope: Option<Scope>,
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub definition: String,
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub senses: Vec<Sense>,
    /// Sentences that use the term.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub uses: Vec<String>,
    /// Terms a source states this one is related to.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub related: Vec<String>,
    /// Where the term was read: `file:line`.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub source: String,
}

/// A graph as a file.
#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct TermFile {
    pub version: String,
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub name: String,
    pub terms: Vec<Term>,
}

/// A word of a text, as the matcher sees it.
#[derive(Clone, Debug)]
pub struct Part {
    pub low: String,
    /// `low` without a plural ending.
    pub key: String,
    /// The compound (`DCAT-AP`, `min-cut`, `file.md`) the word is part of.
    pub compound: usize,
}

#[derive(Clone, Debug, Default)]
pub struct Toks {
    pub parts: Vec<Part>,
    pub compounds: Vec<String>,
}

/// A word without its plural ending. Both sides of a comparison pass through it, so a
/// wrong singular costs nothing as long as it is the same wrong singular.
pub fn singular(w: &str) -> String {
    let n = w.len();
    if !w.is_ascii() || n <= 3 {
        return w.to_string();
    }
    if n > 4 && w.ends_with("ies") {
        return format!("{}y", &w[..n - 3]);
    }
    if ["sses", "xes", "ches", "shes", "zes"].iter().any(|s| w.ends_with(s)) {
        return w[..n - 2].to_string();
    }
    if w.ends_with('s') && !w.ends_with("ss") && !w.ends_with("us") && !w.ends_with("is") {
        return w[..n - 1].to_string();
    }
    w.to_string()
}

/// The words of a text outside inline code. A possessive `'s` is dropped.
pub fn toks(text: &str) -> Toks {
    fn flush(cur: &mut String, t: &mut Toks) {
        if cur.is_empty() {
            return;
        }
        let compound = t.compounds.len();
        for p in cur.split(|c: char| !c.is_alphanumeric()).filter(|p| !p.is_empty()) {
            let low = p.to_lowercase();
            t.parts.push(Part { key: singular(&low), low, compound });
        }
        t.compounds.push(std::mem::take(cur));
    }
    let cs: Vec<char> = text.chars().collect();
    let mut t = Toks::default();
    let mut cur = String::new();
    let mut in_code = false;
    let mut k = 0;
    while k < cs.len() {
        let c = cs[k];
        if c == '`' {
            in_code = !in_code;
            flush(&mut cur, &mut t);
        } else if in_code {
        } else if matches!(c, '\'' | '’') && cs.get(k + 1) == Some(&'s') && !cs.get(k + 2).is_some_and(|n| n.is_alphanumeric()) {
            flush(&mut cur, &mut t);
            k += 1;
        } else if c.is_alphanumeric()
            || (matches!(c, '-' | '_' | '.') && !cur.is_empty() && cs.get(k + 1).is_some_and(|n| n.is_alphanumeric()))
        {
            cur.push(c);
        } else {
            flush(&mut cur, &mut t);
        }
        k += 1;
    }
    flush(&mut cur, &mut t);
    t
}

/// The words of a text that carry content, without plural endings: what a use and a
/// meaning are compared by.
pub fn content(t: &Toks) -> BTreeSet<String> {
    t.parts
        .iter()
        .filter(|p| p.key.chars().count() >= 3 && !p.key.chars().all(|c| c.is_ascii_digit()))
        .filter(|p| !STOPWORDS.contains(&p.low.as_str()) && !STOPWORDS.contains(&p.key.as_str()))
        .map(|p| p.key.clone())
        .collect()
}

/// How a use meets what the graph says its term means.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Reading {
    /// The sense whose meaning the use shares words with; `None` when the term has one meaning,
    /// or when the use was matched by a recorded sentence of use.
    pub sense: Option<usize>,
    pub shared: Vec<String>,
}

/// Whether a form is matched with its capitals: `RDF`, `DCAT-AP`, `pH`, `SiLA`, but not `Stage`.
fn cased(form: &str) -> bool {
    !form.contains(char::is_whitespace)
        && (form.chars().filter(|c| c.is_uppercase()).count() >= 2 || form.chars().skip(1).any(|c| c.is_uppercase()))
}

/// The terms a form names: at most one per scope.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub struct Slot {
    pub accepted: Option<usize>,
    pub own: Option<usize>,
}

impl Slot {
    pub fn each(self) -> impl Iterator<Item = usize> {
        [self.accepted, self.own].into_iter().flatten()
    }
}

/// A term found in a text: the words `start..start + len` of its `Toks`.
#[derive(Clone, Copy, Debug)]
pub struct Hit {
    pub slot: Slot,
    pub start: usize,
    pub len: usize,
}

/// What `find` matched for a file given to `--terms` or `--own-terms`.
#[derive(Clone, Debug)]
pub struct Input {
    pub path: PathBuf,
    pub scope: Scope,
}

#[derive(Clone, Debug, Default)]
pub struct Graph {
    /// The inputs as given, for the report.
    pub inputs: Vec<String>,
    pub terms: Vec<Term>,
    /// The files terms were read from, canonical.
    pub files: Vec<PathBuf>,
    /// Per term, its file in `files`.
    pub origin: Vec<Option<usize>>,
    slots: Vec<Slot>,
    ids: HashMap<String, usize>,
    phrases: HashMap<String, Vec<(Vec<String>, usize)>>,
    cased: HashMap<String, usize>,
    /// Per term, the terms a definition, a recorded use or a stated relation joins it to.
    pub near: Vec<BTreeSet<usize>>,
    /// Per term, whether its words contain another term (`stage key` contains `stage`).
    pub holds: Vec<bool>,
    /// Per term, the content words of each meaning (by sense, or the one definition) and of each recorded use.
    meanings: Vec<Vec<(Option<usize>, BTreeSet<String>)>>,
    used_with: Vec<Vec<BTreeSet<String>>>,
    /// Terms that are everyday words (`one`, `own`) and are therefore never matched.
    pub everyday: Vec<String>,
    pub notes: Vec<String>,
}

fn read_text(p: &Path) -> Result<String, String> {
    let bytes = std::fs::read(p).map_err(|e| format!("cannot read {}: {e}", crate::display_path(p)))?;
    if bytes.starts_with(&[0xFF, 0xFE]) {
        let units: Vec<u16> = bytes[2..].chunks(2).filter(|c| c.len() == 2).map(|c| u16::from_le_bytes([c[0], c[1]])).collect();
        return String::from_utf16(&units).map_err(|_| format!("{} is not valid UTF-16", crate::display_path(p)));
    }
    let s = String::from_utf8(bytes).map_err(|_| format!("{} is not UTF-8 text", crate::display_path(p)))?;
    Ok(s.strip_prefix('\u{feff}').map(String::from).unwrap_or(s))
}

fn ext(p: &Path) -> String {
    p.extension().and_then(|e| e.to_str()).unwrap_or("").to_ascii_lowercase()
}

const READ_EXTS: &[&str] = &["md", "markdown", "tex", "ltx", "txt", "nt", "json"];
const SKIP: &[&str] = &["target", "node_modules", "site-packages", "dist", "build", "__pycache__"];

/// The files a path names: itself, or every readable file below a directory, sorted.
pub fn expand(p: &Path, exts: &[&str]) -> Result<Vec<PathBuf>, String> {
    if !p.exists() {
        return Err(format!("{} does not exist", crate::display_path(p)));
    }
    if !p.is_dir() {
        return Ok(vec![p.to_path_buf()]);
    }
    let mut out = vec![];
    let mut stack = vec![p.to_path_buf()];
    while let Some(d) = stack.pop() {
        let entries = std::fs::read_dir(&d).map_err(|e| format!("cannot read {}: {e}", crate::display_path(&d)))?;
        for e in entries.flatten() {
            let path = e.path();
            let name = e.file_name().to_string_lossy().to_string();
            if path.is_dir() {
                if !name.starts_with('.') && !SKIP.contains(&name.as_str()) {
                    stack.push(path);
                }
            } else if exts.contains(&ext(&path).as_str()) && !name.ends_with(".martial.json") {
                out.push(path);
            }
        }
    }
    out.sort();
    Ok(out)
}

fn clip(s: &str) -> String {
    crate::doc::truncate(&crate::doc::collapse(s), MAX_TEXT)
}

fn is_dash(s: &str) -> bool {
    let t = s.trim();
    t.is_empty() || DASHES.contains(&t)
}

/// `Resource Description Framework (RDF)` is the term and its short form.
fn split_short(s: &str) -> (String, Vec<String>) {
    let t = s.trim();
    if let (Some(open), true) = (t.rfind('('), t.ends_with(')')) {
        let inner = &t[open + 1..t.len() - 1];
        let head = t[..open].trim();
        if !head.is_empty() && !inner.is_empty() && inner.split([',', ';']).all(|a| a.split_whitespace().count() <= 3) {
            return (head.to_string(), inner.split([',', ';']).map(|a| a.trim().to_string()).filter(|a| !a.is_empty()).collect());
        }
    }
    (t.to_string(), vec![])
}

fn clean_cell(s: &str) -> String {
    let s = crate::markdown::strip_links(s);
    crate::doc::collapse(&s.chars().filter(|c| !matches!(c, '*' | '`')).collect::<String>())
}

fn cells(line: &str) -> Vec<String> {
    let mut out = vec![];
    let mut cur = String::new();
    let mut in_code = false;
    let mut prev = ' ';
    for c in line.trim().chars() {
        if c == '`' {
            in_code = !in_code;
        }
        if c == '|' && !in_code && prev != '\\' {
            out.push(std::mem::take(&mut cur));
        } else {
            cur.push(c);
        }
        prev = c;
    }
    out.push(cur);
    if out.first().is_some_and(|c| c.trim().is_empty()) {
        out.remove(0);
    }
    if out.last().is_some_and(|c| c.trim().is_empty()) {
        out.pop();
    }
    out.into_iter().map(|c| c.trim().to_string()).collect()
}

fn is_delimiter(line: &str) -> bool {
    let c = cells(line);
    !c.is_empty() && c.iter().all(|x| !x.is_empty() && x.chars().all(|ch| matches!(ch, '-' | ':' | ' ')) && x.contains('-'))
}

fn usable(term: &str) -> bool {
    let n = term.split_whitespace().count();
    (1..=MAX_TERM_WORDS).contains(&n) && term.chars().any(char::is_alphabetic)
}

/// Terms a Markdown text states outright: glossary tables and `**term**: meaning` lines.
fn harvest_markdown(text: &str, source: &str, out: &mut Vec<Term>) {
    let lines: Vec<&str> = text.split('\n').map(|l| l.trim_end_matches('\r')).collect();
    let mut fence = false;
    let mut i = 0;
    while i < lines.len() {
        let t = lines[i].trim_start();
        if t.starts_with("```") || t.starts_with("~~~") {
            fence = !fence;
            i += 1;
            continue;
        }
        if fence {
            i += 1;
            continue;
        }
        if t.starts_with('|') && lines.get(i + 1).is_some_and(|l| l.trim_start().starts_with('|') && is_delimiter(l)) {
            let header: Vec<String> = cells(t).iter().map(|c| clean_cell(c).to_lowercase()).collect();
            let mut j = i + 2;
            while j < lines.len() && lines[j].trim_start().starts_with('|') {
                table_row(&header, &cells(lines[j]), &format!("{source}:{}", j + 1), out);
                j += 1;
            }
            i = j;
            continue;
        }
        // `- **term**: meaning`, `**term** — meaning`, `**term:** meaning`.
        let body = t.trim_start_matches(['-', '*', '+']).trim_start();
        let body = if t.starts_with("**") { t } else { body };
        if let Some(rest) = body.strip_prefix("**") {
            if let Some(close) = rest.find("**") {
                let (mut term, mut after) = (rest[..close].trim().to_string(), rest[close + 2..].trim_start());
                let mut sep = false;
                if let Some(t2) = term.strip_suffix(':') {
                    term = t2.trim().to_string();
                    sep = true;
                }
                for s in [":", "—", "–", "- "] {
                    if let Some(a) = after.strip_prefix(s) {
                        after = a.trim_start();
                        sep = true;
                        break;
                    }
                }
                if sep && usable(&term) && !after.is_empty() {
                    let mut def = after.to_string();
                    let mut j = i + 1;
                    while j < lines.len() {
                        let l = lines[j].trim();
                        if l.is_empty() || l.starts_with(['-', '*', '+', '|', '#']) || l.starts_with("**") {
                            break;
                        }
                        def.push(' ');
                        def.push_str(l);
                        j += 1;
                    }
                    let (term, also) = split_short(&clean_cell(&term));
                    out.push(Term {
                        term,
                        also,
                        definition: clip(&clean_cell(&def)),
                        source: format!("{source}:{}", i + 1),
                        ..Default::default()
                    });
                }
            }
        }
        i += 1;
    }
}

fn table_row(header: &[String], row: &[String], source: &str, out: &mut Vec<Term>) {
    let Some(first) = row.first() else { return };
    let bold = first.starts_with("**") && first.ends_with("**") && first.len() > 4;
    if !bold && !header.first().is_some_and(|h| TERM_HEADERS.contains(&h.as_str())) {
        return;
    }
    let (term, mut also) = split_short(&clean_cell(first));
    if !usable(&term) || row.len() < 2 {
        return;
    }
    let mut t = Term { term, source: source.to_string(), ..Default::default() };
    let meaning = header.len() <= 2 || header.get(1).is_some_and(|h| MEANING_HEADERS.contains(&h.as_str()));
    for (k, cell) in row.iter().enumerate().skip(1) {
        if is_dash(cell) {
            continue;
        }
        let h = header.get(k).map(String::as_str).unwrap_or("");
        let text = clip(&clean_cell(cell));
        if SHORT_HEADERS.contains(&h) {
            also.extend(text.split([',', ';']).map(|a| a.trim().to_string()).filter(|a| !a.is_empty()));
        } else if meaning {
            if k == 1 {
                t.definition = text;
            }
        } else {
            if t.definition.is_empty() {
                t.definition = text.clone();
            }
            t.senses.push(Sense { context: h.to_string(), meaning: text });
        }
    }
    t.also = also;
    out.push(t);
}

/// The brace group that starts at or after `from` (whitespace skipped): (inner, index after).
fn tex_group(cs: &[char], from: usize) -> Option<(String, usize)> {
    let mut i = from;
    while cs.get(i).is_some_and(|c| c.is_whitespace()) {
        i += 1;
    }
    if cs.get(i) != Some(&'{') {
        return None;
    }
    let mut depth = 0;
    let mut j = i;
    while j < cs.len() {
        match cs[j] {
            '\\' => j += 1,
            '{' => depth += 1,
            '}' => {
                depth -= 1;
                if depth == 0 {
                    return Some((cs[i + 1..j].iter().collect(), j + 1));
                }
            }
            _ => {}
        }
        j += 1;
    }
    None
}

/// The value of `key=` in a glossary entry's options: braced, or up to the next comma.
fn tex_value(body: &str, key: &str) -> Option<String> {
    let cs: Vec<char> = body.chars().collect();
    let pat: Vec<char> = format!("{key}=").chars().collect();
    let mut depth = 0;
    let mut i = 0;
    while i + pat.len() <= cs.len() {
        match cs[i] {
            '{' => depth += 1,
            '}' => depth -= 1,
            _ => {}
        }
        let boundary = i == 0 || !cs[i - 1].is_alphanumeric();
        if depth == 0 && boundary && cs[i..i + pat.len()] == pat[..] {
            let at = i + pat.len();
            if let Some((v, _)) = tex_group(&cs, at) {
                return Some(v);
            }
            return Some(cs[at..].iter().take_while(|&&c| c != ',').collect());
        }
        i += 1;
    }
    None
}

/// Terms a LaTeX text declares through a glossary package.
fn harvest_latex(text: &str, source: &str, out: &mut Vec<Term>) {
    let cs: Vec<char> = text.chars().collect();
    let line_of = |at: usize| cs[..at].iter().filter(|&&c| c == '\n').count() + 1;
    let strip = |s: &str| crate::doc::collapse(&crate::latex::strip_tex(s));
    for (cmd, acronym) in [("\\newacronym", true), ("\\newglossaryentry", false)] {
        let pat: Vec<char> = cmd.chars().collect();
        let mut i = 0;
        while i + pat.len() <= cs.len() {
            if cs[i..i + pat.len()] != pat[..] || cs.get(i + pat.len()).is_some_and(|c| c.is_ascii_alphabetic()) {
                i += 1;
                continue;
            }
            let mut at = i + pat.len();
            if cs.get(at) == Some(&'[') {
                at += cs[at..].iter().position(|&c| c == ']').map(|k| k + 1).unwrap_or(0);
            }
            let src = format!("{source}:{}", line_of(i));
            let Some((_key, a1)) = tex_group(&cs, at) else {
                i += 1;
                continue;
            };
            if acronym {
                if let (Some((short, a2)), true) = (tex_group(&cs, a1), true) {
                    if let Some((long, _)) = tex_group(&cs, a2) {
                        let (short, long) = (strip(&short), strip(&long));
                        if usable(&long) && !short.is_empty() {
                            out.push(Term { term: long, also: vec![short], source: src, ..Default::default() });
                        }
                    }
                }
            } else if let Some((body, _)) = tex_group(&cs, a1) {
                if let Some(name) = tex_value(&body, "name").map(|n| strip(&n)).filter(|n| usable(n)) {
                    let definition = tex_value(&body, "description").map(|d| clip(&strip(&d))).unwrap_or_default();
                    out.push(Term { term: name, definition, source: src, ..Default::default() });
                }
            }
            i = a1;
        }
    }
}

/// Whether a sentence says what `term` means: it stands in a definition, it is the term
/// alone, or a defining word stands right after the term or shortly before it.
pub fn defining(text: &str, term: &str, env: EnvClass) -> bool {
    if env == EnvClass::Definition {
        return true;
    }
    let (s, t) = (toks(text), toks(term));
    let n = t.parts.len();
    if n == 0 || s.parts.len() < n {
        return false;
    }
    let Some(i) = (0..=s.parts.len() - n).find(|&i| (0..n).all(|k| s.parts[i + k].key == t.parts[k].key)) else { return false };
    if s.parts.len() == n {
        return true;
    }
    if s.parts.get(i + n).is_some_and(|w| DEFINING_AFTER.contains(&w.low.as_str())) {
        return true;
    }
    s.parts[i.saturating_sub(5)..i].iter().any(|w| DEFINING_BEFORE.contains(&w.low.as_str()))
}

/// Whether a sentence introduces `term` without setting it off: "we call these adapters
/// bridges", or a sentence that opens with the term and says what it is ("An engine is a
/// separate program"). Stricter than `defining`, which is asked only about a term the
/// text has set off.
pub fn introduces(text: &str, term: &str) -> bool {
    let (s, t) = (toks(text), toks(term));
    let n = t.parts.len();
    if n == 0 || s.parts.len() <= n {
        return false;
    }
    let Some(i) = (0..=s.parts.len() - n).find(|&i| (0..n).all(|k| s.parts[i + k].key == t.parts[k].key)) else { return false };
    if s.parts[i.saturating_sub(5)..i].iter().any(|w| DEFINING_BEFORE.contains(&w.low.as_str())) {
        return true;
    }
    let opens = i == 0 || (i == 1 && ["a", "an", "the"].contains(&s.parts[0].low.as_str()));
    let (verb, next) = (s.parts.get(i + n).map(|w| w.low.as_str()), s.parts.get(i + n + 1).map(|w| w.low.as_str()));
    opens
        && match verb {
            Some("is" | "are") => next.is_some_and(|w| DEFINING_OBJECT.contains(&w)),
            Some(v) => DEFINING_AFTER.contains(&v),
            None => false,
        }
}

const SMALL: &[&str] = &["of", "and", "for", "the", "in", "on", "to", "a", "an", "de", "la", "von", "der"];

/// The long form a sentence gives for an acronym: `Resource Description Framework (RDF)`
/// or `RDF (Resource Description Framework)`. The initials of the long form must spell
/// the acronym, so `the format (RDF)` is not an expansion.
pub fn expansion(text: &str, short: &str) -> Option<String> {
    let letters: Vec<char> = short.chars().filter(|c| c.is_alphabetic()).map(|c| c.to_ascii_lowercase()).collect();
    if letters.len() < 2 {
        return None;
    }
    // With the small words (Standardization in Lab Automation, SiLA) or without them.
    let spells = |words: &[&str]| -> bool {
        let initials = |small: bool| -> Vec<char> {
            words
                .iter()
                .filter(|w| small || !SMALL.contains(&w.to_lowercase().as_str()))
                .filter_map(|w| w.chars().find(|c| c.is_alphabetic()))
                .map(|c| c.to_ascii_lowercase())
                .collect()
        };
        initials(false) == letters || initials(true) == letters
    };
    let word = |w: &&str| w.chars().any(char::is_alphabetic);
    if let Some(at) = text.find(&format!("({short})")) {
        let before: Vec<&str> = text[..at].split(|c: char| c.is_whitespace() || c == '-').filter(word).collect();
        for take in (letters.len()..=(letters.len() + 3).min(before.len())).rev() {
            let cand = &before[before.len() - take..];
            if !SMALL.contains(&cand[0].to_lowercase().as_str()) && spells(cand) {
                let trimmed: Vec<&str> = cand.iter().map(|w| w.trim_matches(|c: char| !c.is_alphanumeric())).collect();
                return Some(trimmed.join(" "));
            }
        }
    }
    if let Some(at) = text.find(&format!("{short} (")) {
        let rest = &text[at + short.len() + 2..];
        if let Some(close) = rest.find(')') {
            let inner: Vec<&str> = rest[..close].split(|c: char| c.is_whitespace() || c == '-').filter(word).collect();
            if spells(&inner) {
                return Some(crate::doc::collapse(&rest[..close]));
            }
        }
    }
    None
}

/// Terms a document introduces in its prose: a phrase set off in a sentence that says
/// what it means, and an acronym given with its long form.
fn harvest_document(doc: &Document, out: &mut Vec<Term>) {
    for e in &doc.emphasis {
        let term = e.text.trim_matches(|c: char| !c.is_alphanumeric()).to_string();
        let words: Vec<String> = toks(&term).parts.into_iter().map(|p| p.low).collect();
        if !usable(&term) || words.len() > 5 || words.iter().all(|w| STOPWORDS.contains(&w.as_str())) {
            continue;
        }
        let Some(k) = doc.sentences.iter().position(|s| s.span.contains(e.span.start)) else { continue };
        let s = &doc.sentences[k];
        if s.env == EnvClass::Quote || !defining(&s.text, &term, s.env) {
            continue;
        }
        // A label set off on its own (`**Note.**`, `**Stage.**`) is a heading, not a definition.
        if toks(&s.text).parts.len() == words.len() {
            continue;
        }
        let definition = s.text.clone();
        out.push(Term { term, definition: clip(&definition), source: doc.at(e.span.start), ..Default::default() });
    }
    for s in doc.sentences.iter().filter(|s| s.env != EnvClass::Quote) {
        let t = toks(&s.text);
        for c in &t.compounds {
            let Some(a) = acronym(c) else { continue };
            if let Some(long) = expansion(&s.text, &a) {
                if usable(&long) {
                    out.push(Term { term: long, also: vec![a], source: doc.at(s.span.start), ..Default::default() });
                }
            }
        }
    }
}

/// A plain list: one term per line, `term`, `term: meaning` or `term (short, other): meaning`.
fn harvest_list(text: &str, source: &str, out: &mut Vec<Term>) {
    for (i, line) in text.lines().enumerate() {
        let l = line.trim();
        if l.is_empty() || l.starts_with('#') {
            continue;
        }
        let (head, def) = match l.split_once(": ") {
            Some((h, d)) => (h, d.trim()),
            None => (l.trim_end_matches(':'), ""),
        };
        let (term, also) = split_short(head);
        if usable(&term) {
            out.push(Term { term, also, definition: clip(def), source: format!("{source}:{}", i + 1), ..Default::default() });
        }
    }
}

enum Node {
    Iri(String),
    Literal(String, String),
}

fn nt_term(s: &str) -> Option<(Node, &str)> {
    let s = s.trim_start();
    if let Some(rest) = s.strip_prefix('<') {
        let end = rest.find('>')?;
        return Some((Node::Iri(rest[..end].to_string()), &rest[end + 1..]));
    }
    if let Some(rest) = s.strip_prefix("_:") {
        let end = rest.find(char::is_whitespace).unwrap_or(rest.len());
        return Some((Node::Iri(format!("_:{}", &rest[..end])), &rest[end..]));
    }
    let rest = s.strip_prefix('"')?;
    let mut out = String::new();
    let mut cs = rest.char_indices();
    let mut end = None;
    while let Some((k, c)) = cs.next() {
        match c {
            '\\' => match cs.next()?.1 {
                'n' | 'r' | 't' => out.push(' '),
                'u' | 'U' => {
                    let n = if rest[k + 1..].starts_with('u') { 4 } else { 8 };
                    let hex: String = cs.by_ref().take(n).map(|x| x.1).collect();
                    out.push(u32::from_str_radix(&hex, 16).ok().and_then(char::from_u32).unwrap_or(' '));
                }
                e => out.push(e),
            },
            '"' => {
                end = Some(k + 1);
                break;
            }
            c => out.push(c),
        }
    }
    let after = &rest[end?..];
    let lang = after.strip_prefix('@').map(|l| l.split(|c: char| c.is_whitespace() || c == '.').next().unwrap_or("")).unwrap_or("");
    let tail = after.find(char::is_whitespace).map(|k| &after[k..]).unwrap_or("");
    Some((Node::Literal(out, lang.to_lowercase()), tail))
}

/// Terms of an N-Triples file: labels are terms, alternative labels are other forms,
/// definitions are definitions, and broader, related and subclass links are relations.
/// Only literals without a language, or in English, are read.
fn harvest_nt(text: &str, source: &str, out: &mut Vec<Term>) {
    #[derive(Default)]
    struct Subject {
        label: String,
        also: Vec<String>,
        definition: String,
        comment: String,
        related: Vec<String>,
        line: usize,
    }
    let mut order: Vec<String> = vec![];
    let mut by: HashMap<String, Subject> = HashMap::new();
    for (i, line) in text.lines().enumerate() {
        if line.trim().is_empty() || line.trim_start().starts_with('#') {
            continue;
        }
        let Some((Node::Iri(s), rest)) = nt_term(line) else { continue };
        let Some((Node::Iri(p), rest)) = nt_term(rest) else { continue };
        let Some((o, _)) = nt_term(rest) else { continue };
        let local = p.rsplit(['#', '/']).next().unwrap_or("").to_string();
        if !by.contains_key(&s) {
            order.push(s.clone());
        }
        let e = by.entry(s).or_insert_with(|| Subject { line: i + 1, ..Default::default() });
        match (local.as_str(), o) {
            ("label" | "prefLabel", Node::Literal(v, l)) if l.is_empty() || l.starts_with("en") => {
                if e.label.is_empty() {
                    e.label = v;
                } else if e.label != v {
                    e.also.push(v);
                }
            }
            ("altLabel" | "hasExactSynonym" | "synonym" | "shortName" | "acronym", Node::Literal(v, l))
                if l.is_empty() || l.starts_with("en") =>
            {
                e.also.push(v)
            }
            ("definition" | "IAO_0000115" | "description", Node::Literal(v, l))
                if (l.is_empty() || l.starts_with("en")) && e.definition.is_empty() =>
            {
                e.definition = v
            }
            ("comment", Node::Literal(v, l)) if (l.is_empty() || l.starts_with("en")) && e.comment.is_empty() => e.comment = v,
            ("related" | "broader" | "narrower" | "subClassOf" | "seeAlso" | "relatedMatch", Node::Iri(v)) => e.related.push(v),
            _ => {}
        }
    }
    let label = |iri: &str| by.get(iri).map(|s| s.label.clone()).filter(|l| !l.is_empty());
    for s in &order {
        let e = &by[s];
        let (term, short) = split_short(&crate::doc::collapse(&e.label));
        if !usable(&term) {
            continue;
        }
        let mut also = short;
        also.extend(e.also.iter().map(|a| crate::doc::collapse(a)).filter(|a| usable(a)));
        let definition = if e.definition.is_empty() { &e.comment } else { &e.definition };
        out.push(Term {
            term,
            also,
            definition: clip(definition),
            related: e.related.iter().filter_map(|r| label(r)).collect(),
            source: format!("{source}:{}", e.line),
            ..Default::default()
        });
    }
}

/// The file a term's `source` names, found from the graph file's directory upward.
fn source_file(source: &str, dir: &Path) -> Option<PathBuf> {
    let path = match source.rsplit_once(':') {
        Some((p, n)) if !n.is_empty() && n.chars().all(|c| c.is_ascii_digit()) => match p.rsplit_once(':') {
            Some((q, m)) if !m.is_empty() && m.chars().all(|c| c.is_ascii_digit()) => q,
            _ => p,
        },
        _ => source,
    };
    if path.is_empty() {
        return None;
    }
    let cwd = std::env::current_dir().ok();
    let abs = if dir.is_absolute() { dir.to_path_buf() } else { cwd.as_ref()?.join(dir) };
    abs.ancestors().map(|a| a.join(path)).chain(cwd.iter().map(|c| c.join(path))).find(|c| c.is_file()).and_then(|c| c.canonicalize().ok())
}

impl Graph {
    fn file(&mut self, p: &Path) -> Option<usize> {
        let c = p.canonicalize().ok()?;
        Some(self.files.iter().position(|f| *f == c).unwrap_or_else(|| {
            self.files.push(c);
            self.files.len() - 1
        }))
    }

    /// Reads the terms of every input; documents among the inputs also give uses.
    pub fn load(inputs: &[Input]) -> Result<Graph, String> {
        let mut g = Graph::default();
        let mut docs = vec![];
        for input in inputs {
            g.inputs.push(format!("{} ({})", crate::display_path(&input.path), input.scope.name()));
            for path in expand(&input.path, READ_EXTS)? {
                let name = crate::display_path(&path);
                let mut found = vec![];
                match ext(&path).as_str() {
                    "json" => {
                        let f: TermFile =
                            serde_json::from_str(&read_text(&path)?).map_err(|e| format!("{name} is not a term graph: {e}"))?;
                        if f.version != VERSION {
                            return Err(format!("{name}: unsupported version {:?}; this build reads \"{VERSION}\"", f.version));
                        }
                        let dir = path.parent().map(Path::to_path_buf).unwrap_or_default();
                        for t in f.terms {
                            let origin = source_file(&t.source, &dir).and_then(|p| g.file(&p));
                            let scope = t.scope.unwrap_or(input.scope);
                            g.add(Term { scope: Some(scope), ..t }, origin);
                        }
                        continue;
                    }
                    "txt" => harvest_list(&read_text(&path)?, &name, &mut found),
                    "nt" => harvest_nt(&read_text(&path)?, &name, &mut found),
                    _ => {
                        let text = read_text(&path)?;
                        let (doc, _) = crate::read_document(Some(&path), Some(&text), None, None)?;
                        if doc.format == crate::doc::Format::Markdown {
                            harvest_markdown(&text, &name, &mut found);
                        } else {
                            for (k, lines) in doc.lines.iter().enumerate() {
                                harvest_latex(&lines.join("\n"), &doc.names[k], &mut found);
                            }
                        }
                        harvest_document(&doc, &mut found);
                        docs.push(doc);
                    }
                }
                let origin = g.file(&path);
                for t in found {
                    g.add(Term { scope: Some(input.scope), ..t }, origin);
                }
            }
        }
        g.index();
        for d in &docs {
            g.add_uses(d);
        }
        g.link();
        Ok(g)
    }

    /// Adds a term, or merges it into the term of the same scope with the same name.
    fn add(&mut self, t: Term, origin: Option<usize>) {
        let same = |a: &str, b: &str| {
            let (x, y) = (toks(a), toks(b));
            if cased(a) || cased(b) {
                a == b
            } else {
                x.parts.len() == y.parts.len() && x.parts.iter().zip(&y.parts).all(|(p, q)| p.key == q.key)
            }
        };
        match self.terms.iter().position(|u| u.scope == t.scope && same(&u.term, &t.term)) {
            Some(k) => {
                let u = &mut self.terms[k];
                for a in t.also {
                    if !u.also.contains(&a) && a != u.term {
                        u.also.push(a);
                    }
                }
                for s in t.senses {
                    if !u.senses.contains(&s) {
                        u.senses.push(s);
                    }
                }
                if u.definition.is_empty() {
                    u.definition = t.definition;
                } else if !t.definition.is_empty() && t.definition != u.definition && !u.senses.iter().any(|s| s.meaning == t.definition) {
                    u.senses.push(Sense { context: t.source.clone(), meaning: t.definition });
                }
                for x in t.uses {
                    if u.uses.len() < MAX_USES && !u.uses.contains(&x) {
                        u.uses.push(x);
                    }
                }
                for r in t.related {
                    if !u.related.contains(&r) {
                        u.related.push(r);
                    }
                }
            }
            None => {
                self.terms.push(t);
                self.origin.push(origin);
            }
        }
    }

    /// Builds the tables `find` reads. A form two terms of one scope share goes to the first.
    fn index(&mut self) {
        self.slots.clear();
        self.ids.clear();
        self.phrases.clear();
        self.cased.clear();
        self.everyday.clear();
        for k in 0..self.terms.len() {
            let scope = self.terms[k].scope.unwrap_or(Scope::Accepted);
            let forms: Vec<String> = std::iter::once(self.terms[k].term.clone()).chain(self.terms[k].also.iter().cloned()).collect();
            for form in forms {
                let form = crate::doc::collapse(&form);
                let keys: Vec<String> = toks(&form).parts.into_iter().map(|p| p.key).collect();
                if keys.is_empty() {
                    continue;
                }
                let is_cased = cased(&form);
                if !is_cased && keys.len() == 1 && STOPWORDS.contains(&keys[0].as_str()) {
                    if !self.everyday.contains(&form) {
                        self.everyday.push(form);
                    }
                    continue;
                }
                let id_key = if is_cased { format!("C:{form}") } else { format!("P:{}", keys.join(" ")) };
                let id = match self.ids.get(&id_key) {
                    Some(&id) => id,
                    None => {
                        let id = self.slots.len();
                        self.slots.push(Slot::default());
                        self.ids.insert(id_key, id);
                        if is_cased {
                            self.cased.insert(form.clone(), id);
                        } else {
                            self.phrases.entry(keys[0].clone()).or_default().push((keys, id));
                        }
                        id
                    }
                };
                let slot = &mut self.slots[id];
                let place = if scope == Scope::Accepted { &mut slot.accepted } else { &mut slot.own };
                match place {
                    None => *place = Some(k),
                    Some(other) if *other != k => {
                        let first = self.terms[*other].term.clone();
                        self.notes
                            .push(format!("\"{form}\" names both \"{first}\" and \"{}\"; it is read as the first", self.terms[k].term));
                    }
                    _ => {}
                }
            }
        }
    }

    /// The terms a text names, longest first, left to right, none overlapping.
    pub fn find(&self, t: &Toks) -> Vec<Hit> {
        let n = t.parts.len();
        let mut taken = vec![false; n];
        let mut hits = vec![];
        if !self.cased.is_empty() {
            let mut k = 0;
            while k < n {
                let c = t.parts[k].compound;
                let end = (k..n).take_while(|&j| t.parts[j].compound == c).last().unwrap_or(k) + 1;
                let raw = t.compounds[c].as_str();
                let id = self.cased.get(raw).or_else(|| acronym(raw).and_then(|a| self.cased.get(a.as_str())));
                if let Some(&id) = id {
                    taken[k..end].iter_mut().for_each(|x| *x = true);
                    hits.push(Hit { slot: self.slots[id], start: k, len: end - k });
                }
                k = end;
            }
        }
        let mut i = 0;
        while i < n {
            let best = (!taken[i]).then(|| self.phrases.get(&t.parts[i].key)).flatten().and_then(|forms| {
                forms
                    .iter()
                    .filter(|(keys, _)| {
                        i + keys.len() <= n && keys.iter().enumerate().all(|(k, w)| !taken[i + k] && t.parts[i + k].key == *w)
                    })
                    .max_by_key(|(keys, _)| keys.len())
            });
            match best {
                Some((keys, id)) => {
                    hits.push(Hit { slot: self.slots[*id], start: i, len: keys.len() });
                    i += keys.len();
                }
                None => i += 1,
            }
        }
        hits.sort_by_key(|h| h.start);
        hits
    }

    /// The terms a whole phrase names, if it is exactly one term.
    pub fn exactly(&self, phrase: &str) -> Option<Slot> {
        let t = toks(phrase);
        let hits = self.find(&t);
        match hits.as_slice() {
            [h] if h.len == t.parts.len() => Some(h.slot),
            _ => None,
        }
    }

    /// Records, for each term a document uses, the first sentences that use it.
    pub fn add_uses(&mut self, doc: &Document) {
        for s in doc.sentences.iter().filter(|s| s.env != EnvClass::Quote) {
            let text = clip(&s.text);
            for h in self.find(&toks(&s.text)) {
                for k in h.slot.each() {
                    let t = &mut self.terms[k];
                    if t.uses.len() < MAX_USES && text != t.definition && !t.uses.contains(&text) {
                        t.uses.push(text.clone());
                    }
                }
            }
        }
    }

    /// Joins terms: by what each definition, sense and recorded use names, by stated
    /// relations, and by one term's words holding another's.
    pub fn link(&mut self) {
        let n = self.terms.len();
        let mut near = vec![BTreeSet::new(); n];
        let mut holds = vec![false; n];
        for k in 0..n {
            let t = &self.terms[k];
            let texts = std::iter::once(&t.definition).chain(t.senses.iter().map(|s| &s.meaning)).chain(&t.uses);
            let mut others: Vec<usize> = texts.flat_map(|x| self.find(&toks(x))).flat_map(|h| h.slot.each()).collect();
            others.extend(t.related.iter().filter_map(|r| self.exactly(r)).flat_map(Slot::each));
            for form in std::iter::once(&t.term).chain(&t.also) {
                let parts = toks(form).parts;
                for len in 1..parts.len() {
                    for at in 0..=parts.len() - len {
                        let key = format!("P:{}", parts[at..at + len].iter().map(|p| p.key.as_str()).collect::<Vec<_>>().join(" "));
                        if let Some(&id) = self.ids.get(&key) {
                            holds[k] = true;
                            others.extend(self.slots[id].each());
                        }
                    }
                }
            }
            for o in others {
                if o != k {
                    near[k].insert(o);
                    near[o].insert(k);
                }
            }
        }
        self.near = near;
        self.holds = holds;
        self.meanings.clear();
        self.used_with.clear();
        for t in &self.terms {
            let own: BTreeSet<String> = std::iter::once(&t.term).chain(&t.also).flat_map(|f| content(&toks(f))).collect();
            let words = |text: &str| -> BTreeSet<String> { content(&toks(text)).difference(&own).cloned().collect() };
            let meanings = if t.senses.is_empty() {
                vec![(None, words(&t.definition))]
            } else {
                t.senses.iter().enumerate().map(|(i, s)| (Some(i), words(&s.meaning))).collect()
            };
            self.meanings.push(meanings);
            self.used_with.push(t.uses.iter().map(|u| words(u)).collect());
        }
    }

    /// Whether a sentence uses a word as the term, decided by the words it shares with
    /// what the graph says the term means (the simplified Lesk rule). One shared content
    /// word with a meaning is enough; a recorded sentence of use must share two. The
    /// meaning that shares most is the sense the use is read in.
    pub fn reading(&self, k: usize, words: &BTreeSet<String>) -> Option<Reading> {
        let shared = |m: &BTreeSet<String>| -> Vec<String> { m.intersection(words).cloned().collect() };
        let mut best: Option<Reading> = None;
        for (sense, m) in &self.meanings[k] {
            let s = shared(m);
            if !s.is_empty() && best.as_ref().is_none_or(|b| s.len() > b.shared.len()) {
                best = Some(Reading { sense: *sense, shared: s });
            }
        }
        best.or_else(|| {
            self.used_with[k].iter().map(shared).filter(|s| s.len() >= 2).max_by_key(Vec::len).map(|s| Reading { sense: None, shared: s })
        })
    }

    pub fn scope(&self, k: usize) -> Scope {
        self.terms[k].scope.unwrap_or(Scope::Accepted)
    }

    /// Short forms the audience holds: an acronym check need not ask for their expansion.
    pub fn accepted_short_forms(&self) -> impl Iterator<Item = &str> {
        self.cased.iter().filter(|(_, &id)| self.slots[id].accepted.is_some()).map(|(f, _)| f.as_str())
    }

    /// Pairs of terms each of whose definitions names the other.
    pub fn circular(&self) -> Vec<(String, String)> {
        let names =
            |k: usize| -> BTreeSet<usize> { self.find(&toks(&self.terms[k].definition)).into_iter().flat_map(|h| h.slot.each()).collect() };
        let named: Vec<BTreeSet<usize>> = (0..self.terms.len()).map(names).collect();
        let mut out = vec![];
        for a in 0..self.terms.len() {
            for &b in named[a].iter().filter(|&&b| b > a) {
                if named[b].contains(&a) {
                    out.push((self.terms[a].term.clone(), self.terms[b].term.clone()));
                }
            }
        }
        out
    }
}

/// What `martial terms` is asked to build.
#[derive(Clone, Debug)]
pub struct BuildRequest {
    pub sources: Vec<PathBuf>,
    /// Documents read only for sentences that use the terms.
    pub uses_from: Vec<PathBuf>,
    pub scope: Scope,
    pub name: Option<String>,
}

#[derive(Clone, Debug, Serialize)]
pub struct Built {
    #[serde(flatten)]
    pub file: TermFile,
    #[serde(skip)]
    pub summary: Vec<String>,
}

/// Builds a graph from glossaries, term lists, N-Triples and documents.
pub fn build(req: &BuildRequest) -> Result<Built, String> {
    if req.sources.is_empty() {
        return Err("terms needs at least one SOURCE".into());
    }
    let inputs: Vec<Input> = req.sources.iter().map(|p| Input { path: p.clone(), scope: req.scope }).collect();
    let mut g = Graph::load(&inputs)?;
    let mut read = 0;
    for p in &req.uses_from {
        for path in expand(p, &["md", "markdown", "tex", "ltx"])? {
            let (doc, _) = crate::read_document(Some(&path), None, None, None)?;
            g.add_uses(&doc);
            read += 1;
        }
    }
    g.link();
    let count = |s: Scope| g.terms.iter().filter(|t| t.scope == Some(s)).count();
    let edges = g.near.iter().map(BTreeSet::len).sum::<usize>() / 2;
    let mut summary = vec![format!(
        "{} term(s): {} accepted, {} own; {} with a definition, {} with a recorded use; {} join(s)",
        g.terms.len(),
        count(Scope::Accepted),
        count(Scope::Own),
        g.terms.iter().filter(|t| !t.definition.is_empty()).count(),
        g.terms.iter().filter(|t| !t.uses.is_empty()).count(),
        edges
    )];
    if read > 0 {
        summary.push(format!("{read} further document(s) read for uses"));
    }
    let several: Vec<&str> = g.terms.iter().filter(|t| t.senses.len() > 1).map(|t| t.term.as_str()).collect();
    if !several.is_empty() {
        summary.push(format!("{} term(s) with several senses: {}", several.len(), several.join(", ")));
    }
    let circular = g.circular();
    if !circular.is_empty() {
        let pairs: Vec<String> = circular.iter().map(|(a, b)| format!("{a} / {b}")).collect();
        summary.push(format!("{} pair(s) whose definitions name each other: {}", pairs.len(), pairs.join(", ")));
    }
    if !g.everyday.is_empty() {
        summary.push(format!("{} term(s) are everyday words and cannot be matched in a text: {}", g.everyday.len(), g.everyday.join(", ")));
    }
    summary.extend(g.notes.iter().cloned());
    Ok(Built { file: TermFile { version: VERSION.into(), name: req.name.clone().unwrap_or_default(), terms: g.terms }, summary })
}

#[cfg(test)]
mod tests {
    use super::*;

    fn graph(terms: &[(&str, Scope, &str)]) -> Graph {
        let mut g = Graph::default();
        for (t, s, d) in terms {
            let (term, also) = split_short(t);
            g.add(Term { term, also, scope: Some(*s), definition: d.to_string(), ..Default::default() }, None);
        }
        g.index();
        g.link();
        g
    }

    fn found(g: &Graph, text: &str) -> Vec<String> {
        let t = toks(text);
        g.find(&t).iter().map(|h| t.parts[h.start..h.start + h.len].iter().map(|p| p.low.as_str()).collect::<Vec<_>>().join(" ")).collect()
    }

    #[test]
    fn words_plurals_possessives_and_code() {
        let t = toks("The engine's stages, `stage` and DCAT-AP profiles.");
        let low: Vec<&str> = t.parts.iter().map(|p| p.low.as_str()).collect();
        assert_eq!(low, ["the", "engine", "stages", "and", "dcat", "ap", "profiles"]);
        assert_eq!(t.parts[2].key, "stage");
        assert!(t.compounds.contains(&"DCAT-AP".to_string()));
        assert_eq!(singular("classes"), "class");
        assert_eq!(singular("entries"), "entry");
        assert_eq!(singular("this"), "this");
    }

    #[test]
    fn the_longest_term_wins_and_capitals_count_for_short_forms() {
        let g = graph(&[
            ("stage", Scope::Own, ""),
            ("stage key", Scope::Own, ""),
            ("Resource Description Framework (RDF)", Scope::Accepted, ""),
            ("IT", Scope::Accepted, ""),
        ]);
        assert_eq!(found(&g, "A stage key names two stages; it reads RDF, not rdf."), ["stage key", "stages", "rdf"]);
        assert_eq!(found(&g, "The resource description frameworks."), ["resource description frameworks"]);
        assert!(g.accepted_short_forms().any(|f| f == "RDF"));
    }

    #[test]
    fn definitions_join_terms_and_everyday_words_are_set_aside() {
        let g = graph(&[
            ("bridge", Scope::Own, "The lowering and the reading for one engine."),
            ("lowering", Scope::Own, "What a bridge writes for an engine."),
            ("engine", Scope::Own, "A separate analysis program."),
            ("one", Scope::Own, "A single thing."),
            ("stage key", Scope::Own, ""),
            ("stage", Scope::Own, ""),
        ]);
        let k = |name: &str| g.terms.iter().position(|t| t.term == name).unwrap();
        assert!(g.near[k("bridge")].contains(&k("lowering")) && g.near[k("bridge")].contains(&k("engine")));
        assert_eq!(g.everyday, ["one"]);
        assert!(found(&g, "one engine").len() == 1);
        assert!(g.holds[k("stage key")] && !g.holds[k("stage")]);
        assert_eq!(g.circular(), [("bridge".to_string(), "lowering".to_string())]);
    }

    #[test]
    fn a_glossary_table_gives_terms_meanings_and_senses() {
        let md = "| Term | Meaning | Defined |\n|---|---|---|\n| **act** | One statement of a holder. | D2.1 |\n\n\
                  | Word | here | there |\n|---|---|---|\n| **stage** | a whole number | — |\n| **item** | — | a vertex |\n\n\
                  - **Bridge**: an adapter between\n  the record and one engine.\n- **Stage.** Three engines number something.\n";
        let mut out = vec![];
        harvest_markdown(md, "g.md", &mut out);
        let got: Vec<(&str, &str, usize)> = out.iter().map(|t| (t.term.as_str(), t.definition.as_str(), t.senses.len())).collect();
        assert_eq!(
            got,
            [
                ("act", "One statement of a holder.", 0),
                ("stage", "a whole number", 1),
                ("item", "a vertex", 1),
                ("Bridge", "an adapter between the record and one engine.", 0)
            ]
        );
        assert_eq!(out[0].source, "g.md:3");
        assert_eq!(out[2].senses[0].context, "there");
    }

    #[test]
    fn lists_triples_and_glossary_packages() {
        let mut out = vec![];
        harvest_list("# comment\nminimum cut (min-cut): a partition of least weight\nvertex\n", "v.txt", &mut out);
        assert_eq!(
            (out[0].term.as_str(), out[0].also.clone(), out[1].term.as_str()),
            ("minimum cut", vec!["min-cut".to_string()], "vertex")
        );
        let nt = "<http://x/a> <http://www.w3.org/2004/02/skos/core#prefLabel> \"minimum cut\"@en .\n\
                  <http://x/a> <http://www.w3.org/2004/02/skos/core#prefLabel> \"Minimalschnitt\"@de .\n\
                  <http://x/a> <http://www.w3.org/2004/02/skos/core#altLabel> \"min-cut\" .\n\
                  <http://x/a> <http://www.w3.org/2004/02/skos/core#definition> \"A \\\"cut\\\" of least weight.\"@en .\n\
                  <http://x/a> <http://www.w3.org/2004/02/skos/core#broader> <http://x/b> .\n\
                  <http://x/b> <http://www.w3.org/2000/01/rdf-schema#label> \"cut\" .\n";
        let mut out = vec![];
        harvest_nt(nt, "v.nt", &mut out);
        assert_eq!(out.len(), 2);
        assert_eq!((out[0].term.as_str(), out[0].also.clone()), ("minimum cut", vec!["min-cut".to_string()]));
        assert_eq!(out[0].definition, "A \"cut\" of least weight.");
        assert_eq!(out[0].related, ["cut"]);
        let mut out = vec![];
        harvest_latex(
            "\\newacronym{rdf}{RDF}{Resource Description Framework}\n\\newglossaryentry{cut}{name={minimum cut}, description={a cut of least weight}}\n",
            "p.tex",
            &mut out,
        );
        assert_eq!((out[0].term.as_str(), out[0].also.clone()), ("Resource Description Framework", vec!["RDF".to_string()]));
        assert_eq!(
            (out[1].term.as_str(), out[1].definition.as_str(), out[1].source.as_str()),
            ("minimum cut", "a cut of least weight", "p.tex:2")
        );
    }

    #[test]
    fn defining_sentences_and_expansions() {
        assert!(defining("A bridge is an adapter between the record and one engine.", "bridge", EnvClass::None));
        assert!(defining("We call such a set a side.", "side", EnvClass::None));
        assert!(defining("Stage.", "stage", EnvClass::None));
        assert!(!defining("The bridge then reads the answer.", "bridge", EnvClass::None));
        assert!(introduces("The documents call these adapters bridges.", "bridge"));
        assert!(introduces("An engine is a separate analysis program.", "engine"));
        assert!(!introduces("The stage is passed to the cut engine.", "stage"));
        assert!(!introduces("It reads the record at one stage.", "stage"));
        assert!(defining("The bridge then reads the answer.", "bridge", EnvClass::Definition));
        assert_eq!(
            expansion("It reads the Resource Description Framework (RDF).", "RDF").as_deref(),
            Some("Resource Description Framework")
        );
        assert_eq!(expansion("RDF (Resource Description Framework) is read.", "RDF").as_deref(), Some("Resource Description Framework"));
        assert_eq!(expansion("It reads the format (RDF).", "RDF"), None);
        assert_eq!(
            expansion("driven through Standardization in Lab Automation (SiLA)", "SiLA").as_deref(),
            Some("Standardization in Lab Automation")
        );
        assert_eq!(
            expansion("the Elementary Multiperspective Material Ontology (EMMO)", "EMMO").as_deref(),
            Some("Elementary Multiperspective Material Ontology")
        );
    }
}
