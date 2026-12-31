//! What a table says.
//!
//! A number in a table says nothing alone. It says something against the numbers beside
//! it, for rows that are alike in the other columns. So a table is turned into statements
//! about its rows, of a few kinds: a column that tells rows apart, columns that do not, a
//! column that rises with another, a column fixed by another, one row above another
//! wherever both were measured, and what was not recorded.
//!
//! Every statement is tested against every row before it is written. A row carries it,
//! leaves it open, or goes against it, and a statement that one row goes against is never
//! written. The statements that survive are put in order by the words of the caption, or
//! of a question, and the first of them are what the table is taken to say. Nothing here
//! is a model: the same table and the same question give the same statements.

use std::collections::{HashMap, HashSet};
use std::hash::Hash;

use serde_json::{json, Map, Value};

use super::cells::{compare, is_blank, mid, parse, Quantity, INF};
use super::chars::{chars, split_ws, strip, text};
use super::read::{sentences, Mention, Raw};
use super::{shown, truthy, FORMAT};

const STOP: &str = "a an the of and or for to in on at by with from as is are was were be been its it this that these those which \
    what how does do did show shows shown table figure each all per we our their there has have had here they them \
    one two three both more most than then not no over under about into via using used can may will";

const IDS: &[&str] = &["no", "nr", "id", "cid", "sid", "uid", "pmid", "index", "key", "entry", "run", "rank", "code"];
const DEVIATIONS: &[&str] = &["sd", "s.d.", "se", "sem", "error", "err", "uncertainty", "sigma", "\u{3c3}", "dev"];

/// The words of a question that ask for a kind of statement.
const CUES: &[(&str, &str)] = &[
    ("high", "highest largest most maximum max best top greatest peak"),
    ("low", "lowest smallest least minimum min worst bottom fewest"),
    (
        "order",
        "rise rises rising increase increases increasing grow grows fall falls falling decrease decreases decreasing \
         decline declines drop drops trend correlate correlates correlation scales monotone follows tracks",
    ),
    ("same", "same equal identical constant unchanged invariant alike"),
    (
        "apart",
        "separate separates separated distinguish distinguishes differ differs difference different apart \
         discriminate discriminates",
    ),
    ("compare", "than versus vs compare compares compared comparison against higher lower greater smaller exceeds outperforms"),
    ("spread", "range ranges vary varies variation spread effect change changes across span spans"),
    ("blank", "missing absent unreported unknown undetermined blank refused refusal"),
    ("fixed", "fixed determines determined depends dependence function"),
    ("count", "count counts frequency frequent often many distribution"),
];
const UP: &str = "rise rises rising increase increases increasing grow grows";
const DOWN: &str = "fall falls falling decrease decreases decreasing decline declines drop drops";
const MORE: &str = "higher greater larger more exceeds above";
const LESS: &str = "lower smaller less below";
const NEGATIONS: &str = "not no never neither nor without cannot none doesn isn don didn aren wasn weren \
    wrong false incorrect mistaken untrue careless would could might may if whether unless suppose assume \
    expect expected predict predicted hypothesis";
/// What may follow a row named by the one letter `a` or `I`; before any other word the
/// letter is an article or a pronoun.
const AFTER_A_LETTER: &str = "than and or is are was has have at in with but to as";
const EVERY: &str = "all every each throughout always";

/// How many words may lie between the first and the last part of a claim.
const REACH: usize = 14;

const VIEW_FIELDS: &[&str] = &["x", "y", "z", "field", "color", "low", "high", "label", "source", "target"];

fn listed(list: &str, word: &str) -> bool {
    list.split_ascii_whitespace().any(|w| w == word)
}

fn cue(name: &str) -> &'static str {
    CUES.iter().find(|(cue, _)| *cue == name).map_or("", |(_, words)| words)
}

fn priority(kind: &str) -> usize {
    const KINDS: &[&str] = &[
        "only_by",
        "agree_in",
        "not_separated",
        "constant",
        "order",
        "fixed_by",
        "dominates",
        "spread",
        "extreme",
        "distinct",
        "counts",
        "blank",
    ];
    KINDS.iter().position(|k| *k == kind).unwrap_or(KINDS.len())
}

/// A map that gives its values back in the order their keys were first put in.
struct Ordered<K, V> {
    at: HashMap<K, usize>,
    items: Vec<(K, V)>,
}

impl<K: Hash + Eq + Clone, V: Default> Ordered<K, V> {
    fn new() -> Self {
        Ordered { at: HashMap::new(), items: vec![] }
    }

    fn entry(&mut self, key: K) -> &mut V {
        let at = match self.at.get(&key) {
            Some(&at) => at,
            None => {
                self.at.insert(key.clone(), self.items.len());
                self.items.push((key, V::default()));
                self.items.len() - 1
            }
        };
        &mut self.items[at].1
    }

    fn values(&self) -> impl Iterator<Item = &V> {
        self.items.iter().map(|(_, value)| value)
    }

    fn len(&self) -> usize {
        self.items.len()
    }
}

/// The words of a text in lower case: runs of letters and digits.
pub fn tokens(said: &str) -> Vec<String> {
    let mut out = vec![];
    let mut cur = String::new();
    for c in said.chars() {
        if c.is_alphanumeric() {
            cur.extend(c.to_lowercase());
        } else if !cur.is_empty() {
            out.push(std::mem::take(&mut cur));
        }
    }
    if !cur.is_empty() {
        out.push(cur);
    }
    out
}

/// A word without the `s` of its plural.
pub fn stem(word: &str) -> &str {
    if word.chars().count() > 3 && word.ends_with('s') && !word.ends_with("ss") {
        &word[..word.len() - 1]
    } else {
        word
    }
}

/// The stems of the words of a text that say something.
pub fn words(said: &str) -> HashSet<String> {
    tokens(said).iter().filter(|w| !listed(STOP, w)).map(|w| stem(w).to_string()).collect()
}

/// A cell as it is compared: lower case, one space between words.
pub fn norm(cell: &str) -> String {
    split_ws(&cell.to_lowercase()).collect::<Vec<_>>().join(" ")
}

/// A list of names as a reader would write it: `a, b and c`, with what is beyond the
/// first few counted.
pub fn join(names: &[String], most: usize) -> String {
    let shown = &names[..names.len().min(most)];
    if names.len() > most {
        return format!("{} and {} more", shown.join(", "), names.len() - most);
    }
    match shown.split_last() {
        Some((last, rest)) if !rest.is_empty() => format!("{} and {last}", rest.join(", ")),
        _ => shown.concat(),
    }
}

/// What a row holds in a column, as something two rows can be compared by.
#[derive(Clone, Debug, PartialEq, Eq, Hash)]
pub enum Sig {
    /// The two ends of a number.
    Number(u64, u64),
    /// A cell that is not a number, as `norm` gives it.
    Cell(String),
    /// A number with an end that is no number: it is the same as itself alone, by its row.
    Odd(usize),
}

/// One column of a table.
#[derive(Clone, Debug)]
pub struct Column {
    /// Its name, without the unit.
    pub name: String,
    /// Its unit, from its name or from its cells.
    pub unit: String,
    /// `key`, `number`, `category`, `text`, `deviation` or `blank`.
    pub kind: &'static str,
    /// Its cells, as written.
    pub cells: Vec<String>,
    /// The quantity each cell records, where the column is of numbers and the cell is not blank.
    pub values: Vec<Option<Quantity>>,
    /// Which cells record nothing.
    pub blank: Vec<bool>,
}

impl Column {
    /// The rows the column has a value for.
    pub fn present(&self) -> Vec<usize> {
        (0..self.blank.len()).filter(|&i| !self.blank[i]).collect()
    }

    fn any_blank(&self) -> bool {
        self.blank.iter().any(|b| *b)
    }

    /// What row `i` holds, as something two rows can be compared by. `None` for a blank.
    pub fn sig(&self, i: usize) -> Option<Sig> {
        if self.blank[i] {
            return None;
        }
        Some(match &self.values[i] {
            Some(v) if v.lo.is_nan() || v.hi.is_nan() => Sig::Odd(i),
            Some(v) => Sig::Number((v.lo + 0.0).to_bits(), (v.hi + 0.0).to_bits()),
            None => Sig::Cell(norm(&self.cells[i])),
        })
    }

    /// Compares two rows: `!` certainly different, `=` the same, `?` not told apart by the record.
    pub fn differ(&self, i: usize, j: usize) -> char {
        if let (Some(a), Some(b)) = (&self.values[i], &self.values[j]) {
            let how = compare(a, b);
            return if how == '<' || how == '>' { '!' } else { how };
        }
        if self.sig(i) == self.sig(j) {
            '='
        } else {
            '!'
        }
    }
}

/// One thing a table says, with how many rows carry it and how many leave it open.
#[derive(Clone, Debug)]
pub struct Statement {
    pub kind: &'static str,
    pub text: String,
    pub columns: Vec<String>,
    pub rows: Vec<String>,
    pub carried: usize,
    pub open: usize,
    pub weight: i64,
    pub cues: &'static [&'static str],
    pub score: i64,
    pub selected: bool,
}

#[allow(clippy::too_many_arguments)]
fn stated(
    kind: &'static str,
    text: String,
    columns: Vec<String>,
    rows: Vec<String>,
    carried: usize,
    open: usize,
    weight: i64,
    cues: &'static [&'static str],
) -> Statement {
    Statement { kind, text, columns, rows, carried, open, weight, cues, score: 0, selected: false }
}

/// One number laid out by two things: who it is of, and under what.
#[derive(Clone, Debug)]
pub struct Matrix {
    pub y: String,
    pub subject: String,
    pub context: String,
    pub subjects: Vec<String>,
    pub contexts: Vec<String>,
    /// The quantity and the cell at each place, a place being a subject and a context.
    pub cells: HashMap<(usize, usize), (Quantity, String)>,
    /// The places that hold a cell, in the order they were laid.
    pub laid: Vec<(usize, usize)>,
    pub wide: bool,
}

impl Matrix {
    fn lay(&mut self, place: (usize, usize), held: (Quantity, String)) {
        if self.cells.insert(place, held).is_none() {
            self.laid.push(place);
        }
    }

    fn held(&self) -> Vec<&Quantity> {
        self.laid.iter().map(|place| &self.cells[place].0).collect()
    }
}

/// A table with its columns read and its rows named.
#[derive(Clone, Debug)]
pub struct Table {
    pub raw: Raw,
    pub columns: Vec<Column>,
    /// What each row is called.
    pub labels: Vec<String>,
    /// Whether a column names the rows.
    pub keyed: bool,
    pub notes: Vec<String>,
    /// The column the rows are named by when no column is a key and no categories tell them apart.
    pub named_by: Option<usize>,
}

impl Table {
    /// How many rows the table has.
    pub fn n(&self) -> usize {
        self.raw.rows.len()
    }

    /// The columns rows are compared by: numbers and categories.
    pub fn compared(&self) -> Vec<&Column> {
        self.columns.iter().filter(|c| c.kind == "number" || c.kind == "category").collect()
    }

    /// The columns of numbers.
    pub fn numbers(&self) -> Vec<&Column> {
        self.columns.iter().filter(|c| c.kind == "number").collect()
    }
}

/// What a sentence was read as, and what the rows say of it.
#[derive(Clone, Debug, PartialEq)]
pub struct Claim {
    pub reads_as: String,
    /// `carried`, `flipped` or `open`.
    pub verdict: &'static str,
    /// The rows, or the values of a category, that decide it.
    pub by: Vec<String>,
    pub why: String,
}

/// Parts the name of a column from its unit: `Conversion (%)`, `mass [u]`, `energy / eV`.
fn header(head: &str) -> (String, String) {
    let s = chars(strip(head));
    let fits = |inner: &[char]| !inner.is_empty() && !inner.contains(&' ') && inner.len() <= 10;
    for (opening, closing) in [('(', ')'), ('[', ']')] {
        if s.last() == Some(&closing) {
            if let Some(at) = s.iter().rposition(|&c| c == opening) {
                let inner = text(&s[at + 1..s.len() - 1]);
                let inner = chars(strip(&inner));
                if at > 0 && fits(&inner) {
                    return (strip(&text(&s[..at])).to_string(), text(&inner));
                }
            }
        }
    }
    let mut at = None;
    for k in 0..s.len().saturating_sub(2) {
        if s[k..k + 3] == [' ', '/', ' '] {
            at = Some(k);
        }
    }
    if let Some(at) = at {
        let inner = text(&s[at + 3..]);
        let inner = chars(strip(&inner));
        if fits(&inner) {
            return (strip(&text(&s[..at])).to_string(), text(&inner));
        }
    }
    (text(&s), String::new())
}

fn is_deviation(name: &str) -> bool {
    let low = name.to_lowercase();
    let low = strip(&low);
    DEVIATIONS.contains(&low) || low.starts_with('\u{b1}') || low.starts_with("std") || low.contains("deviation")
}

/// Reads the columns of a table: which name the rows, which hold numbers, which hold
/// categories. Deviations are joined to the numbers they belong to, and the rows are named.
pub fn build(raw: &Raw) -> Table {
    let n = raw.rows.len();
    let mut notes = raw.notes.clone();
    let mut columns: Vec<Column> = vec![];
    let mut unresolved = 0;
    for (j, head) in raw.header.iter().enumerate() {
        let (name, mut unit) = header(head);
        let cells: Vec<String> = raw.rows.iter().map(|row| row.get(j).cloned().unwrap_or_default()).collect();
        let unknown: Vec<bool> = cells.iter().map(|c| c.starts_with('\\') && !c.contains(' ')).collect();
        unresolved += unknown.iter().filter(|m| **m).count();
        let blank: Vec<bool> = cells.iter().zip(&unknown).map(|(c, m)| is_blank(c) || *m).collect();
        let mut values: Vec<Option<Quantity>> = cells.iter().zip(&blank).map(|(c, b)| if *b { None } else { parse(c) }).collect();
        let present: Vec<usize> = (0..n).filter(|&i| !blank[i]).collect();
        let mut units: Vec<&str> = values.iter().flatten().map(|v| v.unit.as_str()).filter(|u| !u.is_empty()).collect();
        units.sort_unstable();
        units.dedup();
        let kind = if present.is_empty() {
            "blank"
        } else if present.iter().all(|&i| values[i].is_some()) && units.len() <= 1 {
            if let Some(first) = units.first() {
                unit = first.to_string();
            }
            if tokens(&name).iter().any(|w| IDS.contains(&w.as_str())) || strip(&name) == "#" {
                "id"
            } else {
                "number"
            }
        } else {
            values = vec![None; n];
            ""
        };
        let name = if name.is_empty() { format!("column {}", j + 1) } else { name };
        columns.push(Column { name, unit, kind, cells, values, blank });
    }
    if unresolved > 0 {
        notes.push(format!(
            "{unresolved} {} a macro that the text does not define; {} read as blank.",
            if unresolved == 1 { "cell holds" } else { "cells hold" },
            if unresolved == 1 { "it is" } else { "they are" }
        ));
    }

    let distinct = |c: &Column, rows: &[usize]| rows.iter().map(|&i| norm(&c.cells[i])).collect::<HashSet<_>>().len() == rows.len();
    let every: Vec<usize> = (0..n).collect();
    let mut keyed = false;
    for c in &mut columns {
        let apart = distinct(c, &every) && !c.any_blank();
        if (c.kind.is_empty() || c.kind == "id") && apart && !keyed && n > 0 {
            c.kind = "key";
            keyed = true;
            c.values = vec![None; n];
        } else if c.kind == "id" {
            c.kind = "category";
            c.values = vec![None; n];
        } else if c.kind.is_empty() {
            let present = c.present();
            let longest = present.iter().map(|&i| c.cells[i].chars().count()).max().unwrap_or(0);
            let wordy = present.iter().map(|&i| split_ws(&c.cells[i]).count()).sum::<usize>() > 4 * present.len();
            c.kind = if distinct(c, &present) && (longest > 40 || wordy) { "text" } else { "category" };
        }
    }

    for j in 0..columns.len() {
        if columns[j].kind != "number" || !is_deviation(&columns[j].name) {
            continue;
        }
        let Some(m) = (0..j).rev().find(|&m| columns[m].kind == "number") else {
            continue;
        };
        let (before, after) = columns.split_at_mut(j);
        let (main, c) = (&mut before[m], &mut after[0]);
        for i in 0..n {
            let (Some(v), Some(d)) = (&main.values[i], &c.values[i]) else {
                continue;
            };
            if v.point() && d.point() && d.lo >= 0.0 {
                let shown = format!("{} \u{b1} {}", main.cells[i], c.cells[i]);
                main.values[i] = Some(Quantity { lo: v.lo - d.lo + 0.0, hi: v.lo + d.lo + 0.0, unit: v.unit.clone(), text: shown.clone() });
                main.cells[i] = shown;
            }
        }
        c.kind = "deviation";
    }

    let key = columns.iter().find(|c| c.kind == "key");
    let mut labels: Vec<String> = key.map(|c| c.cells.clone()).unwrap_or_default();
    let mut named_by = None;
    if key.is_none() {
        let named = |labels: &[String]| labels.iter().collect::<HashSet<_>>().len() == n && labels.iter().all(|l| !l.is_empty());
        let mut used: Vec<&Column> = vec![];
        for c in columns.iter().filter(|c| c.kind == "category") {
            used.push(c);
            labels =
                (0..n).map(|i| used.iter().filter(|u| !u.blank[i]).map(|u| u.cells[i].as_str()).collect::<Vec<_>>().join(", ")).collect();
            if named(&labels) {
                break;
            }
        }
        if !named(&labels) {
            match columns.first() {
                Some(first) if !first.any_blank() && distinct(first, &every) => {
                    labels = first.cells.iter().map(|cell| format!("{} {cell}", first.name)).collect();
                    named_by = Some(0);
                }
                _ => labels = (0..n).map(|i| format!("row {}", i + 1)).collect(),
            }
        }
    }
    let keyed = key.is_some();
    Table { raw: raw.clone(), columns, labels, keyed, notes, named_by }
}

fn all_of(count: usize) -> String {
    if count == 2 {
        "both".into()
    } else {
        format!("all {count}")
    }
}

fn permille(part: f64, whole: f64) -> i64 {
    if whole.is_nan() || whole <= 0.0 || part.is_nan() || whole == INF || part == INF || part == -INF {
        return 0;
    }
    ((part * 1000.0 / whole).trunc() as i64).clamp(0, 1000)
}

/// Python's `max`: the first of the greatest.
fn most(values: impl Iterator<Item = f64>) -> Option<f64> {
    values.reduce(|m, x| if x > m { x } else { m })
}

/// Python's `min`: the first of the least.
fn least(values: impl Iterator<Item = f64>) -> Option<f64> {
    values.reduce(|m, x| if x < m { x } else { m })
}

fn spread_of(values: &[&Quantity]) -> f64 {
    match (most(values.iter().map(|v| mid(v))), least(values.iter().map(|v| mid(v)))) {
        (Some(top), Some(bottom)) => top - bottom,
        _ => 0.0,
    }
}

fn names_of(columns: &[&Column]) -> Vec<String> {
    columns.iter().map(|c| c.name.clone()).collect()
}

fn constants(t: &Table) -> Vec<Statement> {
    let mut out = vec![];
    let mut found: Vec<&Column> = vec![];
    for c in t.compared() {
        let present = c.present();
        if present.len() < 2 {
            continue;
        }
        let first = &c.values[present[0]];
        if present.iter().all(|&i| c.sig(i) == c.sig(present[0])) && first.as_ref().is_none_or(Quantity::point) {
            found.push(c);
        }
    }
    let whole: Vec<&Column> = found.iter().copied().filter(|c| !c.any_blank()).collect();
    if whole.len() >= 2 {
        let shown: Vec<String> = whole.iter().map(|c| format!("{} ({})", c.name, c.cells[0])).collect();
        let text = format!("All {} rows have the same value in {} columns: {}.", t.n(), whole.len(), join(&shown, 8));
        out.push(stated("constant", text, names_of(&whole), vec![], t.n(), 0, (whole.len() * t.n()) as i64, &["same"]));
        found.retain(|c| c.any_blank());
    }
    for c in found {
        let present = c.present();
        let missing = t.n() - present.len();
        let tail = if missing > 0 { format!("all {} rows that have a value", present.len()) } else { format!("all {} rows", t.n()) };
        let text = format!("{} is {} for {tail}.", c.name, c.cells[present[0]]);
        out.push(stated("constant", text, vec![c.name.clone()], vec![], present.len(), missing, present.len() as i64, &["same"]));
    }
    out
}

/// The rows that agree in every one of some columns, as groups of two or more, in the
/// order of their first rows.
fn groups(t: &Table, columns: &[&Column]) -> Vec<Vec<usize>> {
    let mut by: Ordered<Vec<Sig>, Vec<usize>> = Ordered::new();
    for i in 0..t.n() {
        if let Some(sig) = columns.iter().map(|c| c.sig(i)).collect::<Option<Vec<Sig>>>() {
            by.entry(sig).push(i);
        }
    }
    by.values().filter(|rows| rows.len() >= 2).cloned().collect()
}

fn agreements(t: &Table) -> Vec<Statement> {
    let mut out = vec![];
    let compared = t.compared();
    // rows are compared as items only where each row is one item: where a column names the rows
    if compared.is_empty() || t.n() < 2 || !(t.keyed || t.named_by.is_some()) {
        return out;
    }
    for group in groups(t, &compared) {
        if group.len() == t.n() {
            continue;
        }
        let names: Vec<String> = group.iter().map(|&i| t.labels[i].clone()).collect();
        let text = if compared.len() == 1 {
            format!("{} have the same {}, the one column they are compared by.", join(&names, 6), compared[0].name)
        } else {
            format!("No column tells {} apart: they agree in all {} columns.", join(&names, 6), compared.len())
        };
        let weight = (group.len() * compared.len()) as i64;
        out.push(stated("not_separated", text, names_of(&compared), names, group.len(), 0, weight, &["same", "apart"]));
    }
    if compared.len() < 2 {
        return out;
    }
    for (k, c) in compared.iter().enumerate() {
        let others: Vec<&Column> = compared.iter().enumerate().filter(|(o, _)| *o != k).map(|(_, o)| *o).collect();
        for group in groups(t, &others) {
            let members: Vec<usize> = group.iter().copied().filter(|&i| !c.blank[i]).collect();
            if members.len() < 2 || members.len() > 60 {
                continue;
            }
            let (mut apart, mut unsure) = (0, 0);
            for a in 0..members.len() {
                for b in a + 1..members.len() {
                    let how = c.differ(members[a], members[b]);
                    apart += usize::from(how == '!');
                    unsure += usize::from(how == '?');
                }
            }
            if apart == 0 {
                continue;
            }
            let names: Vec<String> = members.iter().map(|&i| t.labels[i].clone()).collect();
            let mut shown = members.iter().take(6).map(|&i| format!("{} {}", t.labels[i], c.cells[i])).collect::<Vec<_>>().join("; ");
            if members.len() > 6 {
                shown.push_str(&format!("; and {} more", members.len() - 6));
            }
            let alike = if others.len() == 1 {
                format!("equal in {}", others[0].name)
            } else {
                format!("equal in the {} other columns", others.len())
            };
            let only = if others.len() == 1 { "" } else { " only" };
            let text = format!("{} are {alike} and differ{only} in {}: {shown}.", join(&names, 6), c.name);
            let open = unsure + group.len() - members.len();
            let weight = (group.len() * others.len()) as i64;
            out.push(stated("only_by", text, vec![c.name.clone()], names, apart, open, weight, &["apart"]));
        }
    }
    out
}

/// Finds rows that agree in two or more columns and differ in others.
///
/// Each value a column gives to two or more rows names a group of rows. For a group, the
/// columns it agrees in and the columns it differs in are what is said. A group that
/// another statement already names is left to that statement.
fn agree_in(t: &Table, taken: HashSet<Vec<String>>) -> Vec<Statement> {
    let mut out = vec![];
    let compared = t.compared();
    if !t.keyed || compared.len() < 3 {
        return out;
    }
    let mut seen = taken;
    for seed in &compared {
        let mut by: Ordered<Sig, Vec<usize>> = Ordered::new();
        for i in seed.present() {
            if let Some(sig) = seed.sig(i) {
                by.entry(sig).push(i);
            }
        }
        for group in by.values() {
            let names: Vec<String> = group.iter().map(|&i| t.labels[i].clone()).collect();
            if group.len() < 2 || group.len() == t.n() || seen.contains(&names) {
                continue;
            }
            let alike: Vec<&Column> = compared
                .iter()
                .copied()
                .filter(|c| !group.iter().any(|&i| c.blank[i]) && group.iter().all(|&i| c.sig(i) == c.sig(group[0])) && varies(c))
                .collect();
            let mut differing: Vec<&Column> =
                compared.iter().copied().filter(|c| group.iter().filter_map(|&i| c.sig(i)).collect::<HashSet<_>>().len() >= 2).collect();
            if alike.len() < 2 || differing.is_empty() {
                continue;
            }
            seen.insert(names.clone());
            differing.sort_by_key(|c| c.kind != "number");
            let shown: Vec<String> = differing
                .iter()
                .map(|c| {
                    if c.kind == "number" {
                        let held: Vec<&str> = group.iter().take(6).filter(|&&i| !c.blank[i]).map(|&i| c.cells[i].as_str()).collect();
                        format!("{} ({})", c.name, held.join(", "))
                    } else {
                        c.name.clone()
                    }
                })
                .collect();
            let text = format!(
                "{} agree in {} columns ({}) and differ in {}.",
                join(&names, 6),
                alike.len(),
                join(&names_of(&alike), 6),
                join(&shown, 3)
            );
            let columns = [names_of(&alike), names_of(&differing)].concat();
            let weight = (group.len() * alike.len()) as i64;
            out.push(stated("agree_in", text, columns, names, group.len(), 0, weight, &["same", "apart"]));
        }
    }
    out
}

fn distinct(t: &Table) -> Vec<Statement> {
    let mut out = vec![];
    for (k, c) in t.columns.iter().enumerate() {
        if !(c.kind == "number" || c.kind == "category") || Some(k) == t.named_by || t.n() < 3 || c.any_blank() {
            continue;
        }
        let every = if c.kind == "number" {
            let mut ordered: Vec<&Quantity> = c.values.iter().flatten().collect();
            ordered.sort_by(|a, b| a.lo.partial_cmp(&b.lo).unwrap_or(std::cmp::Ordering::Equal));
            ordered.windows(2).all(|pair| compare(pair[1], pair[0]) == '>')
        } else {
            (0..t.n()).filter_map(|i| c.sig(i)).collect::<HashSet<_>>().len() == t.n()
        };
        if every {
            let text = format!("{} gives each of the {} rows a different value.", c.name, t.n());
            out.push(stated("distinct", text, vec![c.name.clone()], vec![], t.n(), 0, t.n() as i64, &["apart"]));
        }
    }
    out
}

fn varies(c: &Column) -> bool {
    let present = c.present();
    present.iter().any(|&i| c.sig(i) != c.sig(present[0]))
}

fn extremes(t: &Table) -> Vec<Statement> {
    let mut out = vec![];
    for (k, c) in t.columns.iter().enumerate() {
        let present = c.present();
        if c.kind != "number" || Some(k) == t.named_by || present.len() < 3 || !varies(c) {
            continue;
        }
        // the quantity of each present row, in the order of the rows
        let held: Vec<&Quantity> = present.iter().filter_map(|&i| c.values[i].as_ref()).collect();
        if held.len() != present.len() {
            continue;
        }
        let whole = spread_of(&held);
        for highest in [true, false] {
            let end = if highest { "highest" } else { "lowest" };
            let cues: &'static [&'static str] = if highest { &["high"] } else { &["low"] };
            let among: Vec<usize> = if highest {
                let edge = most(held.iter().map(|v| v.lo)).unwrap_or(0.0);
                (0..held.len()).filter(|&p| held[p].hi >= edge).collect()
            } else {
                let edge = least(held.iter().map(|v| v.hi)).unwrap_or(0.0);
                (0..held.len()).filter(|&p| held[p].lo <= edge).collect()
            };
            let names: Vec<String> = among.iter().map(|&p| t.labels[present[p]].clone()).collect();
            if among.len() == 1 {
                let r = among[0];
                let rest = held.iter().enumerate().filter(|(p, _)| *p != r).map(|(_, v)| *v);
                let gap = if highest {
                    held[r].lo - most(rest.map(|v| v.hi)).unwrap_or(0.0)
                } else {
                    least(rest.map(|v| v.lo)).unwrap_or(0.0) - held[r].hi
                };
                let text = format!("{} is {end} for {} ({}).", c.name, names[0], c.cells[present[r]]);
                out.push(stated("extreme", text, vec![c.name.clone()], names, present.len(), 0, permille(gap, whole), cues));
            } else if (2..=3).contains(&among.len()) && among.len() < present.len() {
                let first = held[among[0]];
                let text = if among.iter().all(|&p| compare(held[p], first) == '=') {
                    format!("{} is {end} for {} alike ({}).", c.name, join(&names, 6), c.cells[present[among[0]]])
                } else {
                    let cells: Vec<&str> = among.iter().map(|&p| c.cells[present[p]].as_str()).collect();
                    format!("{} is {end} for one of {}; the record does not order them ({}).", c.name, join(&names, 6), cells.join(", "))
                };
                out.push(stated("extreme", text, vec![c.name.clone()], names, present.len() - among.len(), among.len(), 0, cues));
            }
        }
    }
    out
}

type Pair = Option<(usize, usize)>;

/// Counts the pairs of rows two columns order the same way, the other way, and not at
/// all, with the first of each kind.
fn pairs(x: &Column, y: &Column, rows: &[usize]) -> (usize, usize, usize, Pair, Pair) {
    let (mut same, mut other, mut unsure) = (0, 0, 0);
    let (mut first_same, mut first_other) = (None, None);
    for a in 0..rows.len() {
        for b in a + 1..rows.len() {
            let (i, j) = (rows[a], rows[b]);
            let (Some(xi), Some(xj), Some(yi), Some(yj)) = (&x.values[i], &x.values[j], &y.values[i], &y.values[j]) else {
                continue;
            };
            let (cx, cy) = (compare(xi, xj), compare(yi, yj));
            let ordered = |how: char| how == '<' || how == '>';
            if !ordered(cx) || !ordered(cy) {
                unsure += 1;
            } else if cx == cy {
                same += 1;
                first_same = first_same.or(Some((i, j)));
            } else {
                other += 1;
                first_other = first_other.or(Some((i, j)));
            }
        }
    }
    (same, other, unsure, first_same, first_other)
}

/// The statements of order, and a note when there were too many columns to compare them all.
fn orders(t: &Table) -> (Vec<Statement>, Option<String>) {
    let mut out = vec![];
    let mut note = None;
    let mut numbers: Vec<&Column> = t.numbers().into_iter().filter(|c| c.present().len() >= 4 && varies(c)).collect();
    if numbers.len() > 12 {
        note = Some(format!("The table has {} columns of numbers; only the first 12 were compared in pairs.", numbers.len()));
        numbers.truncate(12);
    }
    for (a, x) in numbers.iter().enumerate() {
        for y in &numbers[a + 1..] {
            let rows: Vec<usize> = (0..t.n()).filter(|&i| !x.blank[i] && !y.blank[i]).collect();
            if rows.len() < 4 || rows.len() > 300 {
                continue;
            }
            let (same, other, unsure, _, _) = pairs(x, y, &rows);
            if (other == 0 && same >= 6) || (same == 0 && other >= 6) {
                let how =
                    if other == 0 { format!("{} rises with {}", y.name, x.name) } else { format!("{} falls as {} rises", y.name, x.name) };
                let mut text = format!("{how} across the {} rows that have both.", rows.len());
                if unsure > 0 {
                    text.push_str(&format!(" {unsure} of {} pairs of rows are not ordered by the record.", same + other + unsure));
                }
                let columns = vec![x.name.clone(), y.name.clone()];
                out.push(stated("order", text, columns, vec![], same + other, unsure, (same + other) as i64, &["order"]));
            }
        }
    }
    (out, note)
}

fn fixed(t: &Table) -> Vec<Statement> {
    let mut out = vec![];
    let compared = t.compared();
    for (at_a, a) in compared.iter().enumerate() {
        for (at_b, b) in compared.iter().enumerate() {
            if at_a == at_b {
                continue;
            }
            let rows: Vec<usize> = (0..t.n()).filter(|&i| !a.blank[i] && !b.blank[i]).collect();
            let mut by: Ordered<Sig, Vec<Sig>> = Ordered::new();
            for &i in &rows {
                if let (Some(of_a), Some(of_b)) = (a.sig(i), b.sig(i)) {
                    by.entry(of_a).push(of_b);
                }
            }
            let repeated: Vec<&Vec<Sig>> = by.values().filter(|held| held.len() >= 2).collect();
            if repeated.len() < 2 {
                continue;
            }
            let one = |held: &Vec<Sig>| held.iter().collect::<HashSet<_>>().len() == 1;
            if !repeated.iter().all(|held| one(held)) || rows.iter().filter_map(|&i| b.sig(i)).collect::<HashSet<_>>().len() < 2 {
                continue;
            }
            let text = format!(
                "{} is fixed by {}: rows with the same {} have the same {} ({} values of {} occur more than once).",
                b.name,
                a.name,
                a.name,
                b.name,
                repeated.len(),
                a.name
            );
            let carried: usize = repeated.iter().map(|held| held.len()).sum();
            out.push(stated("fixed_by", text, vec![a.name.clone(), b.name.clone()], vec![], carried, 0, carried as i64, &["fixed"]));
        }
    }
    out
}

/// Lays the numbers of a table out by who they are of and under what.
///
/// A table with one row for each pair of two categories gives a layout for each of its
/// numbers and each order of the two categories. A table with one row for each item, and
/// several columns in one unit, gives a layout of items by those columns.
pub fn matrices(t: &Table) -> Vec<Matrix> {
    let mut out = vec![];
    let n = t.n();
    if !t.keyed {
        let categories: Vec<&Column> = t.columns.iter().filter(|c| c.kind == "category").take(4).collect();
        for (at_g, g) in categories.iter().enumerate() {
            for (at_c, c) in categories.iter().enumerate() {
                if at_g == at_c {
                    continue;
                }
                let rows: Vec<usize> = (0..n).filter(|&i| !g.blank[i] && !c.blank[i]).collect();
                let places: Vec<(String, String)> = rows.iter().map(|&i| (norm(&g.cells[i]), norm(&c.cells[i]))).collect();
                if places.iter().collect::<HashSet<_>>().len() != rows.len() {
                    continue;
                }
                let (mut subjects, mut contexts): (Vec<String>, Vec<String>) = (vec![], vec![]);
                let (mut where_s, mut where_c): (HashMap<&str, usize>, HashMap<&str, usize>) = (HashMap::new(), HashMap::new());
                for (&i, (of_g, of_c)) in rows.iter().zip(&places) {
                    if !where_s.contains_key(of_g.as_str()) {
                        where_s.insert(of_g, subjects.len());
                        subjects.push(g.cells[i].clone());
                    }
                    if !where_c.contains_key(of_c.as_str()) {
                        where_c.insert(of_c, contexts.len());
                        contexts.push(c.cells[i].clone());
                    }
                }
                if subjects.len() < 2 || contexts.len() < 2 {
                    continue;
                }
                for y in t.numbers() {
                    let mut m = Matrix {
                        y: y.name.clone(),
                        subject: g.name.clone(),
                        context: c.name.clone(),
                        subjects: subjects.clone(),
                        contexts: contexts.clone(),
                        cells: HashMap::new(),
                        laid: vec![],
                        wide: false,
                    };
                    for (&i, (of_g, of_c)) in rows.iter().zip(&places) {
                        if let Some(v) = &y.values[i] {
                            m.lay((where_s[of_g.as_str()], where_c[of_c.as_str()]), (v.clone(), y.cells[i].clone()));
                        }
                    }
                    out.push(m);
                }
            }
        }
    } else {
        let mut units: Vec<&str> = vec![];
        for y in t.numbers() {
            if !y.unit.is_empty() && !units.contains(&y.unit.as_str()) {
                units.push(&y.unit);
            }
        }
        for unit in units {
            let group: Vec<&Column> = t.numbers().into_iter().filter(|y| y.unit == unit).collect();
            if group.len() < 2 || n < 2 {
                continue;
            }
            let mut m = Matrix {
                y: unit.to_string(),
                subject: String::new(),
                context: String::new(),
                subjects: t.labels.clone(),
                contexts: names_of(&group),
                cells: HashMap::new(),
                laid: vec![],
                wide: true,
            };
            for (k, y) in group.iter().enumerate() {
                for i in 0..n {
                    if let Some(v) = &y.values[i] {
                        m.lay((i, k), (v.clone(), y.cells[i].clone()));
                    }
                }
            }
            out.push(m);
        }
    }
    out
}

fn dominations(m: &Matrix) -> Vec<Statement> {
    let mut out = vec![];
    if m.subjects.len() > 40 {
        return out;
    }
    let whole = spread_of(&m.held());
    for i in 0..m.subjects.len() {
        for j in i + 1..m.subjects.len() {
            let shared: Vec<usize> =
                (0..m.contexts.len()).filter(|&k| m.cells.contains_key(&(i, k)) && m.cells.contains_key(&(j, k))).collect();
            let how: Vec<char> = shared.iter().map(|&k| compare(&m.cells[&(i, k)].0, &m.cells[&(j, k)].0)).collect();
            let above = how.iter().filter(|&&h| h == '>').count();
            let below = how.iter().filter(|&&h| h == '<').count();
            if shared.len() < 2 || (above > 0 && below > 0) || above.max(below) < 2 {
                continue;
            }
            let (a, b) = if above > 0 { (i, j) } else { (j, i) };
            let won: Vec<usize> = shared.iter().zip(&how).filter(|(_, &h)| h == '<' || h == '>').map(|(&k, _)| k).collect();
            let gap = least(won.iter().map(|&k| m.cells[&(a, k)].0.lo - m.cells[&(b, k)].0.hi)).unwrap_or(0.0);
            let mut shown = won
                .iter()
                .take(4)
                .map(|&k| format!("{} against {}", m.cells[&(a, k)].1, m.cells[&(b, k)].1))
                .collect::<Vec<_>>()
                .join(", ");
            if won.len() > 4 {
                shown.push_str(", \u{2026}");
            }
            let unsure = shared.len() - won.len();
            let (lead, place, columns) = if m.wide {
                let lead = format!("{} is higher than {} in ", m.subjects[a], m.subjects[b]);
                let place = if unsure == 0 {
                    format!("{} columns in {}", all_of(won.len()), m.y)
                } else {
                    format!("{} of the {} columns in {}; the record does not order the other {unsure}", won.len(), shared.len(), m.y)
                };
                (lead, place, won.iter().map(|&k| m.contexts[k].clone()).collect())
            } else {
                let lead = format!("{} is higher for {} than for {} in ", m.y, m.subjects[a], m.subjects[b]);
                let place = if unsure == 0 {
                    format!("{} values of {} they share", all_of(won.len()), m.context)
                } else {
                    format!(
                        "{} of the {} values of {} they share; the record does not order the other {unsure}",
                        won.len(),
                        shared.len(),
                        m.context
                    )
                };
                (lead, place, vec![m.y.clone(), m.subject.clone(), m.context.clone()])
            };
            let text = format!("{lead}{place} ({shown}).");
            let rows = vec![m.subjects[a].clone(), m.subjects[b].clone()];
            let weight = won.len() as i64 * 1000 + permille(gap, whole);
            out.push(stated("dominates", text, columns, rows, won.len(), unsure, weight, &["compare"]));
        }
    }
    out
}

fn spreads(m: &Matrix) -> Vec<Statement> {
    let mut out = vec![];
    let whole = spread_of(&m.held());
    for (i, subject) in m.subjects.iter().enumerate() {
        let held: Vec<usize> = (0..m.contexts.len()).filter(|&k| m.cells.contains_key(&(i, k))).collect();
        if held.len() < 3 {
            continue;
        }
        let middle = |k: usize| mid(&m.cells[&(i, k)].0);
        let (mut top, mut bottom) = (held[0], held[0]);
        for &k in &held[1..] {
            if middle(k) > middle(top) {
                top = k;
            }
            if middle(k) < middle(bottom) {
                bottom = k;
            }
        }
        let (high, low) = (&m.cells[&(i, top)], &m.cells[&(i, bottom)]);
        if compare(&high.0, &low.0) != '>' {
            continue;
        }
        let span = format!("from {} ({}) to {} ({})", low.1, m.contexts[bottom], high.1, m.contexts[top]);
        let (text, columns) = if m.wide {
            let text = format!("{subject} runs {span} over {} columns in {}.", held.len(), m.y);
            (text, vec![m.contexts[bottom].clone(), m.contexts[top].clone()])
        } else {
            let text = format!("{} for {subject} runs {span} over {} values of {}.", m.y, held.len(), m.context);
            (text, vec![m.y.clone(), m.subject.clone(), m.context.clone()])
        };
        let weight = permille(high.0.lo - low.0.hi, whole);
        out.push(stated("spread", text, columns, vec![subject.clone()], held.len(), 0, weight, &["spread"]));
    }
    out
}

fn counts(t: &Table) -> Vec<Statement> {
    let mut out = vec![];
    for c in &t.columns {
        let present = c.present();
        if c.kind != "category" || present.len() < 3 {
            continue;
        }
        let mut seen: Ordered<String, (String, usize)> = Ordered::new();
        for &i in &present {
            let held = seen.entry(norm(&c.cells[i]));
            if held.1 == 0 {
                held.0 = c.cells[i].clone();
            }
            held.1 += 1;
        }
        let most = seen.values().map(|(_, count)| *count).max().unwrap_or(0);
        if most < 2 {
            continue;
        }
        let top: Vec<String> = seen.values().filter(|(_, count)| *count == most).map(|(name, _)| name.clone()).collect();
        let lead = format!("{} takes {} values over {} rows", c.name, seen.len(), present.len());
        let text = if top.len() == seen.len() {
            format!("{lead}, {most} rows each.")
        } else if top.len() == 1 {
            format!("{lead}; {} is the most frequent ({most} rows).", top[0])
        } else {
            format!("{lead}; {} are the most frequent ({most} rows each).", join(&top, 4))
        };
        let rows = top.iter().take(4).cloned().collect();
        out.push(stated("counts", text, vec![c.name.clone()], rows, present.len(), 0, present.len() as i64, &["count"]));
    }
    out
}

fn blanks(t: &Table) -> Vec<Statement> {
    let mut out = vec![];
    for c in &t.columns {
        let missing: Vec<usize> = (0..c.blank.len()).filter(|&i| c.blank[i]).collect();
        if c.kind == "blank" || c.kind == "deviation" || missing.is_empty() || missing.len() == t.n() {
            continue;
        }
        let names: Vec<String> = missing.iter().map(|&i| t.labels[i].clone()).collect();
        let text = format!("{} has no value for {}.", c.name, join(&names, 5));
        out.push(stated("blank", text, vec![c.name.clone()], names, missing.len(), 0, missing.len() as i64, &["blank"]));
    }
    out
}

/// Everything a table says, each statement tested against every row: the statements no
/// row goes against, in no particular order.
pub fn statements(t: &mut Table) -> Vec<Statement> {
    let mut out = constants(t);
    out.extend(agreements(t));
    let taken = out.iter().filter(|s| s.kind == "only_by" || s.kind == "not_separated").map(|s| s.rows.clone()).collect();
    out.extend(agree_in(t, taken));
    out.extend(distinct(t));
    out.extend(extremes(t));
    let (ordered, note) = orders(t);
    out.extend(ordered);
    t.notes.extend(note);
    out.extend(fixed(t));
    for m in matrices(t) {
        out.extend(dominations(&m));
        out.extend(spreads(&m));
    }
    out.extend(counts(t));
    out.extend(blanks(t));
    out
}

/// Where the question comes from, its words, and the kinds of statement its words ask for.
fn query(t: &Table, question: &str, graph: &[Value]) -> (&'static str, HashSet<String>, HashSet<&'static str>) {
    let mut caption = t.raw.caption.as_str();
    if !t.raw.label.is_empty() {
        caption = caption.strip_prefix(t.raw.label.as_str()).unwrap_or(caption);
    }
    let (source, asked) = if !strip(question).is_empty() {
        ("question", question)
    } else if !strip(caption).is_empty() {
        ("caption", caption)
    } else {
        ("heading", t.raw.heading.as_str())
    };
    let said: HashSet<String> = tokens(asked).into_iter().collect();
    let mut wanted = words(asked);
    if source != "question" {
        // a caption counts things; a number in it is not the name of a row
        wanted.retain(|w| !w.chars().all(|c| c.is_ascii_digit()));
    }
    if wanted.is_empty() {
        return ("none", HashSet::new(), HashSet::new());
    }
    let mut names: HashSet<String> = t.columns.iter().map(|c| norm(&c.name)).collect();
    names.extend(t.labels.iter().map(|label| norm(label)));
    names.extend(t.columns.iter().filter(|c| c.kind == "category").flat_map(|c| c.cells.iter().map(|cell| norm(cell))));
    if source == "question" {
        // A word of a question reaches a row or a column through what the name of it means. It does so
        // only when it is not a name of the table itself, and when one meaning alone holds it: a word
        // that every entry uses, such as "run", singles out nothing.
        let own: HashSet<String> = names.iter().flat_map(|name| words(name)).collect();
        let mut held: Vec<([String; 2], HashSet<String>)> = vec![];
        for term in graph.iter().filter_map(Value::as_object) {
            let called = [term.get("term").map_or(String::new(), shown), term.get("short").map_or(String::new(), shown)];
            if called.iter().any(|name| !name.is_empty() && names.contains(&norm(name))) {
                held.push((called, words(&term.get("definition").map_or(String::new(), shown))));
            }
        }
        let mut reached: HashSet<String> = HashSet::new();
        for word in wanted.difference(&own) {
            let holders: Vec<&[String; 2]> = held.iter().filter(|(_, meaning)| meaning.contains(word)).map(|(called, _)| called).collect();
            if let [only] = holders[..] {
                reached.extend(only.iter().flat_map(|name| words(name)));
            }
        }
        wanted.extend(reached);
    }
    let cues = CUES.iter().filter(|(_, with_words)| said.iter().any(|w| listed(with_words, w))).map(|(cue, _)| *cue).collect();
    (source, wanted, cues)
}

/// Scores each statement by the words it shares with a question, and puts the statements in order.
fn rank(found: &mut [Statement], wanted: &HashSet<String>, cues: &HashSet<&'static str>) {
    for s in found.iter_mut() {
        let shares = |name: &String| !wanted.is_disjoint(&words(name));
        let columns = s.columns.iter().filter(|name| shares(name)).count() as i64;
        let rows = s.rows.iter().filter(|name| shares(name)).count() as i64;
        s.score = 3 * columns.min(1) + columns.min(2) - columns.min(1) + 2 * rows.min(1) + rows.min(2) - rows.min(1)
            + if s.cues.iter().any(|cue| cues.contains(cue)) { 2 } else { 0 };
    }
    found.sort_by(|a, b| {
        (-a.score, priority(a.kind), -a.weight, a.text.as_str()).cmp(&(-b.score, priority(b.kind), -b.weight, b.text.as_str()))
    });
    let top = found.first().map_or(0, |s| s.score);
    for s in found.iter_mut().take(3) {
        s.selected = top > 0 && s.score == top;
    }
}

/// The words of a text as they are written. What follows a degree sign is a unit and no word.
pub fn cased(said: &str) -> Vec<String> {
    let mut out = vec![];
    let mut cur = String::new();
    let mut unit = false;
    let mut before = None;
    for c in said.chars() {
        if c.is_alphanumeric() {
            if cur.is_empty() {
                unit = before == Some('\u{b0}');
            }
            cur.push(c);
        } else {
            if !cur.is_empty() && !unit {
                out.push(std::mem::take(&mut cur));
            }
            cur.clear();
        }
        before = Some(c);
    }
    if !cur.is_empty() && !unit {
        out.push(cur);
    }
    out
}

/// Says whether two words are one name. A name of one or two letters is matched as
/// written, capitals and all.
fn alike(a: &str, b: &str) -> bool {
    if a.chars().count() <= 2 || b.chars().count() <= 2 {
        return a == b;
    }
    stem(&a.to_lowercase()) == stem(&b.to_lowercase())
}

/// Where a name stands in a sentence, as whole words in order.
fn stands(said: &[String], name: &[String]) -> Option<usize> {
    if name.is_empty() || name.len() > said.len() {
        return None;
    }
    let a_letter = name.len() == 1 && matches!(name[0].as_str(), "a" | "A" | "I" | "i");
    (0..=said.len() - name.len()).find(|&k| {
        if !name.iter().enumerate().all(|(j, word)| alike(&said[k + j], word)) {
            return false;
        }
        let after = said.get(k + 1).map(|w| w.to_lowercase()).unwrap_or_default();
        !(a_letter && !after.is_empty() && !listed(AFTER_A_LETTER, &after))
    })
}

/// The ways a row may be named: by its whole label, and by what stands before a bracket
/// or a comma in it.
fn ways(label: &str) -> Vec<Vec<String>> {
    let whole = cased(label);
    let mut head = label;
    for mark in ['(', ','] {
        if let Some(at) = head.find(mark) {
            head = &head[..at];
        }
    }
    let short = cased(head);
    if short == whole || short.is_empty() {
        vec![whole]
    } else {
        vec![whole, short]
    }
}

/// A column, a row or a value of a category that a sentence names, with where it stands
/// in the sentence.
#[derive(Clone, Debug)]
struct Named {
    at: usize,
    length: usize,
    name: String,
    /// The row, when a row is named.
    row: Option<usize>,
    /// The column, by its place in the table, when a column or a value of it is named.
    column: Option<usize>,
}

impl Named {
    /// Whether this name lies inside another, longer one.
    fn within(&self, other: &Named) -> bool {
        other.length > self.length && self.inside(other)
    }

    fn inside(&self, other: &Named) -> bool {
        other.at <= self.at && self.at + self.length <= other.at + other.length
    }
}

/// Finds the columns and the rows a sentence names: the columns named, and the rows and
/// the values of categories named, each in the order the sentence names them. A name that
/// lies inside a longer name is not counted.
fn mentioned(t: &Table, said: &[String]) -> (Vec<Named>, Vec<Named>) {
    let mut columns: Vec<Named> = vec![];
    for (k, c) in t.columns.iter().enumerate() {
        if !(c.kind == "number" || c.kind == "category") {
            continue;
        }
        let name = cased(&c.name);
        if let Some(at) = stands(said, &name) {
            columns.push(Named { at, length: name.len(), name: c.name.clone(), row: None, column: Some(k) });
        }
    }
    let kept: Vec<bool> = columns.iter().map(|x| !columns.iter().any(|o| x.within(o))).collect();
    let mut columns: Vec<Named> = columns.into_iter().zip(kept).filter(|(_, keep)| *keep).map(|(x, _)| x).collect();
    let mut named: Vec<Named> = vec![];
    if t.keyed {
        for (i, label) in t.labels.iter().enumerate() {
            for way in ways(label) {
                if let Some(at) = stands(said, &way) {
                    named.push(Named { at, length: way.len(), name: label.clone(), row: Some(i), column: None });
                    break;
                }
            }
        }
    }
    for (k, c) in t.columns.iter().enumerate() {
        if c.kind != "category" {
            continue;
        }
        let mut seen: HashSet<String> = HashSet::new();
        for cell in &c.cells {
            if seen.contains(&norm(cell)) || is_blank(cell) {
                continue;
            }
            seen.insert(norm(cell));
            for way in ways(cell) {
                if let Some(at) = stands(said, &way) {
                    named.push(Named { at, length: way.len(), name: cell.clone(), row: None, column: Some(k) });
                    break;
                }
            }
        }
    }
    let kept: Vec<bool> =
        named.iter().map(|x| !columns.iter().any(|o| x.within(o) || x.inside(o)) && !named.iter().any(|o| x.within(o))).collect();
    let mut named: Vec<Named> = named.into_iter().zip(kept).filter(|(_, keep)| *keep).map(|(x, _)| x).collect();
    columns.sort_by(|a, b| (a.at, &a.name).cmp(&(b.at, &b.name)));
    named.sort_by(|a, b| (a.at, &a.name).cmp(&(b.at, &b.name)));
    (columns, named)
}

/// Reads a sentence as a claim about a table, and tests the claim against the rows.
///
/// Four shapes of claim are read: one column rises or falls with another, one row or
/// category is higher or lower than another, one row is the highest or the lowest, and a
/// column is the same for some rows or for all. A sentence that negates, or that has none
/// of these shapes, is not read. Neither is one whose column, rows and verb stand far
/// apart: a claim is read only where it is plainly made.
///
/// `laid` is the layouts of the table, as `matrices` gives them. The answer is what the
/// sentence was read as, with `carried`, `flipped` or `open` and the rows that decide it;
/// or `None` when the sentence was not read as a claim.
pub fn read_claim(t: &Table, sentence: &str, laid: &[Matrix]) -> Option<Claim> {
    if tokens(sentence).iter().any(|w| listed(NEGATIONS, w)) {
        return None;
    }
    let mut clause = String::new();
    for c in sentence.chars().chain([';']) {
        if matches!(c, ';' | ':' | '\u{2014}') {
            if let Some(found) = claim_in(t, &cased(&clause), laid) {
                return Some(found);
            }
            clause.clear();
        } else {
            clause.push(c);
        }
    }
    None
}

/// Reads one clause as a claim.
fn claim_in(t: &Table, said: &[String], laid: &[Matrix]) -> Option<Claim> {
    let low: Vec<String> = said.iter().map(|w| w.to_lowercase()).collect();
    let have: HashSet<&str> = low.iter().map(String::as_str).collect();
    let (columns, named) = mentioned(t, said);
    let numbers: Vec<&Named> = columns.iter().filter(|x| x.column.is_some_and(|c| t.columns[c].kind == "number")).collect();
    let has = |list: &str| list.split_ascii_whitespace().any(|w| have.contains(w));
    let (up, down, high, low_end) = (has(UP), has(DOWN), has(cue("high")), has(cue("low")));
    let (more, less) = (has(MORE), has(LESS));
    let than = have.contains("than");
    let made = |reads: String, verdict: &'static str, by: Vec<String>, why: String| Some(Claim { reads_as: reads, verdict, by, why });
    let close = |parts: &[&Named], verbs: &[&str]| -> bool {
        let mut at: Vec<usize> = parts.iter().map(|x| x.at).collect();
        at.extend(low.iter().position(|w| verbs.iter().any(|list| listed(list, w))));
        at.iter().max().unwrap_or(&0) - at.iter().min().unwrap_or(&0) <= REACH
    };

    // "y falls as x rises" names both ways: the two columns then move against each other. So
    // does one "falls" alone. Two that fall, or any that rise with none that fall, move together.
    let ups = low.iter().filter(|w| listed(UP, w)).count();
    let downs = low.iter().filter(|w| listed(DOWN, w)).count();
    let together = (ups > 0 && downs == 0) || (ups == 0 && downs >= 2);
    if (ups > 0 || downs > 0) && numbers.len() == 2 && !than && close(&numbers, &[UP, DOWN]) {
        let (a, b) = (numbers[0].column?, numbers[1].column?);
        let (x, y) = (&t.columns[a.min(b)], &t.columns[a.max(b)]);
        let rows: Vec<usize> = (0..t.n()).filter(|&i| !x.blank[i] && !y.blank[i]).collect();
        if rows.len() > 300 {
            return None;
        }
        let (same, other, _, first_same, first_other) = pairs(x, y, &rows);
        let (against, against_pair) = if together { (other, first_other) } else { (same, first_same) };
        let reads = if together { format!("{} rises with {}", y.name, x.name) } else { format!("{} falls as {} rises", y.name, x.name) };
        if let (true, Some((i, j))) = (against > 0, against_pair) {
            let why = format!(
                "{} has {} {} and {} {}; {} has {} {} and {} {}.",
                t.labels[i], x.name, x.cells[i], y.name, y.cells[i], t.labels[j], x.name, x.cells[j], y.name, y.cells[j]
            );
            return made(reads, "flipped", vec![t.labels[i].clone(), t.labels[j].clone()], why);
        }
        let carried = if together { same } else { other } > 0;
        return made(reads, if carried { "carried" } else { "open" }, vec![], String::new());
    }

    if than && more != less && numbers.len() == 1 && named.len() == 2 && close(&[numbers[0], &named[0], &named[1]], &[MORE, LESS]) {
        let y = &t.columns[numbers[0].column?];
        let (first, second) = if more { (&named[0], &named[1]) } else { (&named[1], &named[0]) };
        let reads = format!("{} is higher for {} than for {}", y.name, first.name, second.name);
        if let (Some(r1), Some(r2)) = (first.row, second.row) {
            let (Some(a), Some(b)) = (&y.values[r1], &y.values[r2]) else {
                return made(reads, "open", vec![], String::new());
            };
            let how = compare(a, b);
            let why = if how == '<' { format!("{} has {} against {}.", first.name, y.cells[r1], y.cells[r2]) } else { String::new() };
            let verdict = match how {
                '>' => "carried",
                '<' => "flipped",
                _ => "open",
            };
            return made(reads, verdict, vec![], why);
        }
        if let (Some(of_first), Some(of_second)) = (first.column, second.column) {
            if of_first == of_second {
                for m in laid {
                    if m.wide || m.subject != t.columns[of_first].name || m.y != y.name {
                        continue;
                    }
                    let place = |x: &Named| m.subjects.iter().position(|s| norm(s) == norm(&x.name));
                    // the reference fails here when a value named is no subject of the layout
                    let (Some(i), Some(j)) = (place(first), place(second)) else {
                        continue;
                    };
                    let shared: Vec<usize> =
                        (0..m.contexts.len()).filter(|&k| m.cells.contains_key(&(i, k)) && m.cells.contains_key(&(j, k))).collect();
                    let how_each: Vec<char> = shared.iter().map(|&k| compare(&m.cells[&(i, k)].0, &m.cells[&(j, k)].0)).collect();
                    let against_in: Vec<usize> = shared.iter().zip(&how_each).filter(|(_, &h)| h == '<').map(|(&k, _)| k).collect();
                    if let Some(&k) = against_in.first() {
                        let by = against_in.iter().take(3).map(|&k| m.contexts[k].clone()).collect();
                        let why =
                            format!("under {}, {} has {} against {}.", m.contexts[k], first.name, m.cells[&(i, k)].1, m.cells[&(j, k)].1);
                        return made(reads, "flipped", by, why);
                    }
                    let carried = !how_each.is_empty() && how_each.iter().all(|&h| h == '>');
                    return made(reads, if carried { "carried" } else { "open" }, vec![], String::new());
                }
            }
        }
        return None;
    }

    let rows_named: Vec<&Named> = named.iter().filter(|x| x.row.is_some()).collect();
    if high != low_end && numbers.len() == 1 && named.len() == 1 && rows_named.len() == 1 && !(up || down) && !than {
        let (c, r) = (&t.columns[numbers[0].column?], rows_named[0].row?);
        if !close(&[numbers[0], rows_named[0]], &[cue("high"), cue("low")]) {
            return None;
        }
        let reads = format!("{} is {} for {}", c.name, if high { "highest" } else { "lowest" }, rows_named[0].name);
        let Some(mine) = &c.values[r] else {
            return made(reads, "open", vec![], String::new());
        };
        let others: Vec<(usize, &Quantity)> =
            c.present().into_iter().filter(|&i| i != r).filter_map(|i| Some((i, c.values[i].as_ref()?))).collect();
        let beyond = if high { '>' } else { '<' };
        for &(i, v) in &others {
            if compare(v, mine) == beyond {
                let why = format!("{} has {} against {}.", t.labels[i], c.cells[i], c.cells[r]);
                return made(reads, "flipped", vec![t.labels[i].clone()], why);
            }
        }
        let carried = !others.is_empty() && others.iter().all(|&(_, v)| compare(mine, v) == beyond);
        return made(reads, if carried { "carried" } else { "open" }, vec![], String::new());
    }

    if has(cue("same")) && !columns.is_empty() && !(up || down || high || low_end || more || less) {
        let first = &columns[0];
        let last = (first.at + first.length) as isize - 1;
        let by = low.iter().enumerate().any(|(k, w)| {
            let k = k as isize;
            listed(cue("same"), w) && ((1..=6).contains(&(k - last)) || (1..=2).contains(&(first.at as isize - k)))
        });
        if !by {
            return None;
        }
        let c = &t.columns[first.column?];
        let chosen: Vec<usize> = rows_named.iter().filter_map(|x| x.row).collect();
        if chosen.len() < 2 && !has(EVERY) {
            return None;
        }
        let rows: Vec<usize> = if chosen.len() >= 2 { chosen.clone() } else { (0..t.n()).collect() };
        let rows: Vec<usize> = rows.into_iter().filter(|&i| !c.blank[i]).collect();
        let whom = if chosen.len() >= 2 {
            join(&chosen.iter().map(|&i| t.labels[i].clone()).collect::<Vec<_>>(), 6)
        } else {
            "all rows".to_string()
        };
        let reads = format!("{} is the same for {whom}", c.name);
        let mut unsure = false;
        for a in 0..rows.len() {
            for b in a + 1..rows.len() {
                let (i, j) = (rows[a], rows[b]);
                let how = c.differ(i, j);
                if how == '!' {
                    let why = format!("{} has {} and {} has {}.", t.labels[i], c.cells[i], t.labels[j], c.cells[j]);
                    return made(reads, "flipped", vec![t.labels[i].clone(), t.labels[j].clone()], why);
                }
                unsure = unsure || how == '?';
            }
        }
        return made(reads, if unsure || rows.len() < 2 { "open" } else { "carried" }, vec![], String::new());
    }
    None
}

/// Says what one table shows.
///
/// Without a question, the caption is what is asked, or the heading. `graph` is terms with
/// what they mean, as a term graph of martial gives them: a word of the question that a
/// term's meaning holds reaches the row or the column the term names. `limit` is how many
/// statements to give; zero gives all. `ident` is the name of the table in the answer.
///
/// The answer holds the table's columns as read, its statements in order, the first of
/// them as what the table says, and the sentences about it read as claims and tested.
pub fn say(raw: &Raw, question: &str, graph: &[Value], limit: usize, ident: &str) -> Value {
    let mut t = build(raw);
    let mut found = statements(&mut t);
    let (source, wanted, cues) = query(&t, question, graph);
    rank(&mut found, &wanted, &cues);
    let chosen: Vec<&Statement> = found.iter().filter(|s| s.selected).collect();
    let laid = matrices(&t);
    let mut claims: Vec<Value> = vec![];
    let mut unread = 0;
    for mention in &t.raw.mentions {
        match read_claim(&t, &mention.text, &laid) {
            None => unread += 1,
            Some(claim) => claims.push(json!({
                "sentence": mention.text,
                "at": mention.at,
                "source": mention.source,
                "reads_as": claim.reads_as,
                "verdict": claim.verdict,
                "by": claim.by,
                "why": claim.why,
            })),
        }
    }
    let given = if limit == 0 { &found[..] } else { &found[..found.len().min(limit)] };
    let says: Vec<&str> = if chosen.is_empty() {
        found.iter().take(3).map(|s| s.text.as_str()).collect()
    } else {
        chosen.iter().map(|s| s.text.as_str()).collect()
    };
    let columns: Vec<Value> = t
        .columns
        .iter()
        .map(|c| json!({"name": c.name, "kind": c.kind, "unit": c.unit, "blanks": c.blank.iter().filter(|b| **b).count()}))
        .collect();
    let stated: Vec<Value> = given
        .iter()
        .map(|s| {
            json!({
                "kind": s.kind,
                "text": s.text,
                "columns": s.columns,
                "rows": s.rows,
                "carried": s.carried,
                "open": s.open,
                "score": s.score,
                "selected": s.selected,
            })
        })
        .collect();
    json!({
        "id": ident,
        "at": raw.at,
        "caption": raw.caption,
        "heading": raw.heading,
        "label": raw.label,
        "rows": t.n(),
        "columns": columns,
        "selection": if chosen.is_empty() { "none" } else { source },
        "says": says,
        "statements": stated,
        "kept": found.len(),
        "claims": claims,
        "unread": unread,
        "notes": t.notes,
    })
}

/// Says what each table of a text shows.
///
/// `raws` is the tables, as `read_text` gives them, and `name` what the text is called.
/// An empty question asks each table its own caption. The answer is in the format
/// `numbers/0`: the tables, and how many claims about them a row goes against.
pub fn convert(raws: &[Raw], name: &str, question: &str, graph: &[Value], limit: usize) -> Value {
    let tables: Vec<Value> = raws.iter().enumerate().map(|(k, raw)| say(raw, question, graph, limit, &format!("t{}", k + 1))).collect();
    let flipped = tables
        .iter()
        .flat_map(|table| table["claims"].as_array().into_iter().flatten())
        .filter(|claim| claim["verdict"] == "flipped")
        .count();
    json!({"format": FORMAT, "file": name, "question": question, "tables": tables, "flipped": flipped})
}

/// Says what each view of a chart shows.
///
/// A chart is a table and a choice of its columns. Each view is asked as a question made
/// of the columns it draws, so that what is said of a scatter of two columns is how one
/// moves with the other. `spec` is a view spec of spectacular: its `views`, each with a
/// `type` and the fields it draws. `raw` is the table the spec names as its data. The
/// answer is in the format `numbers/0`, with one entry for each view.
pub fn views(spec: &Map<String, Value>, raw: &Raw, name: &str, graph: &[Value], limit: usize) -> Value {
    let mut tables: Vec<Value> = vec![];
    let listed = spec.get("views").and_then(Value::as_array).map(Vec::as_slice).unwrap_or(&[]);
    for (k, view) in listed.iter().filter_map(Value::as_object).enumerate() {
        let kind = view.get("type").map_or(String::new(), shown);
        let drawn: Vec<String> = VIEW_FIELDS.iter().filter_map(|f| view.get(*f).and_then(Value::as_str)).map(String::from).collect();
        let asks = match kind.as_str() {
            "scatter" | "scatter3d" | "density" => " trend",
            "bars" | "histogram" | "matrix" => " count",
            _ => "",
        };
        let question = drawn.join(" ") + asks;
        let ident = view.get("id").map_or_else(|| format!("view{}", k + 1), shown);
        let mut table = say(raw, &question, graph, limit, &ident);
        let title = view.get("title").filter(|title| truthy(title)).map_or_else(|| format!("{kind} of {}", join(&drawn, 6)), shown);
        table["caption"] = Value::String(title);
        tables.push(table);
    }
    if tables.is_empty() {
        tables.push(say(raw, "", graph, limit, "t1"));
    }
    json!({"format": FORMAT, "file": name, "question": "", "tables": tables, "flipped": 0})
}

/// The sentences of a text as mentions of a table, for a text that is all about one table.
pub fn mentions_of(said: &str, at: &str, source: &str) -> Vec<Mention> {
    sentences(said).into_iter().map(|(_, sentence)| Mention { text: sentence, at: at.to_string(), source: source.to_string() }).collect()
}
