//! `numbers` is a port of the Python reference `ndombolo.numbers`, and the vectors in
//! `tests/fixtures/numbers` are what holds the two to one answer: each case of
//! `cases.json` must give exactly the answer `vectors.json` records for it.

use std::collections::{BTreeSet, HashMap};
use std::path::PathBuf;

use serde_json::Value;

use martial::numbers::cells::{compare, parse, INF};
use martial::numbers::read::{clean_md, clean_tex, read_text, sentences};
use martial::numbers::say::build;
use martial::numbers::{answer, load_terms, render, Request};

fn here() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("tests").join("fixtures").join("numbers")
}

fn json(file: &str) -> Value {
    let text = std::fs::read_to_string(here().join(file)).unwrap();
    serde_json::from_str(&text).unwrap()
}

/// The first place two values differ, as a JSON Pointer, with what each holds there.
fn first_difference(ours: &Value, theirs: &Value, at: String) -> Option<(String, Value, Value)> {
    match (ours, theirs) {
        (Value::Object(a), Value::Object(b)) => {
            let keys: BTreeSet<&String> = a.keys().chain(b.keys()).collect();
            for key in keys {
                let place = format!("{at}/{key}");
                match (a.get(key), b.get(key)) {
                    (Some(x), Some(y)) => {
                        if let Some(found) = first_difference(x, y, place) {
                            return Some(found);
                        }
                    }
                    (x, y) => return Some((place, x.cloned().unwrap_or(Value::Null), y.cloned().unwrap_or(Value::Null))),
                }
            }
            None
        }
        (Value::Array(a), Value::Array(b)) => {
            for (k, (x, y)) in a.iter().zip(b).enumerate() {
                if let Some(found) = first_difference(x, y, format!("{at}/{k}")) {
                    return Some(found);
                }
            }
            let k = a.len().min(b.len());
            (a.len() != b.len())
                .then(|| (format!("{at}/{k}"), a.get(k).cloned().unwrap_or(Value::Null), b.get(k).cloned().unwrap_or(Value::Null)))
        }
        _ => (ours != theirs).then(|| (at, ours.clone(), theirs.clone())),
    }
}

/// Answers one case of the folder of cases: a file, with a question, a term graph and a
/// format if the case names them.
fn run_case(case: &Value) -> Result<Value, String> {
    let terms = match case["terms"].as_str() {
        Some(file) => load_terms(&here().join(file))?,
        None => vec![],
    };
    answer(&Request {
        path: Some(here().join(case["file"].as_str().unwrap())),
        format: case["format"].as_str().map(String::from),
        question: case["question"].as_str().unwrap_or("").to_string(),
        terms,
        all: case["all"].as_bool().unwrap_or(false),
        ..Request::default()
    })
}

fn said(file: &str, question: &str) -> Value {
    answer(&Request { path: Some(here().join(file)), question: question.to_string(), ..Request::default() }).unwrap()
}

#[test]
fn the_vectors_are_what_the_reference_answers() {
    let cases = json("cases.json");
    let vectors = json("vectors.json");
    let (cases, vectors) = (cases.as_array().unwrap(), vectors.as_array().unwrap());
    assert_eq!(cases.len(), vectors.len(), "cases.json and vectors.json list different cases");
    let mut failed = vec![];
    for (case, vector) in cases.iter().zip(vectors) {
        let name = case["name"].as_str().unwrap();
        assert_eq!(vector["name"], case["name"], "the vectors are not in the order of the cases");
        match run_case(case) {
            Err(error) => failed.push(format!("{name}: could not be answered: {error}")),
            Ok(ours) => {
                if let Some((place, x, y)) = first_difference(&ours, &vector["answer"], String::new()) {
                    failed.push(format!("{name}: differs at {place}\n   ours:      {x}\n   reference: {y}"));
                }
            }
        }
    }
    assert!(failed.is_empty(), "{} of {} cases differ from the reference:\n{}", failed.len(), cases.len(), failed.join("\n"));
}

#[test]
fn a_cell_is_read_as_an_interval() {
    let cells: &[(&str, f64, f64, &str)] = &[
        ("97.4", 97.4, 97.4, ""),
        ("-1.5", -1.5, -1.5, ""),
        ("\u{2212}1.5", -1.5, -1.5, ""),
        ("1,250", 1250.0, 1250.0, ""),
        ("12,345,678.5", 12345678.5, 12345678.5, ""),
        ("2.5e3", 2500.0, 2500.0, ""),
        (".5", 0.5, 0.5, ""),
        ("5.0 %", 5.0, 5.0, "%"),
        ("5.0%", 5.0, 5.0, "%"),
        ("44.4°", 44.4, 44.4, "°"),
        ("10 V", 10.0, 10.0, "V"),
        ("4 mM", 4.0, 4.0, "mM"),
        ("97.4 ± 1.9", 95.5, 99.30000000000001, ""),
        ("31 +/- 2", 29.0, 33.0, ""),
        ("> 99", 99.0, INF, ""),
        ("≥99 %", 99.0, INF, "%"),
        ("<0.1", -INF, 0.1, ""),
        ("~5", 5.0, 5.0, ""),
        ("45–50", 45.0, 50.0, ""),
        ("12-15", 12.0, 15.0, ""),
        ("12 to 15 s", 12.0, 15.0, "s"),
        ("3/31", 3.0 / 31.0, 3.0 / 31.0, ""),
    ];
    for &(cell, lo, hi, unit) in cells {
        let q = parse(cell).unwrap_or_else(|| panic!("{cell:?} was not read as a number"));
        assert_eq!((q.lo, q.hi, q.unit.as_str()), (lo, hi, unit), "{cell:?}");
    }
}

#[test]
fn what_is_not_a_number_is_not_read_as_one() {
    for cell in ["", "3FCR-4M", "10V", "1,25", "2026-12-30", "15-12", "5 ± -1", "1/0", "3.5/2", "20 % (v/v)", "one", "5 apples a day"] {
        assert_eq!(parse(cell), None, "{cell:?}");
    }
}

#[test]
fn two_quantities_are_ordered_only_when_their_intervals_part() {
    let read = |cell: &str| parse(cell).unwrap();
    let (a, b, c, d) = (read("97.4 ± 1.9"), read("5.0 ± 0.7"), read("96"), read("96"));
    assert_eq!(compare(&a, &b), '>');
    assert_eq!(compare(&b, &a), '<');
    assert_eq!(compare(&a, &c), '?'); // 96 lies inside 95.5 to 99.3
    assert_eq!(compare(&c, &d), '=');
}

#[test]
fn sentences_are_cut_at_their_ends_and_not_at_an_abbreviation() {
    let cut: Vec<String> = sentences("See Fig. 2 for it. Then e.g. this holds. Done").into_iter().map(|(_, s)| s).collect();
    assert_eq!(cut, ["See Fig. 2 for it.", "Then e.g. this holds.", "Done"]);
}

#[test]
fn markup_is_taken_off_a_cell() {
    assert_eq!(clean_md("**A** and `b` and [c](http://x) <br> 1\\|2"), "A and b and c 1|2");
    let known = HashMap::from([("Known".to_string(), "7".to_string())]);
    let written = r#"\textbf{2p} (\textit{para}) $q_{\mathrm{B}}$ 5\,\% \Known{} H\"uckel"#;
    assert_eq!(clean_tex(written, &known), "2p (para) q_B 5 % 7 Huckel");
    assert_eq!(clean_tex(r"\Unknown", &HashMap::new()), r"\Unknown");
}

#[test]
fn a_sentence_about_a_table_is_tested_against_its_rows() {
    let found = said("weigmann-table-1.md", "");
    let claims = found["tables"][0]["claims"].as_array().unwrap();
    assert!(claims.iter().any(|claim| claim["verdict"] == "flipped"));
    let flipped = claims.iter().filter(|claim| claim["verdict"] == "flipped").count();
    assert_eq!(found["flipped"], flipped);
}

#[test]
fn a_table_with_no_rows_or_one_says_nothing_and_does_not_fail() {
    for text in ["| a | b |\n|---|---|\n", "| a | b |\n|---|---|\n| 1 | 2 |\n"] {
        let req = Request { text: Some(text.to_string()), name: Some("t.md".into()), ..Request::default() };
        let found = answer(&req).unwrap();
        assert_eq!(found["file"], "t.md");
        assert_eq!(found["tables"][0]["statements"], Value::Array(vec![]));
        let raws = read_text(text, "md", "t.md", None).unwrap();
        assert!(build(&raws[0]).n() <= 1);
    }
}

#[test]
fn an_answer_is_written_as_lines_for_a_person() {
    let lines = render(&said("weigmann-table-1.md", ""));
    assert!(lines.contains("flipped:"), "{lines}");
    assert!(lines.contains("  says: "), "{lines}");
    let req = Request { path: Some(here().join("rows.json")), format: Some("md".into()), all: true, ..Request::default() };
    assert!(render(&answer(&req).unwrap()).contains("rows.json: no table was found"));
    let missing = Request { path: Some(here().join("nothing.md")), ..Request::default() };
    assert!(answer(&missing).is_err());
}

#[test]
fn a_number_of_a_data_file_is_written_as_the_reference_writes_it() {
    // what Python's json.loads and repr give: the nearest number, in the fewest digits, halfway to the even digit
    let cells: &[(&str, &str)] = &[
        ("3", "3"),
        ("4.0", "4"),
        ("-0.0", "0"),
        ("1.5", "1.5"),
        ("2.5e20", "2.5e+20"),
        ("1e-7", "1e-07"),
        ("0.0001", "0.0001"),
        ("1e15", "1000000000000000.0"),
        ("1e16", "1e+16"),
        ("4154897739.3902955", "4154897739.3902955"),
        ("712164235298897.25", "712164235298897.2"),
        ("18446744073709551615", "18446744073709551615"),
        ("true", "true"),
        ("null", ""),
        ("[1]", ""),
        ("\" a  b \"", "a b"),
    ];
    for (written, cell) in cells {
        let raws = read_text(&format!("[{{\"v\": {written}}}]"), "json", "rows.json", None).unwrap();
        assert_eq!(raws[0].rows[0][0], *cell, "{written}");
    }
}
