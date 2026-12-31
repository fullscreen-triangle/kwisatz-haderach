//! Sentences about a table, tested against its rows.
//!
//! The `numbers` module reads the tables of the text as it was given, and reads the sentences that
//! are about a table (its caption, and the sentences that refer to it) as claims where they have one
//! of four plain shapes. A claim that a row of the table goes against is a problem here. It is the
//! author's: the sentence or the table is wrong, and nothing in the text says which.

use serde_json::Value;

use super::{Ctx, Out, Problem};
use crate::codes;
use crate::doc::{self, Format};
use crate::numbers::{self, Request};

const CODE: &str = "table_claim_flipped";

/// The file and the line of a place such as `sections/results.tex:12`.
fn place(at: &str) -> (&str, u32) {
    match at.rsplit_once(':') {
        Some((file, line)) => (file, line.parse().unwrap_or(0)),
        None => (at, 0),
    }
}

pub fn numbers(ctx: &Ctx, out: &mut Out) {
    let name = ctx.doc.names.first().cloned().unwrap_or_default();
    let req = Request {
        text: Some(ctx.text.to_string()),
        name: Some(name.clone()),
        base: Some(ctx.doc_dir.to_path_buf()),
        format: Some(if ctx.doc.format == Format::Latex { "tex" } else { "md" }.to_string()),
        ..Request::default()
    };
    let answer = match numbers::answer(&req) {
        Ok(a) => a,
        Err(why) => return out.skipped("numbers", format!("the tables could not be read: {why}")),
    };
    out.ran("numbers");
    let info = codes::info(CODE);
    let text = |v: &Value, k: &str| v[k].as_str().unwrap_or("").to_string();
    for table in answer["tables"].as_array().into_iter().flatten() {
        for claim in table["claims"].as_array().into_iter().flatten().filter(|c| c["verdict"] == "flipped") {
            let (at, sentence) = (text(claim, "at"), text(claim, "sentence"));
            let (file, line) = place(&at);
            // A file the text brings in is named as the rest of the report names it.
            let file = if file == name { name.clone() } else { crate::display_path(&ctx.doc_dir.join(file)) };
            out.problems.push(Problem {
                at: format!("{file}:{line}:1"),
                file,
                line,
                col: 1,
                end_line: line,
                end_col: 1,
                code: CODE,
                status: info.status,
                by: info.by,
                message: format!(
                    "the table at {} goes against this sentence, read as \"{}\": {}",
                    text(table, "at"),
                    text(claim, "reads_as"),
                    text(claim, "why")
                ),
                excerpt: doc::truncate(&sentence, 160),
                weight: 1,
                new: None,
                key: sentence,
                section: 0,
                order: (0, line, 1),
            });
        }
    }
}

#[cfg(test)]
mod tests {
    use super::place;

    #[test]
    fn a_place_is_a_file_and_a_line() {
        assert_eq!(place("sections/results.tex:12"), ("sections/results.tex", 12));
        assert_eq!(place("C:/a/b.md:3"), ("C:/a/b.md", 3));
        assert_eq!(place("nowhere"), ("nowhere", 0));
    }
}
