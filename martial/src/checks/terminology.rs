//! `terminology`: the text against a term graph (`--terms`, `--own-terms`).
//!
//! The text is read as a sequence of units (sentences and table rows), each naming
//! terms of the graph. A term is settled at a unit when the audience holds it, or when
//! the text has introduced it by then: set it off where it says what it means, named a
//! section after it, or linked to the file that defines it. An own term used before it
//! is settled is a problem; so is a sentence that explains a term the audience holds, or
//! gives such a term another meaning.
//!
//! Whether a word is used as the term or as an everyday word is decided by its company:
//! a use counts when the unit also names a term the graph joins it to. Uses without
//! company are listed in the report and judged by nobody.

use std::collections::{BTreeSet, HashMap, HashSet};

use serde::Serialize;

use super::{problem, Ctx, Out, Problem};
use crate::doc::{truncate, Document, EnvClass, Format, Pos, Span};
use crate::terms::{content, defining, expansion, introduces, toks, Graph, Hit, Reading, Scope, Toks};

/// How far the graph's joins reach when two meanings of a word are compared.
const HOPS: usize = 2;
const MEANING: usize = 160;

#[derive(Clone, Debug, Serialize)]
pub struct TermUse {
    pub term: String,
    pub scope: Scope,
    pub uses: usize,
    /// Where the sentence of its first use starts.
    pub first: String,
    /// Where the term stands in the use the state is about: the first judged use the text had
    /// not settled, or else the first use.
    pub at: String,
    /// The sentence or table row of that use, as it was read.
    pub sentence: String,
    /// `accepted`, `defined here`, `introduced`, `by reference`, `introduced later`,
    /// `not introduced` or `not judged`.
    pub state: &'static str,
    /// Where the text introduces it, or links to the file that defines it.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub introduced: Option<String>,
    /// The sense the use at `at` is read in, when the graph gives the term several.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub read_as: Option<String>,
    /// Own terms its meaning names that the text has not introduced by its first use.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub rests_on: Vec<String>,
}

/// The part of the graph the text touches, with what the text settles about it.
#[derive(Clone, Debug, Default, Serialize)]
pub struct Terminology {
    pub graphs: Vec<String>,
    pub terms: usize,
    pub used: Vec<TermUse>,
    /// Terms that are everyday words and were therefore not looked for.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub everyday: Vec<String>,
}

struct Unit<'a> {
    text: &'a str,
    span: Span,
    section: usize,
    env: EnvClass,
    row: bool,
    toks: Toks,
    hits: Vec<Hit>,
    words: BTreeSet<String>,
}

/// The index of the unit a position falls in, or of the first unit after it.
fn unit_at(units: &[Unit], p: Pos) -> usize {
    units
        .iter()
        .position(|u| u.span.contains(p))
        .or_else(|| units.iter().position(|u| u.span.start.file == p.file && u.span.start > p))
        .unwrap_or(units.len())
}

/// Where the `nth` whole-word occurrence of `word` stands in the source lines of a span.
fn locate(doc: &Document, span: Span, word: &str, nth: usize) -> Option<Pos> {
    let lines = doc.lines.get(span.start.file as usize)?;
    let w: Vec<char> = word.chars().collect();
    let mut seen = 0;
    for l in span.start.line..=span.end.line.max(span.start.line) {
        let cs: Vec<char> = lines.get(l as usize - 1)?.chars().flat_map(char::to_lowercase).collect();
        let from = if l == span.start.line { span.start.col as usize - 1 } else { 0 };
        let mut i = from;
        while i + w.len() <= cs.len() {
            let whole = cs[i..i + w.len()] == w[..]
                && (i == 0 || !cs[i - 1].is_alphanumeric())
                && !cs.get(i + w.len()).is_some_and(|c| c.is_alphanumeric());
            if whole {
                if seen == nth {
                    return Some(Pos { file: span.start.file, line: l, col: i as u32 + 1 });
                }
                seen += 1;
                i += w.len();
            } else {
                i += 1;
            }
        }
    }
    None
}

/// Where the term of `hit` stands in the source of its unit.
fn seat(doc: &Document, u: &Unit, hit: &Hit) -> Option<Pos> {
    let word = &u.toks.parts[hit.start].low;
    let nth = u.toks.parts[..hit.start].iter().filter(|q| q.low == *word).count();
    locate(doc, u.span, word, nth)
}

/// The use a report names: where the term stands, and its unit as read.
fn use_of(doc: &Document, u: &Unit, hit: &Hit) -> (String, String) {
    let at = doc.at(seat(doc, u, hit).unwrap_or(u.span.start));
    (at, u.text.split_whitespace().collect::<Vec<_>>().join(" "))
}

/// A problem about the term at `hit`: located at the term, quoting the unit.
fn at_hit(doc: &Document, code: &'static str, u: &Unit, hit: &Hit, message: String, key: String) -> Problem {
    let mut p = problem(doc, code, u.span, u.section, message, key);
    if let Some(pos) = seat(doc, u, hit) {
        p.at = doc.at(pos);
        p.line = pos.line;
        p.col = pos.col;
        p.order = (pos.file as u32, pos.line, pos.col);
    }
    p
}

/// True when two meanings are made of the same content words.
fn same(a: &str, b: &str) -> bool {
    let words = content(&toks(a));
    !words.is_empty() && words == content(&toks(b))
}

/// A context after "reads as": "in hinde" for the context "hinde", and "in synthesis" as it is.
fn within(context: &str) -> String {
    let low = context.to_lowercase();
    if ["in ", "for ", "as ", "of "].iter().any(|p| low.starts_with(p)) {
        let mut rest = context.chars();
        let first: String = rest.next().into_iter().flat_map(char::to_lowercase).collect();
        format!("{first}{}", rest.as_str())
    } else {
        format!("in {context}")
    }
}

fn times(n: usize) -> String {
    match n {
        1 => "once".into(),
        2 => "twice".into(),
        n => format!("{n} times"),
    }
}

fn meaning(g: &Graph, k: usize) -> String {
    let t = &g.terms[k];
    if t.definition.is_empty() {
        "the graph gives it no definition".into()
    } else {
        format!("\"{}\"", truncate(&t.definition, MEANING))
    }
}

pub fn terminology(ctx: &Ctx, out: &mut Out) {
    let Some(g) = ctx.terms else { return };
    out.ran("terminology");
    let doc = ctx.doc;

    // The units in reading order. Sentences already are; a Markdown table row goes where it stands.
    let mut units: Vec<Unit> = doc
        .sentences
        .iter()
        .filter(|s| s.env != EnvClass::Quote)
        .map(|s| Unit {
            text: &s.text,
            span: s.span,
            section: s.section,
            env: s.env,
            row: false,
            toks: Toks::default(),
            hits: vec![],
            words: BTreeSet::new(),
        })
        .collect();
    if doc.format == Format::Markdown {
        units.extend(doc.rows.iter().map(|r| Unit {
            text: &r.text,
            span: r.span,
            section: r.section,
            env: EnvClass::None,
            row: true,
            toks: Toks::default(),
            hits: vec![],
            words: BTreeSet::new(),
        }));
        units.sort_by_key(|u| (u.span.start.line, u.span.start.col));
    }
    for u in &mut units {
        u.toks = toks(u.text);
        u.hits = g.find(&u.toks);
        u.words = content(&u.toks);
    }

    // Files of the graph this document is, or links to.
    let here: HashSet<usize> =
        doc.paths.iter().filter_map(|p| p.canonicalize().ok()).filter_map(|p| g.files.iter().position(|f| *f == p)).collect();
    let mut linked: HashMap<usize, usize> = HashMap::new();
    for l in &doc.links {
        let target = l.target.split('#').next().unwrap_or("");
        if target.is_empty() || target.contains("://") {
            continue;
        }
        let Ok(path) = ctx.doc_dir.join(target).canonicalize() else { continue };
        if let Some(f) = g.files.iter().position(|f| *f == path) {
            let at = unit_at(&units, l.span.start);
            let e = linked.entry(f).or_insert(at);
            *e = (*e).min(at);
        }
    }

    // Where the text introduces each term: set off, or the title of a section.
    let mut intro: HashMap<usize, (usize, Pos)> = HashMap::new();
    let mut note = |k: usize, at: usize, p: Pos| {
        let e = intro.entry(k).or_insert((at, p));
        if at < e.0 {
            *e = (at, p);
        }
    };
    for e in &doc.emphasis {
        if let Some(slot) = g.exactly(e.text.trim_matches(|c: char| !c.is_alphanumeric())) {
            let at = unit_at(&units, e.span.start);
            slot.each().for_each(|k| note(k, at, e.span.start));
        }
    }
    // A sentence may also introduce a term in words alone: "we call these adapters bridges".
    for (at, u) in units.iter().enumerate().filter(|(_, u)| !u.row) {
        for h in &u.hits {
            let term: String = u.toks.parts[h.start..h.start + h.len].iter().map(|p| p.low.as_str()).collect::<Vec<_>>().join(" ");
            if introduces(u.text, &term) {
                h.slot.each().for_each(|k| note(k, at, u.span.start));
            }
        }
    }
    for (s, sec) in doc.sections.iter().enumerate().skip(1) {
        let title = sec.title.trim_start_matches(|c: char| c.is_ascii_digit() || matches!(c, '.' | ' ' | ')'));
        let title = ["The ", "A ", "An "].iter().find_map(|a| title.strip_prefix(a)).unwrap_or(title);
        if let Some(slot) = g.exactly(title) {
            let at = units.iter().position(|u| u.section >= s).unwrap_or(units.len());
            slot.each().for_each(|k| note(k, at, sec.span.start));
        }
    }

    // The unit from which a term is settled, and how.
    let settled = |k: usize| -> Option<(usize, &'static str, Option<String>)> {
        if g.origin[k].is_some_and(|f| here.contains(&f)) {
            return Some((0, "defined here", None));
        }
        let by_intro = intro.get(&k).map(|&(at, p)| (at, "introduced", Some(doc.at(p))));
        let by_link = g.origin[k].and_then(|f| linked.get(&f)).map(|&at| {
            let p = units.get(at).map(|u| doc.at(u.span.start));
            (at, "by reference", p)
        });
        match (by_intro, by_link) {
            (Some(a), Some(b)) => Some(if b.0 < a.0 { b } else { a }),
            (a, b) => a.or(b),
        }
    };

    let mut reach: HashMap<usize, BTreeSet<usize>> = HashMap::new();
    let mut reach_of = |k: usize| -> BTreeSet<usize> {
        reach
            .entry(k)
            .or_insert_with(|| {
                let mut all: BTreeSet<usize> = g.near[k].clone();
                let mut edge = all.clone();
                for _ in 1..HOPS {
                    edge = edge.iter().flat_map(|&n| g.near[n].iter().copied()).filter(|n| !all.contains(n)).collect();
                    all.extend(edge.iter().copied());
                }
                all.remove(&k);
                all
            })
            .clone()
    };
    // A use is judged when the word cannot be an everyday word (it is written with capitals, or
    // the term holds another term), or when the unit shares words with what the term means.
    let judged = |k: usize, u: &Unit, h: &Hit| -> Option<Reading> {
        let short = u.toks.compounds[u.toks.parts[h.start].compound].chars().skip(1).any(char::is_uppercase);
        // A term the text itself introduces is a term wherever the text uses it.
        let sure = short || g.holds[k] || intro.contains_key(&k);
        g.reading(k, &u.words).or_else(|| sure.then(|| Reading { sense: None, shared: vec![] }))
    };

    let mut uses: HashMap<usize, Vec<(usize, usize)>> = HashMap::new();
    for (ui, u) in units.iter().enumerate() {
        for (hi, h) in u.hits.iter().enumerate() {
            for k in h.slot.each() {
                uses.entry(k).or_default().push((ui, hi));
            }
        }
    }
    let mut order: Vec<usize> = uses.keys().copied().collect();
    order.sort_by_key(|k| (uses[k][0], *k));

    let mut report = Terminology { graphs: g.inputs.clone(), terms: g.terms.len(), used: vec![], everyday: g.everyday.clone() };
    for &k in &order {
        let t = &g.terms[k];
        let list = &uses[&k];
        let (first_u, first_h) = list[0];
        let first = doc.at(units[first_u].span.start);
        let (mut at, mut sentence) = use_of(doc, &units[first_u], &units[first_u].hits[first_h]);
        if g.scope(k) == Scope::Accepted {
            report.used.push(TermUse {
                term: t.term.clone(),
                scope: Scope::Accepted,
                uses: list.len(),
                first,
                at,
                sentence,
                state: "accepted",
                introduced: None,
                read_as: None,
                rests_on: vec![],
            });
            continue;
        }
        let ground = settled(k);
        let open: Vec<(usize, usize)> = list.iter().copied().filter(|&(ui, _)| ground.as_ref().is_none_or(|s| ui < s.0)).collect();
        let hit = open.iter().copied().find_map(|(ui, hi)| judged(k, &units[ui], &units[ui].hits[hi]).map(|r| (ui, hi, r)));
        let mut state = match (&ground, open.is_empty(), &hit) {
            (Some(s), true, _) => s.1,
            (_, _, None) => "not judged",

            (Some(_), _, _) => "introduced later",
            (None, _, _) => "not introduced",
        };
        let introduced = ground.as_ref().and_then(|s| s.2.clone());
        let by_link = ground.as_ref().is_some_and(|s| s.1 == "by reference");
        let mut rests_on = vec![];
        let mut read_as = None;
        if let Some((ui, hi, reading)) = hit {
            let sense = reading.sense.and_then(|i| t.senses.get(i));
            read_as = sense.map(|s| s.context.clone());
            // What the term's meaning names and the text has not settled by this use.
            let stated = sense.map(|s| s.meaning.as_str()).unwrap_or(&t.definition);
            let named: BTreeSet<usize> = g.find(&toks(stated)).into_iter().filter_map(|h| h.slot.own).filter(|&n| n != k).collect();
            rests_on = named.into_iter().filter(|&n| settled(n).is_none_or(|s| s.0 > ui)).map(|n| g.terms[n].term.clone()).collect();
            let u = &units[ui];
            (at, sentence) = use_of(doc, u, &u.hits[hi]);
            let message = match &introduced {
                Some(at) if state == "introduced later" && by_link => {
                    format!("\"{}\" is used here, but the text links to the file that defines it only at {at}; move the link before this first use", t.term)
                }
                Some(at) if state == "introduced later" => {
                    format!("\"{}\" is used here, but the text introduces it only at {at}; move the introduction to this first use", t.term)
                }
                _ => {
                    let means = match sense {
                        Some(s) => format!("Here it reads as {}: \"{}\"", within(&s.context), truncate(&s.meaning, MEANING)),
                        None => format!("It means {}", meaning(g, k)),
                    };
                    // The evidence for reading the word as the term: the words the sentence shares with that meaning.
                    let shared =
                        if reading.shared.is_empty() { String::new() } else { format!(" (shared words: {})", reading.shared.join(", ")) };
                    let mut m = format!(
                        "\"{}\" is the project's own term; this text uses it {} and does not introduce it. {means}{shared}.",
                        t.term,
                        times(open.len())
                    );
                    if !rests_on.is_empty() {
                        m.push_str(&format!(" That meaning names {}, which the text has not introduced either.", rests_on.join(", ")));
                    }
                    if let Some(a) = u.hits[hi].slot.accepted {
                        m.push_str(&format!(" The audience holds the same word as an accepted term: {}.", meaning(g, a)));
                    }
                    m
                }
            };
            // The readers hold the same word with the same meaning: there is nothing to introduce.
            if u.hits[hi].slot.accepted.is_some_and(|a| same(stated, &g.terms[a].definition)) {
                state = "accepted";
                rests_on.clear();
            } else {
                out.problems.push(at_hit(doc, "term_not_introduced", u, &u.hits[hi], message, t.term.clone()));
            }
        }
        if read_as.is_none() {
            // A term the text settled before using it: the sense its first use is read in.
            let sense = g.reading(k, &units[first_u].words).and_then(|r| r.sense).and_then(|i| t.senses.get(i));
            read_as = sense.map(|s| s.context.clone());
        }
        report.used.push(TermUse {
            term: t.term.clone(),
            scope: Scope::Own,
            uses: list.len(),
            first,
            at,
            sentence,
            state,
            introduced,
            read_as,
            rests_on,
        });
    }

    // A term the audience holds, set off in a sentence that says what it means.
    let mut told: HashSet<usize> = HashSet::new();
    for e in &doc.emphasis {
        let text = e.text.trim_matches(|c: char| !c.is_alphanumeric());
        let Some(slot) = g.exactly(text) else { continue };
        let Some(a) = slot.accepted else { continue };
        let Some(u) = units.get(unit_at(&units, e.span.start)).filter(|u| u.span.contains(e.span.start)) else { continue };
        let starts_row = u.row && u.hits.first().is_some_and(|h| h.slot.accepted == Some(a) && h.start <= 1);
        if g.origin[a].is_some_and(|f| here.contains(&f)) || !(starts_row || defining(u.text, text, u.env)) || !told.insert(a) {
            continue;
        }
        let Some(h) = u.hits.iter().find(|h| h.slot.accepted == Some(a)) else { continue };
        let name = &g.terms[a].term;
        let beside: BTreeSet<usize> = u.hits.iter().filter(|o| o.start != h.start).flat_map(|o| o.slot.each()).collect();
        let theirs = reach_of(a);
        let other = slot.own.filter(|&own| !g.terms[own].senses.is_empty() || !same(&g.terms[own].definition, &g.terms[a].definition));
        let (code, message) = if let Some(own) = other {
            (
                "accepted_term_redefined",
                format!(
                    "\"{name}\" is the project's own term ({}) and a term the audience already holds ({}); a reader will take the accepted one",
                    meaning(g, own),
                    meaning(g, a)
                ),
            )
        } else if !theirs.is_empty() && !beside.is_empty() && beside.is_disjoint(&theirs) {
            let company: Vec<&str> = g.near[a].iter().take(5).map(|&n| g.terms[n].term.as_str()).collect();
            (
                "accepted_term_redefined",
                format!(
                    "this sentence gives \"{name}\" a meaning that names none of the terms the accepted one stands with ({}); the audience holds it as {}",
                    company.join(", "),
                    meaning(g, a)
                ),
            )
        } else {
            let compared = if theirs.is_empty() { "; the graph gives nothing to compare the sense with" } else { "" };
            ("accepted_term_explained", format!("the audience holds \"{name}\"; this sentence says what it means{compared}"))
        };
        out.problems.push(at_hit(doc, code, u, h, message, name.clone()));
    }

    // A short form the audience holds, given with its long form.
    let short: HashSet<&str> = g.accepted_short_forms().collect();
    for u in units.iter().filter(|u| !u.row) {
        for h in &u.hits {
            let Some(a) = h.slot.accepted else { continue };
            let c = u.toks.parts[h.start].compound;
            if u.toks.parts.iter().filter(|p| p.compound == c).count() != h.len {
                continue;
            }
            let raw = u.toks.compounds[c].as_str();
            let form = if short.contains(raw) {
                Some(raw.to_string())
            } else {
                crate::checks::clarity::acronym(raw).filter(|f| short.contains(f.as_str()))
            };
            let Some(form) = form else { continue };
            let Some(long) = expansion(u.text, &form) else { continue };
            if g.origin[a].is_some_and(|f| here.contains(&f)) || !told.insert(a) {
                continue;
            }
            let message = format!("the audience holds {form}; this sentence expands it (\"{long}\")");
            out.problems.push(at_hit(doc, "accepted_term_explained", u, h, message, form));
        }
    }

    out.terminology = Some(report);
}
