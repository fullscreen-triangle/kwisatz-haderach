//! What the tables of a text show, said in sentences.
//!
//! A table is read from Markdown, LaTeX, CSV, TSV, HTML, rows of JSON or the data of a
//! view spec. Its cells are read as intervals, its columns are typed, and statements
//! about its rows are written, each tested against every row. The sentences of the text
//! that are about a table are read as claims and tested the same way.
//!
//! This is a port of the Python reference `ndombolo.numbers`, and it is held to that
//! reference by the vectors in `tests/fixtures/numbers`: the same file and the same
//! question give the same answer, as JSON. Like the reference it reads one character at
//! a time, by code point, and uses no pattern library.

pub mod cells;
pub mod read;
pub mod say;

use std::path::{Path, PathBuf};

use serde_json::{Map, Value};

pub use read::format_of;

/// The name of the answer's format.
pub const FORMAT: &str = "numbers/0";

/// How many statements of a table are given when all are not asked for.
pub const LIMIT: usize = 12;

/// The formats a text may be given in.
pub const FORMATS: &[&str] = &["md", "tex", "csv", "tsv", "html", "json", "spec"];

/// What to read. Either `path` or `text` is given.
#[derive(Clone, Debug, Default)]
pub struct Request {
    /// A file.
    pub path: Option<PathBuf>,
    /// Text given directly. `name` then names it; without one it is called `<stdin>`.
    pub text: Option<String>,
    pub name: Option<String>,
    /// For `text`: the folder a LaTeX text's `\input` files are looked for in.
    pub base: Option<PathBuf>,
    /// One of `FORMATS`. `None` takes the format from the file's name.
    pub format: Option<String>,
    /// What is asked of the tables. Empty asks each table its own caption.
    pub question: String,
    /// Term objects: `{"term", "definition", "short"?}`.
    pub terms: Vec<Value>,
    /// Every statement instead of the first `LIMIT`.
    pub all: bool,
}

/// Helpers that read a text by code point the way the reference does: slices that give
/// nothing past the end, searches from a place, and Python's idea of white space.
pub(crate) mod chars {
    /// Python's `str.isspace` for one character: Unicode white space and the four
    /// separators U+001C to U+001F.
    pub fn is_space(c: char) -> bool {
        c.is_whitespace() || ('\u{1c}'..='\u{1f}').contains(&c)
    }

    /// Python's `str.isalpha` for one character, as nearly as the standard library says
    /// it: a letter, and not a numeral written with letters such as `Ⅳ`.
    pub fn is_alpha(c: char) -> bool {
        c.is_alphabetic() && !c.is_numeric()
    }

    /// Python's `str.isdigit` for one character, as nearly as the standard library says
    /// it: a digit, and neither a numeral written with letters nor a fraction.
    pub fn is_digit(c: char) -> bool {
        c.is_numeric() && !c.is_alphabetic() && !matches!(c, '\u{bc}'..='\u{be}' | '\u{2150}'..='\u{215f}' | '\u{2189}')
    }

    pub fn strip(s: &str) -> &str {
        s.trim_matches(is_space)
    }

    pub fn lstrip(s: &str) -> &str {
        s.trim_start_matches(is_space)
    }

    /// Python's `str.split()` with no argument.
    pub fn split_ws(s: &str) -> impl Iterator<Item = &str> {
        s.split(is_space).filter(|part| !part.is_empty())
    }

    /// A text with every run of white space as one space, and none at its ends.
    pub fn squeeze(s: &str) -> String {
        split_ws(s).collect::<Vec<_>>().join(" ")
    }

    pub fn chars(s: &str) -> Vec<char> {
        s.chars().collect()
    }

    pub fn text(s: &[char]) -> String {
        s.iter().collect()
    }

    /// `s[a:b]`: nothing past the end, and nothing when `a` is not before `b`.
    pub fn sl(s: &[char], a: usize, b: usize) -> &[char] {
        let b = b.min(s.len());
        if a >= b {
            &[]
        } else {
            &s[a..b]
        }
    }

    /// `s[i:i + 1]`.
    pub fn ch(s: &[char], i: usize) -> Option<char> {
        s.get(i).copied()
    }

    pub fn strip_c(s: &[char]) -> &[char] {
        let a = s.iter().take_while(|c| is_space(**c)).count();
        let b = s.len() - s[a..].iter().rev().take_while(|c| is_space(**c)).count();
        &s[a..b]
    }

    /// `s.startswith(pat, at)`.
    pub fn starts(s: &[char], pat: &str, at: usize) -> bool {
        at <= s.len() && pat.chars().enumerate().all(|(k, p)| s.get(at + k) == Some(&p))
    }

    /// `s.find(pat, start, end)`.
    pub fn find_in(s: &[char], pat: &str, start: usize, end: usize) -> Option<usize> {
        let p: Vec<char> = pat.chars().collect();
        let end = end.min(s.len());
        if start > end || p.len() > end - start {
            return None;
        }
        (start..=end - p.len()).find(|&i| s[i..i + p.len()] == p[..])
    }

    /// `s.find(pat, start)`.
    pub fn find(s: &[char], pat: &str, start: usize) -> Option<usize> {
        find_in(s, pat, start, s.len())
    }

    /// `s.rfind(pat, start, end)`.
    pub fn rfind_in(s: &[char], pat: &str, start: usize, end: usize) -> Option<usize> {
        let p: Vec<char> = pat.chars().collect();
        let end = end.min(s.len());
        if start > end || p.len() > end - start {
            return None;
        }
        (start..=end - p.len()).rev().find(|&i| s[i..i + p.len()] == p[..])
    }
}

/// Reads a file as UTF-8, with every line end as `\n`, as Python's `read_text` gives it.
fn read_file(path: &Path) -> Result<String, String> {
    let text = std::fs::read_to_string(path).map_err(|e| format!("cannot read {}: {e}", path.display()))?;
    Ok(if text.contains('\r') { text.replace("\r\n", "\n").replace('\r', "\n") } else { text })
}

/// Reads the terms of a term graph as `martial terms` writes it (`martial-terms/v0`).
pub fn load_terms(path: &Path) -> Result<Vec<Value>, String> {
    let data: Value = serde_json::from_str(&read_file(path)?).map_err(|e| format!("{}: {e}", path.display()))?;
    let terms = data.get("terms").and_then(Value::as_array).cloned().unwrap_or_default();
    Ok(terms.into_iter().filter(Value::is_object).collect())
}

/// Reads a text of JSON as `serde_json` does, and then reads its numbers again from the
/// text, each to the nearest number a machine holds, as Python does. `serde_json` reads a
/// number of seventeen digits to a neighbour of it often enough, and the neighbour is
/// then written with other digits in a cell.
pub(crate) fn exact(source: &str) -> Result<Value, String> {
    let plain: Value = serde_json::from_str(source).map_err(|e| e.to_string())?;
    let mut at = 0;
    Ok(exact_value(source.as_bytes(), &mut at).unwrap_or(plain))
}

/// Reads one value of a text that is known to be JSON. `None` where the text is not what
/// was expected; the caller then keeps what `serde_json` read.
fn exact_value(s: &[u8], at: &mut usize) -> Option<Value> {
    let blank = |at: &mut usize| {
        while matches!(s.get(*at), Some(b' ' | b'\t' | b'\n' | b'\r')) {
            *at += 1;
        }
    };
    let word = |at: &mut usize| -> Option<String> {
        let start = *at;
        *at += 1;
        while *s.get(*at)? != b'"' {
            *at += if s[*at] == b'\\' { 2 } else { 1 };
        }
        *at += 1;
        serde_json::from_slice(s.get(start..*at)?).ok()
    };
    blank(at);
    match *s.get(*at)? {
        b'{' => {
            *at += 1;
            let mut map = Map::new();
            loop {
                blank(at);
                match *s.get(*at)? {
                    b'}' => break,
                    b',' => *at += 1,
                    _ => {
                        let key = word(at)?;
                        blank(at);
                        *at += 1; // the colon
                        map.insert(key, exact_value(s, at)?);
                    }
                }
            }
            *at += 1;
            Some(Value::Object(map))
        }
        b'[' => {
            *at += 1;
            let mut list = vec![];
            loop {
                blank(at);
                match *s.get(*at)? {
                    b']' => break,
                    b',' => *at += 1,
                    _ => list.push(exact_value(s, at)?),
                }
            }
            *at += 1;
            Some(Value::Array(list))
        }
        b'"' => word(at).map(Value::String),
        b't' => {
            *at += 4;
            Some(Value::Bool(true))
        }
        b'f' => {
            *at += 5;
            Some(Value::Bool(false))
        }
        b'n' => {
            *at += 4;
            Some(Value::Null)
        }
        _ => {
            let start = *at;
            while matches!(s.get(*at), Some(b'-' | b'+' | b'.' | b'e' | b'E' | b'0'..=b'9')) {
                *at += 1;
            }
            let written = std::str::from_utf8(s.get(start..*at)?).ok()?;
            if let Ok(whole) = written.parse::<u64>() {
                return Some(whole.into());
            }
            if let Ok(whole) = written.parse::<i64>() {
                return Some(whole.into());
            }
            serde_json::Number::from_f64(written.parse().ok()?).map(Value::Number)
        }
    }
}

/// Python's truth of a value of JSON.
pub(crate) fn truthy(v: &Value) -> bool {
    match v {
        Value::Null => false,
        Value::Bool(b) => *b,
        Value::Number(n) => n.as_f64().is_some_and(|f| f != 0.0),
        Value::String(s) => !s.is_empty(),
        Value::Array(a) => !a.is_empty(),
        Value::Object(o) => !o.is_empty(),
    }
}

/// Python's `str` of a value of JSON, for the values a name may be given as.
pub(crate) fn shown(v: &Value) -> String {
    match v {
        Value::Null => "None".into(),
        Value::Bool(true) => "True".into(),
        Value::Bool(false) => "False".into(),
        Value::String(s) => s.clone(),
        Value::Number(n) if n.is_f64() => read::written(n.as_f64().unwrap_or(0.0)),
        other => other.to_string(),
    }
}

/// Follows a JSON Pointer into a document.
fn pointed<'a>(data: &'a Value, pointer: &str) -> Result<&'a Value, String> {
    let mut data = data;
    for part in pointer.split('/').skip(1) {
        let part = part.replace("~1", "/").replace("~0", "~");
        let missing = || format!("the pointer {pointer} leads nowhere at {part}");
        data = match data {
            Value::Array(list) => {
                let at: i64 = chars::strip(&part).parse().map_err(|_| missing())?;
                let at = if at < 0 { at + list.len() as i64 } else { at };
                usize::try_from(at).ok().and_then(|k| list.get(k)).ok_or_else(missing)?
            }
            Value::Object(map) => map.get(&part).ok_or_else(missing)?,
            _ => return Err(missing()),
        };
    }
    Ok(data)
}

/// Reads the table a view spec names as its data: `data.values`, or `data.url` as a file
/// beside the spec.
fn spec_data(spec: &Map<String, Value>, base: &Path, name: &str) -> Result<read::Raw, String> {
    let Some(data) = spec.get("data").and_then(Value::as_object) else {
        return Err(format!("{name} names no data"));
    };
    if let Some(values) = data.get("values").filter(|v| v.is_array()) {
        return Ok(read::read_rows(values, name)?.remove(0));
    }
    let url = match data.get("url").and_then(Value::as_str) {
        Some(url) if !url.contains("://") => url,
        _ => return Err(format!("{name} names data that is not a file beside it")),
    };
    let fmt = match data.get("format") {
        Some(f) if truthy(f) => shown(f),
        _ => format_of(url).to_string(),
    };
    let text = read_file(&base.join(url))?;
    if fmt == "json" {
        let whole = exact(&text).map_err(|e| format!("{url}: {e}"))?;
        let pointer = data.get("pointer").and_then(Value::as_str).unwrap_or("");
        return Ok(read::read_rows(pointed(&whole, pointer)?, url)?.remove(0));
    }
    let mut found = read::read_text(&text, if fmt == "tsv" { "tsv" } else { "csv" }, url, None)?;
    if found.is_empty() {
        return Err(format!("{url} holds no rows"));
    }
    Ok(found.remove(0))
}

/// Reads a file, or a text, and says what its tables show.
///
/// The answer is in the format `numbers/0`: the tables, each with its columns as read,
/// its statements in order, what it is taken to say, and the sentences about it read as
/// claims; and how many of those claims a row goes against.
pub fn answer(req: &Request) -> Result<Value, String> {
    let (text, name, base) = match (&req.path, &req.text) {
        (path, Some(text)) => {
            let named = path.as_deref().and_then(Path::file_name).map(|n| n.to_string_lossy().into_owned());
            let name = req.name.clone().or(named).unwrap_or_else(|| "<stdin>".into());
            let base = req.base.clone().or_else(|| path.as_deref().and_then(Path::parent).map(Path::to_path_buf));
            (text.clone(), name, base)
        }
        (Some(path), None) => {
            let name = path.file_name().map(|n| n.to_string_lossy().into_owned()).unwrap_or_default();
            (read_file(path)?, name, Some(path.parent().map(Path::to_path_buf).unwrap_or_default()))
        }
        (None, None) => return Err("give a file path or text".into()),
    };
    let fmt = req.format.clone().filter(|f| !f.is_empty()).unwrap_or_else(|| format_of(&name).to_string());
    let limit = if req.all { 0 } else { LIMIT };
    if fmt == "spec" {
        let spec = exact(&text).map_err(|e| format!("{name}: {e}"))?;
        let (Some(spec), Some(base)) = (spec.as_object(), base.as_deref()) else {
            return Err("a view spec is read from a file, so that its data can be found beside it".into());
        };
        let raw = spec_data(spec, base, &name)?;
        return Ok(say::views(spec, &raw, &name, &req.terms, limit));
    }
    let raws = read::read_text(&text, &fmt, &name, base.as_deref())?;
    Ok(say::convert(&raws, &name, &req.question, &req.terms, limit))
}

/// Writes an answer as lines for a person.
pub fn render(answer: &Value) -> String {
    let text = |v: &Value| v.as_str().unwrap_or("").to_string();
    let list = |v: &Value| v.as_array().cloned().unwrap_or_default();
    let mut lines: Vec<String> = vec![];
    let tables = list(&answer["tables"]);
    for table in &tables {
        let title = [&table["caption"], &table["heading"]].into_iter().map(text).find(|t| !t.is_empty());
        lines.push(format!("{}  {}", text(&table["at"]), title.unwrap_or_else(|| "a table".into())));
        let rows = table["rows"].as_u64().unwrap_or(0);
        let selection = text(&table["selection"]);
        lines.push(if selection != "none" {
            format!("  {rows} rows; asked by {selection}")
        } else {
            format!("  {rows} rows; nothing asked, so the first statements are given")
        });
        let says: Vec<String> = list(&table["says"]).iter().map(text).collect();
        lines.extend(says.iter().map(|said| format!("  says: {said}")));
        let kept = table["kept"].as_u64().unwrap_or(0) as usize;
        if kept == 0 {
            lines.push("  no statement of the kinds this program reads holds for these rows".into());
        }
        let statements = list(&table["statements"]);
        for s in &statements {
            if !says.contains(&text(&s["text"])) {
                lines.push(format!("    [{}] {}", text(&s["kind"]), text(&s["text"])));
            }
        }
        if kept > statements.len() {
            lines.push(format!("    … {} more with --all", kept - statements.len()));
        }
        for claim in list(&table["claims"]) {
            let line = format!(
                "  {}: “{}” read as: {}. {}",
                text(&claim["verdict"]),
                text(&claim["sentence"]),
                text(&claim["reads_as"]),
                text(&claim["why"])
            );
            lines.push(line.trim_end_matches(chars::is_space).to_string());
        }
        lines.extend(list(&table["notes"]).iter().map(|note| format!("  note: {}", text(note))));
        lines.push(String::new());
    }
    if tables.is_empty() {
        lines.push(format!("{}: no table was found", text(&answer["file"])));
    }
    lines.join("\n") + "\n"
}
