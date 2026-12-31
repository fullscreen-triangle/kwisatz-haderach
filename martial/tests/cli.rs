//! The binary's contract: exit codes, JSON output, stdin, and the MCP server.

use std::io::Write;
use std::process::{Command, Stdio};

fn martial() -> Command {
    let mut c = Command::new(env!("CARGO_BIN_EXE_martial"));
    c.current_dir(env!("CARGO_MANIFEST_DIR"));
    c
}

fn code(args: &[&str]) -> i32 {
    martial().args(args).output().unwrap().status.code().unwrap()
}

#[test]
fn exit_codes() {
    assert_eq!(code(&["check", "examples/clean/note.md", "--profile", "general"]), 0);
    assert_eq!(code(&["check", "examples/manuscript/paper.tex"]), 1);
    assert_eq!(code(&["check", "examples/manuscript/paper.tex", "--no-sidecar", "--profile", "manuscript"]), 1);
    assert_eq!(code(&["check", "no/such/file.md"]), 2);
    assert_eq!(code(&["check", "examples/clean/note.md", "--profile", "nope"]), 2);
    assert_eq!(code(&["frobnicate"]), 2);
    assert_eq!(code(&["describe"]), 0);
}

#[test]
fn incomplete_is_exit_3() {
    // Clean prose, but a manuscript with a cited claim and no sources cannot be verified.
    let dir = std::env::temp_dir().join(format!("martial-cli-{}", std::process::id()));
    std::fs::create_dir_all(&dir).unwrap();
    std::fs::write(dir.join("refs.bib"), "@article{k1, title={T}}\n").unwrap();
    std::fs::write(dir.join("p.tex"), "Prior work showed the effect~\\cite{k1}.\n\\bibliography{refs}\n").unwrap();
    let out = martial().args(["check", dir.join("p.tex").to_str().unwrap(), "--json"]).output().unwrap();
    assert_eq!(out.status.code(), Some(3));
    let v: serde_json::Value = serde_json::from_slice(&out.stdout).unwrap();
    assert_eq!(v["verdict"], "incomplete");
    assert_eq!(v["not_checked"][0]["check"], "evidence.quotes");
    std::fs::remove_dir_all(&dir).ok();
}

#[test]
fn json_and_stdin() {
    let mut child = martial()
        .args(["check", "-", "--format", "md", "--profile", "general", "--json"])
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .spawn()
        .unwrap();
    child.stdin.take().unwrap().write_all(b"This is obviously true.\n").unwrap();
    let out = child.wait_with_output().unwrap();
    assert_eq!(out.status.code(), Some(1));
    let v: serde_json::Value = serde_json::from_slice(&out.stdout).unwrap();
    assert_eq!(v["file"], "<stdin>");
    assert_eq!(v["problems"][0]["at"], "<stdin>:1:1");
    assert_eq!(v["stage"].as_str().unwrap().len(), 64);
}

#[test]
fn github_annotations() {
    let out = martial().args(["check", "examples/manuscript/paper.tex", "--annotate", "github"]).output().unwrap();
    assert_eq!(out.status.code(), Some(1), "annotations keep the verdict's exit code");
    let text = String::from_utf8(out.stdout).unwrap();
    let lines: Vec<&str> = text.lines().collect();
    assert_eq!(lines.iter().filter(|l| l.starts_with("::error ")).count(), 9);
    assert_eq!(lines.iter().filter(|l| l.starts_with("::warning ")).count(), 5);
    assert!(lines.contains(
        &"::error file=examples/manuscript/sections/results.tex,line=10,col=13,endLine=10,title=martial unknown_citation [agent]::\"smith2021\" is not a key in the bibliography; did you mean \"smith2020\"?"
    ));
    // A sidecar problem has no line; its pointer goes into the message.
    assert!(lines.iter().any(|l| l.starts_with("::error file=examples/manuscript/paper.martial.json,title=martial quote_not_found [agent]::examples/manuscript/paper.martial.json#/evidence/1/quote: ")));
    assert!(lines.last().unwrap().starts_with("martial ") && lines.last().unwrap().contains(" violated (9 violated, 5 undecided"));
    assert_eq!(code(&["check", "examples/clean/note.md", "--json", "--annotate", "github"]), 2);
    assert_eq!(code(&["check", "examples/clean/note.md", "--annotate", "sarif"]), 2);
}

#[test]
fn describe_json_lists_every_code() {
    let out = martial().args(["describe", "--json"]).output().unwrap();
    let v: serde_json::Value = serde_json::from_slice(&out.stdout).unwrap();
    assert_eq!(v["codes"].as_array().unwrap().len(), martial::codes::CODES.len());
    assert_eq!(v["profiles"].as_array().unwrap().len(), 3);
}

#[test]
fn mcp_server_over_stdio() {
    let mut child = martial().arg("mcp").stdin(Stdio::piped()).stdout(Stdio::piped()).spawn().unwrap();
    let mut stdin = child.stdin.take().unwrap();
    writeln!(stdin, r#"{{"jsonrpc":"2.0","id":1,"method":"initialize","params":{{"protocolVersion":"2025-06-18"}}}}"#).unwrap();
    writeln!(stdin, r#"{{"jsonrpc":"2.0","method":"notifications/initialized"}}"#).unwrap();
    writeln!(stdin, r#"{{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{{"name":"martial_check","arguments":{{"path":"examples/clean/note.md","profile":"general"}}}}}}"#).unwrap();
    drop(stdin);
    let out = child.wait_with_output().unwrap();
    let lines: Vec<serde_json::Value> = String::from_utf8(out.stdout).unwrap().lines().map(|l| serde_json::from_str(l).unwrap()).collect();
    assert_eq!(lines.len(), 2, "a notification gets no reply");
    assert_eq!(lines[0]["id"], 1);
    assert_eq!(lines[1]["result"]["structuredContent"]["verdict"], "clean");
}

#[test]
fn terms_prints_a_graph_that_check_reads() {
    let out = martial().args(["terms", "examples/terminology/glossary.md", "--scope", "own", "--name", "queue"]).output().unwrap();
    assert_eq!(out.status.code(), Some(0));
    let v: serde_json::Value = serde_json::from_slice(&out.stdout).unwrap();
    assert_eq!(v["version"], "martial-terms/v0");
    assert_eq!(v["name"], "queue");
    let terms: Vec<&str> = v["terms"].as_array().unwrap().iter().map(|t| t["term"].as_str().unwrap()).collect();
    assert_eq!(terms, ["slot", "holder", "release", "window", "profile"]);
    assert_eq!(v["terms"][1]["scope"], "own");
    assert_eq!(v["terms"][1]["definition"], "The run that owns a slot.");
    assert_eq!(v["terms"][1]["source"], "examples/terminology/glossary.md:8");
    assert!(String::from_utf8(out.stderr).unwrap().contains("5 term(s): 0 accepted, 5 own"));

    // The printed graph gives the same report as the glossary it was built from.
    let dir = std::env::temp_dir().join(format!("martial-graph-{}", std::process::id()));
    std::fs::create_dir_all(&dir).unwrap();
    let graph = dir.join("queue.terms.json");
    std::fs::write(&graph, &out.stdout).unwrap();
    let report = |own: &str| -> serde_json::Value {
        let args = ["check", "examples/terminology/note.md", "--no-sidecar", "--profile", "general", "--own-terms", own, "--json"];
        serde_json::from_slice(&martial().args(args).output().unwrap().stdout).unwrap()
    };
    let (a, b) = (report(graph.to_str().unwrap()), report("examples/terminology/glossary.md"));
    assert_eq!(a["problems"], b["problems"]);
    assert_eq!(a["problems"].as_array().unwrap().len(), 4);
    std::fs::remove_dir_all(&dir).ok();

    assert_eq!(code(&["terms"]), 2);
    assert_eq!(code(&["terms", "no/such/glossary.md"]), 2);
    assert_eq!(code(&["terms", "examples/terminology/glossary.md", "--scope", "theirs"]), 2);
    assert_eq!(code(&["check", "examples/clean/note.md", "--terms", "no/such/terms.txt"]), 2);
}

#[test]
fn numbers_says_what_a_table_shows() {
    let out =
        martial().args(["numbers", "examples/numbers/isomers.csv", "--question", "what separates the isomers", "--json"]).output().unwrap();
    assert_eq!(out.status.code(), Some(0));
    let v: serde_json::Value = serde_json::from_slice(&out.stdout).unwrap();
    assert_eq!(v["format"], "numbers/0");
    assert_eq!(v["tables"][0]["selection"], "question");
    assert_eq!(
        v["tables"][0]["says"][0],
        "5a, 6a and 7a agree in 3 columns (molar mass, g/mol, heavy atoms and rings) and differ in conversion (5.0, 97.4, 0.6) and isomer."
    );
    // As lines for a person, and a glossary read as terms.
    let out = martial().args(["numbers", "examples/numbers/results.md", "--terms", "examples/terminology/glossary.md"]).output().unwrap();
    assert_eq!(out.status.code(), Some(0));
    let text = String::from_utf8(out.stdout).unwrap();
    assert!(text.contains("says: purity falls as temperature rises across the 4 rows that have both."), "{text}");
    assert!(text.contains("open: “As Table 1 shows, yield is highest for d.”"), "{text}");
    assert!(text.contains("carried: “In Table 1, purity falls as temperature rises.”"), "{text}");
    assert_eq!(code(&["numbers", "no/such/file.md"]), 2);
    assert_eq!(code(&["numbers", "examples/numbers/results.md", "--format", "nope"]), 2);
    assert_eq!(code(&["numbers"]), 2);
}

#[test]
fn a_sentence_a_table_contradicts_is_a_problem_for_the_author() {
    let text = "| run | yield |\n|---|---|\n| a | 12 |\n| b | 71 |\n| c | 40 |\n\nTable 1. Yield of each run.\n\nAs Table 1 shows, yield is highest for a.\n";
    let mut child =
        martial().args(["numbers", "-", "--format", "md", "--json"]).stdin(Stdio::piped()).stdout(Stdio::piped()).spawn().unwrap();
    child.stdin.take().unwrap().write_all(text.as_bytes()).unwrap();
    let out = child.wait_with_output().unwrap();
    assert_eq!(out.status.code(), Some(1));
    let v: serde_json::Value = serde_json::from_slice(&out.stdout).unwrap();
    assert_eq!(v["flipped"], 1);
    assert_eq!(v["tables"][0]["claims"][0]["why"], "b has 71 against 12.");

    let mut child = martial()
        .args(["check", "-", "--format", "md", "--profile", "general", "--json"])
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .spawn()
        .unwrap();
    child.stdin.take().unwrap().write_all(text.as_bytes()).unwrap();
    let out = child.wait_with_output().unwrap();
    assert_eq!(out.status.code(), Some(1));
    let v: serde_json::Value = serde_json::from_slice(&out.stdout).unwrap();
    let p = v["problems"].as_array().unwrap().iter().find(|p| p["code"] == "table_claim_flipped").expect("the flipped claim is reported");
    assert_eq!((p["by"].as_str(), p["line"].as_u64()), (Some("author"), Some(9)));
    assert!(p["message"].as_str().unwrap().contains("read as \"yield is highest for a\": b has 71 against 12."), "{}", p["message"]);
    assert!(v["checked"].as_array().unwrap().iter().any(|c| c == "numbers"));
}
