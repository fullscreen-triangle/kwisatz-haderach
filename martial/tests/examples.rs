//! The shipped examples are part of the contract: each must produce exactly these
//! problems, in this order. Agents copy the examples; a change here is a change agents see.

use std::path::PathBuf;

use martial::profile::Profile;
use martial::report::Verdict;
use martial::{check, claims, Request};

fn ex(p: &str) -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("examples").join(p)
}

fn listed(r: &martial::report::Report) -> Vec<String> {
    r.problems
        .iter()
        .map(|p| {
            let file = p.file.rsplit('/').next().unwrap_or(&p.file);
            if p.line == 0 {
                let (f, pointer) = p.at.split_once('#').unwrap();
                format!("{} {}#{pointer}", p.code, f.rsplit('/').next().unwrap())
            } else {
                format!("{} {file}:{}", p.code, p.line)
            }
        })
        .collect()
}

#[test]
fn software_doc_example() {
    let r = check(&Request { path: Some(ex("software-doc/repo/README.md")), repo: Some(ex("software-doc/repo")), ..Default::default() })
        .unwrap();
    assert_eq!(r.profile, Profile::SoftwareDoc);
    assert_eq!(r.profile_from, "sidecar");
    assert_eq!(
        listed(&r),
        [
            "command_target_missing README.md:7",
            "identifier_not_in_code README.md:8",
            "command_target_missing README.md:12",
            "command_target_missing README.md:14",
            "command_target_missing README.md:17",
            "reference_ambiguous README.md:24",
            "hedge_stack README.md:28",
            "undefined_acronym README.md:29",
            "dangling_link README.md:30",
            "dangling_link README.md:30",
            "claim_unsupported README.md:22",
        ]
    );
    // The Usage section is linked to, so its problems weigh more and rank first.
    assert_eq!(r.problems[0].weight, 2);
    assert_eq!(r.waived.len(), 1);
    assert_eq!(r.waived[0].code, "path_missing");
    assert_eq!(r.verdict, Verdict::Violated);
    assert_eq!(
        r.checked,
        ["sidecar", "structure", "citations", "clarity", "evidence.support", "numbers", "code.identifiers", "code.commands"]
    );
    assert!(r.not_checked.is_empty());
}

#[test]
fn manuscript_example() {
    let r = check(&Request { path: Some(ex("manuscript/paper.tex")), ..Default::default() }).unwrap();
    assert_eq!(
        listed(&r),
        [
            "dangling_ref results.tex:4",
            "dangling_ref results.tex:7",
            "reference_ambiguous results.tex:9",
            "hedge_stack results.tex:10",
            "unknown_citation results.tex:10",
            "evidence_key_not_cited paper.tex:11",
            "undefined_acronym paper.tex:11",
            "obviousness_claim paper.tex:12",
            "quote_not_found paper.martial.json#/evidence/1/quote",
            "significance_without_test results.tex:8",
            "source_missing results.tex:10",
            "abstract_claim_not_in_body paper.tex:6",
            "source_missing paper.tex:11",
            "claim_unsupported paper.tex:14",
        ]
    );
    // The suggestion makes an unknown key the agent's to fix.
    let unknown = r.problems.iter().find(|p| p.code == "unknown_citation").unwrap();
    assert!(unknown.message.contains("did you mean \"smith2020\""));
    assert_eq!(unknown.by, martial::codes::By::Agent);
    assert_eq!(r.summary.for_author, 3);
    assert!(r.checked.contains(&"evidence.quotes"));
}

#[test]
fn manuscript_without_sources_is_incomplete_not_clean() {
    let r = check(&Request { path: Some(ex("manuscript/paper.tex")), no_sidecar: true, ..Default::default() }).unwrap();
    assert_eq!(r.not_checked.len(), 1);
    assert_eq!(r.not_checked[0].check, "evidence.quotes");
}

#[test]
fn drift_example() {
    let r = check(&Request {
        path: Some(ex("drift/after.md")),
        profile: Some(Profile::General),
        against: Some(ex("drift/before.md")),
        ..Default::default()
    })
    .unwrap();
    assert_eq!(
        listed(&r),
        [
            "claim_strengthened after.md:3",
            "number_introduced after.md:3",
            "citation_introduced after.md:4",
            "claim_strengthened after.md:5",
            "number_removed before.md:3",
            "number_removed before.md:4",
        ]
    );
    let d = r.drift.as_ref().unwrap();
    assert_eq!((d.new, d.fixed), (6, 0));
    assert!(r.problems[0].message.contains("removed may"));
}

#[test]
fn an_unchanged_document_has_no_drift() {
    let r = check(&Request {
        path: Some(ex("drift/before.md")),
        profile: Some(Profile::General),
        against: Some(ex("drift/before.md")),
        ..Default::default()
    })
    .unwrap();
    assert!(r.problems.is_empty(), "{:?}", listed(&r));
    assert_eq!(r.verdict, Verdict::Clean);
}

#[test]
fn clean_example() {
    let r = check(&Request { path: Some(ex("clean/note.md")), profile: Some(Profile::General), ..Default::default() }).unwrap();
    assert_eq!(r.verdict, Verdict::Clean);
    assert_eq!(r.verdict.exit_code(), 0);
}

#[test]
fn reports_are_deterministic() {
    let req = Request { path: Some(ex("manuscript/paper.tex")), ..Default::default() };
    let a = serde_json::to_string(&check(&req).unwrap()).unwrap();
    let b = serde_json::to_string(&check(&req).unwrap()).unwrap();
    assert_eq!(a, b);
}

#[test]
fn claims_lists_support_and_builds_a_skeleton() {
    let c = claims(&Request { path: Some(ex("manuscript/paper.tex")), ..Default::default() }, true).unwrap();
    let support: Vec<&str> = c.claims.iter().map(|r| r.support).collect();
    assert_eq!(support, ["abstract", "abstract", "cited", "cited", "internal", "none", "cited"]);
    let sk = c.skeleton.unwrap();
    assert_eq!(sk["evidence"].as_array().unwrap().len(), 3);
    assert_eq!(sk["evidence"][0]["source"], "smith2020");
}

#[test]
fn text_input_needs_no_file() {
    let r = check(&Request {
        text: Some("This is clearly the case. It may possibly hold.".into()),
        format: Some(martial::doc::Format::Markdown),
        profile: Some(Profile::General),
        ..Default::default()
    })
    .unwrap();
    let codes: Vec<&str> = r.problems.iter().map(|p| p.code).collect();
    assert_eq!(codes, ["obviousness_claim", "reference_ambiguous", "hedge_stack"]);
    assert_eq!(r.file, "<text>");
}

#[test]
fn terminology_example() {
    // The sidecar names the graphs: the readers' terms and the project's glossary.
    let r = check(&Request { path: Some(ex("terminology/note.md")), ..Default::default() }).unwrap();
    assert_eq!(r.profile, Profile::General);
    assert_eq!(
        listed(&r),
        [
            "term_not_introduced note.md:3",
            "term_not_introduced note.md:5",
            "term_not_introduced note.md:5",
            "accepted_term_explained note.md:7",
            "accepted_term_explained note.md:9",
            "accepted_term_redefined note.md:11",
        ]
    );
    assert!(r.problems[0].message.contains("introduces it only at"), "used before its introduction");
    assert!(r.problems[1].message.contains("The run that owns a slot."), "the meaning comes from the glossary");
    assert_eq!(r.problems[5].by, martial::codes::By::Author);
    assert!(r.checked.contains(&"terminology"));
    // The readers hold RDF, so its missing expansion is no problem; `release` is used as an everyday word.
    assert!(r.problems.iter().all(|p| p.code != "undefined_acronym"));
    let t = r.terminology.as_ref().unwrap();
    let own = martial::terms::Scope::Own;
    let state = |term: &str| t.used.iter().find(|u| u.term == term && (u.scope == own || term == "scheduler")).map(|u| u.state);
    assert_eq!(state("release"), Some("not judged"));
    assert_eq!(state("slot"), Some("introduced later"));
    assert_eq!(state("profile"), Some("introduced"));
    assert_eq!(state("scheduler"), Some("accepted"));
    // A host that counts uses over many texts is given the place of the term and its sentence.
    let holder = t.used.iter().find(|u| u.term == "holder").unwrap();
    assert!(holder.at.ends_with("note.md:5:28"), "{}", holder.at);
    assert!(holder.sentence.starts_with("When a run ends early, its holder gives the slot back"));
    let slot = t.used.iter().find(|u| u.term == "slot" && u.scope == own).unwrap();
    assert!(slot.first.ends_with("note.md:3:1") && slot.at.ends_with("note.md:3:28"), "{} {}", slot.first, slot.at);
    assert_eq!(r.verdict, Verdict::Violated);
}

#[test]
fn without_a_graph_terminology_does_not_run() {
    let r =
        check(&Request { path: Some(ex("terminology/note.md")), no_sidecar: true, profile: Some(Profile::General), ..Default::default() })
            .unwrap();
    assert!(!r.checked.contains(&"terminology"));
    assert!(r.terminology.is_none());
    assert_eq!(listed(&r), ["undefined_acronym note.md:9"]);
}

#[test]
fn a_link_to_the_glossary_introduces_its_terms_and_a_waiver_names_one_term() {
    let dir = std::env::temp_dir().join(format!("martial-terms-{}", std::process::id()));
    std::fs::create_dir_all(&dir).unwrap();
    std::fs::copy(ex("terminology/glossary.md"), dir.join("glossary.md")).unwrap();
    let run = |text: &str, sidecar: Option<&str>| {
        std::fs::write(dir.join("t.md"), text).unwrap();
        match sidecar {
            Some(s) => std::fs::write(dir.join("t.martial.json"), s).unwrap(),
            None => drop(std::fs::remove_file(dir.join("t.martial.json"))),
        }
        let req = Request {
            path: Some(dir.join("t.md")),
            profile: Some(Profile::General),
            own_terms: vec![dir.join("glossary.md")],
            ..Default::default()
        };
        check(&req).unwrap()
    };
    let text = "Its holder gives the slot back, and the next run may start inside the same window.\n";
    // `slot` shares no word with its meaning here, so its use is listed and not judged.
    let r = run(text, None);
    assert_eq!(listed(&r), ["term_not_introduced t.md:1", "term_not_introduced t.md:1"]);
    assert_eq!(
        r.terminology.unwrap().used.iter().filter(|u| u.state == "not judged").map(|u| u.term.as_str()).collect::<Vec<_>>(),
        ["slot"]
    );
    // By reference: every term of the linked file is introduced from the link on.
    let linked = format!("The terms are those of the [glossary](glossary.md).\n\n{text}");
    let r = run(&linked, None);
    assert!(r.problems.is_empty(), "{:?}", listed(&r));
    assert!(r.terminology.unwrap().used.iter().all(|u| u.state == "by reference"));
    // A waiver sets aside the term it names and no other term of the same sentence.
    let r = run(
        text,
        Some(r#"{"version":"martial/v0","waivers":[{"code":"term_not_introduced","text":"window","reason":"the everyday word"}]}"#),
    );
    assert_eq!(listed(&r), ["term_not_introduced t.md:1"]);
    assert!(r.problems[0].message.starts_with("\"holder\""));
    assert_eq!(r.waived.len(), 1);
    std::fs::remove_dir_all(&dir).ok();
}

#[test]
fn a_term_the_readers_hold_with_the_same_meaning_needs_no_introduction() {
    let dir = std::env::temp_dir().join(format!("martial-held-{}", std::process::id()));
    std::fs::create_dir_all(&dir).unwrap();
    std::fs::write(
        dir.join("glossary.md"),
        "| Term | Meaning |\n|---|---|\n| **yield** | The amount of product a run gives, as a share of the amount the substrate allows. |\n| **holder** | The run that owns a slot. |\n",
    )
    .unwrap();
    let run = |text: &str, held: &str| {
        std::fs::write(dir.join("t.md"), text).unwrap();
        std::fs::write(dir.join("held.txt"), held).unwrap();
        let req = Request {
            path: Some(dir.join("t.md")),
            profile: Some(Profile::General),
            terms: vec![dir.join("held.txt")],
            own_terms: vec![dir.join("glossary.md")],
            ..Default::default()
        };
        check(&req).unwrap()
    };
    let own = martial::terms::Scope::Own;
    let same = "yield: the amount of product a run gives, as a share of the amount the substrate allows\n";
    let text = "The yield of product in the second run was low.\n";
    // The project's glossary and the readers' graph give the word one meaning: the readers hold it.
    let r = run(text, same);
    assert!(r.problems.is_empty(), "{:?}", listed(&r));
    assert_eq!(r.terminology.unwrap().used.iter().find(|u| u.scope == own).map(|u| u.state), Some("accepted"));
    // With another meaning on the readers' side the project's term is still to be introduced.
    let r = run(text, "yield: the stress at which a product starts to deform\n");
    assert_eq!(listed(&r), ["term_not_introduced t.md:1"]);
    // A text that says what such a term means explains what the readers hold; it redefines nothing.
    let r = run("A *yield* is the amount of product a run gives, as a share of what the substrate allows.\n", same);
    assert_eq!(listed(&r), ["accepted_term_explained t.md:1"]);
    std::fs::remove_dir_all(&dir).ok();
}
