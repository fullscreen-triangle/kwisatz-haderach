//! A cell of a table read as a quantity.
//!
//! A quantity is an interval. A plain number is an interval of one point, `97.4 ± 1.9` is
//! the interval from 95.5 to 99.3, `> 99` has no upper end and `12–15` is what it says.
//! Two quantities are then compared in three ways and never two: one is certainly
//! greater, they are certainly equal, or the record does not order them.

use super::chars::{ch, chars, is_alpha, sl, starts, strip, strip_c, text};

pub const INF: f64 = f64::INFINITY;

/// What a cell holds when nothing was recorded.
const BLANKS: &[&str] =
    &["", "-", "\u{2013}", "\u{2014}", "n/a", "na", "n.a.", "nd", "n.d.", "none", "null", "nan", "?", "\u{2026}", "..."];

/// Units that may follow a number with no space between.
const ATTACHED: &[&str] = &["%", "\u{2030}", "\u{b0}C", "\u{b0}"];

const BOUNDS: &[(&str, char)] =
    &[(">=", '>'), ("\u{2265}", '>'), (">", '>'), ("<=", '<'), ("\u{2264}", '<'), ("<", '<'), ("~", '~'), ("\u{2248}", '~')];

/// The marks that join two numbers, each with whether it gives a deviation (or else a range).
const JOINS: &[(&str, bool)] =
    &[("\u{b1}", true), ("+/-", true), ("+-", true), ("\u{2013}", false), ("\u{2014}", false), ("..", false), ("to ", false)];

/// What one cell records of a number.
#[derive(Clone, Debug, PartialEq)]
pub struct Quantity {
    /// The least value the cell allows.
    pub lo: f64,
    /// The greatest value the cell allows.
    pub hi: f64,
    /// The unit written in the cell, or an empty text.
    pub unit: String,
    /// The cell as it was written.
    pub text: String,
}

impl Quantity {
    /// Whether the cell records one value and not a span.
    pub fn point(&self) -> bool {
        self.lo == self.hi
    }
}

/// Says whether a cell records nothing.
pub fn is_blank(cell: &str) -> bool {
    BLANKS.contains(&strip(cell).to_lowercase().as_str())
}

fn digit(c: char) -> bool {
    c.is_ascii_digit()
}

fn skip(s: &[char], mut i: usize) -> usize {
    while i < s.len() && s[i] == ' ' {
        i += 1;
    }
    i
}

/// Reads a number at `i`. Gives its value, where it ends, and whether it is written as a whole number.
fn number(s: &[char], i: usize) -> Option<(f64, usize, bool)> {
    let n = s.len();
    let mut j = i;
    if j < n && matches!(s[j], '+' | '-') {
        j += 1;
    }
    let start = j;
    while j < n && digit(s[j]) {
        j += 1;
    }
    let whole = j - start;
    if (1..=3).contains(&whole) {
        // 1,234,567: groups of three digits, each after a comma
        while ch(s, j) == Some(',') && sl(s, j + 1, j + 4).len() == 3 && sl(s, j + 1, j + 4).iter().all(|&c| digit(c)) {
            if digit(ch(s, j + 4).unwrap_or(' ')) {
                break;
            }
            j += 4;
        }
    }
    let mut plain = true;
    if j + 1 < n && s[j] == '.' && digit(s[j + 1]) {
        plain = false;
        j += 1;
        while j < n && digit(s[j]) {
            j += 1;
        }
    } else if whole == 0 {
        return None;
    }
    if j < n && matches!(s[j], 'e' | 'E') {
        let mut k = j + 1;
        if k < n && matches!(s[k], '+' | '-') {
            k += 1;
        }
        if k < n && digit(s[k]) {
            while k < n && digit(s[k]) {
                k += 1;
            }
            plain = false;
            j = k;
        }
    }
    let written: String = s[i..j].iter().filter(|&&c| c != ',').collect();
    let value: f64 = written.parse().ok()?;
    Some((value, j, plain && !matches!(ch(s, i), Some('+' | '-'))))
}

/// Reads what follows a number as a unit. `None` when it is something else.
fn unit(rest: &[char]) -> Option<String> {
    let r = strip_c(rest);
    if r.is_empty() {
        return Some(String::new());
    }
    let shown = text(r);
    if ATTACHED.contains(&shown.as_str()) {
        return Some(shown);
    }
    if rest.first() != Some(&' ') || r.len() > 10 || r.contains(&' ') {
        return None;
    }
    if !(is_alpha(r[0]) || matches!(r[0], '\u{b5}' | '\u{b0}' | '\u{c5}' | '%' | '\u{2030}')) {
        return None;
    }
    Some(shown)
}

/// Reads a cell, already cleaned of markup, as a quantity. `None` when the cell is not a
/// number of a form this reader knows.
pub fn parse(cell: &str) -> Option<Quantity> {
    let written = strip(cell);
    let s: Vec<char> = chars(written)
        .into_iter()
        .map(|c| match c {
            '\u{2212}' => '-',
            '\u{a0}' | '\u{2009}' | '\u{202f}' => ' ',
            c => c,
        })
        .collect();
    if s.is_empty() {
        return None;
    }
    let (mut i, mut bound) = (0, None);
    for (mark, kind) in BOUNDS {
        if starts(&s, mark, 0) {
            (bound, i) = (Some(*kind), mark.chars().count());
            break;
        }
    }
    let (a, end, a_whole) = number(&s, skip(&s, i))?;
    i = end;
    let (mut lo, mut hi) = (a, a);
    let at = skip(&s, i);
    if bound.is_none() {
        let mut joined = false;
        for (mark, deviation) in JOINS {
            if !starts(&s, mark, at) {
                continue;
            }
            let Some((b, end, _)) = number(&s, skip(&s, at + mark.chars().count())) else {
                continue;
            };
            if *deviation {
                if b < 0.0 {
                    return None;
                }
                (lo, hi) = (a - b, a + b);
            } else {
                if a > b {
                    return None;
                }
                (lo, hi) = (a, b);
            }
            (i, joined) = (end, true);
            break;
        }
        if !joined && starts(&s, "/", at) && a_whole {
            if let Some((b, end, true)) = number(&s, skip(&s, at + 1)) {
                if b != 0.0 {
                    lo = a / b;
                    hi = lo;
                    (i, joined) = (end, true);
                }
            }
        }
        if !joined && starts(&s, "-", at) && a >= 0.0 {
            if let Some((b, end, _)) = number(&s, at + 1) {
                if !matches!(ch(&s, at + 1), Some('+' | '-')) && a <= b {
                    (lo, hi) = (a, b);
                    i = end;
                }
            }
        }
    }
    let unit = unit(sl(&s, i, s.len()))?;
    match bound {
        Some('>') => hi = INF,
        Some('<') => lo = -INF,
        _ => {}
    }
    Some(Quantity { lo: lo + 0.0, hi: hi + 0.0, unit, text: written.to_string() })
}

/// Compares two quantities: `>` or `<` when one is certainly greater, `=` when both are
/// one point and the same point, and `?` when the record does not order them.
pub fn compare(a: &Quantity, b: &Quantity) -> char {
    if a.lo > b.hi {
        '>'
    } else if a.hi < b.lo {
        '<'
    } else if a.point() && b.point() && a.lo == b.lo {
        '='
    } else {
        '?'
    }
}

/// The middle of a quantity, or its one finite end when the other is open.
pub fn mid(q: &Quantity) -> f64 {
    if q.lo == -INF {
        q.hi
    } else if q.hi == INF {
        q.lo
    } else {
        (q.lo + q.hi) / 2.0
    }
}
