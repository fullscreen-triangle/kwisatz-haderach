+++
title = "Intertropical Convergence"
tagline = "A laboratory over a shared record."
division = "research"
label = "A laboratory over a shared record"
field = "Laboratory record"
family = "knowledge"
card = "A web application that keeps scientific work as a record of statements, each naming who asserted it. Its engine evaluates the record: whether a subject satisfies a profile, and whether a contract between two parties is met. It is in development and opens with a Buhera OS account."
dek = "Intertropical Convergence is a laboratory system in development. Its engine, convergence, reads a record of asserted statements and answers with what holds, what is excluded and what is still open. This page says what exists today, how to get in, and what a person finds after signing in."
site = "https://intertropical.groupbench.com"
+++

Intertropical Convergence is a web application that keeps a record of scientific work and evaluates that record. Nothing has been released. The application runs at [intertropical.groupbench.com](https://intertropical.groupbench.com), and its first page, which needs no account, describes the same state as this page.[^summary]

The plan behind it is a laboratory in which a task is written as contracts, and people and instruments take the parts of a task that they can do. Most of that plan is not built. This page keeps to what is.

## What exists

The record is a graph of statements. Each statement is a triple of a subject, a relation and an object, and it names the party that asserted it. Each entry is identified by the SHA-256 digest of its canonical form.

A *profile* is a named set of relations that a subject is required to have. The engine, called convergence, evaluates a subject against a profile and gives one of three answers: the profile holds, it is excluded, or the answer is open. A missing statement leaves the answer open and is not read as a negation. A *contract* states what two parties expect of each other in the terms of their profiles, and the engine checks each contract against the positions the parties have stated.[^readme]

The core of the engine is a Rust library. Each part of it also exists as a Python prototype, and both are tested against the same fixture files. For the browser the core is compiled to WebAssembly, so the checks of contracts and profiles run in the reader's own tab.

Five analysis programs by the same author are connected to the record through adapters. One of them is [hinde](08-hinde.html). An adapter translates the record at one stage into a program's input format, runs the program as a separate process, and restates the answer in the identifiers of the record. The adapters exist in Python only. The server that carries the pages has none of the five programs installed. It returns answers that were computed on the developer's machine and stored, and it cannot compute a new one.[^derivation]

```chart
{"caption": "The 29 pages the application declares, from the book's `15-intertropical.py`, which reads the application's own list of pages. A page is partly built when it answers from what the engine has today and a module it names is still planned. Click **planned** in the state bars: the pages left are those for instruments, samples, runs, funding, reports and account settings. Click **networks** in the area bars to see how little of that area is built.",
 "spec": {"version": "spectacular/v0", "data": {"url": "15-pages.csv"},
  "fields": {"page": {"type": "nominal"},
             "area": {"type": "nominal", "domain": ["start", "laboratory", "networks"]},
             "space": {"type": "nominal"},
             "state": {"type": "nominal", "domain": ["built", "partly built", "planned"]}},
  "layout": {"columns": 2},
  "views": [
   {"id": "m", "type": "matrix", "title": "Pages by space and state", "x": "state", "y": "space", "height": 320, "span": 2},
   {"id": "s", "type": "bars", "title": "State", "field": "state"},
   {"id": "a", "type": "bars", "title": "Area", "field": "area"}]}}
```

## Getting in

Access needs a Buhera OS account. [Buhera OS](01-buhera.html) is the account system of the author's tools, and Intertropical Convergence creates no account of its own.

1. **An invitation.** A Buhera OS account is made from an invitation. There is no public sign-up form. The author can be contacted through the portfolio to ask for one.
2. **The account.** The invited person chooses a password on Buhera's page and may add a passkey.
3. **Sign-in.** The first page of [intertropical.groupbench.com](https://intertropical.groupbench.com) has the link "Sign in with Buhera OS". It leads to Buhera's sign-in page, and Buhera sends the browser back when the sign-in succeeds.
4. **The first page after sign-in.** It shows four panels: the laboratory, Buhera OS, Networks and Enthalpy.

Nothing is installed. The application needs a current browser with WebAssembly. The picture on the first page also uses WebGL, and the page is complete without it.

The application stores no password. Its server exchanges a code from Buhera for a token and asks Buhera again every five minutes whether the session still stands. "Sign out", in the bar at the top of every page, ends the session.[^server]

[Enthalpy](02-enthalpy.html) runs on its own server and has its own accounts. The fourth panel links to it, and a Buhera OS account does not open it yet.

## What a signed-in person finds

The laboratory opens on its tasks. At present a task is represented by a Git repository. Beside the tasks are the profiles, the record, the evaluation of one subject against one profile, and the search for the subjects that satisfy a profile. A further group of pages shows each of the five programs as one perspective on the record: what was asked of the program, the input written for it, and what it answered. Networks holds lineages, a timeline of commits by week, and a list of people.[^pages]

The pages hold no demonstration data. They show one operating record, assembled from one researcher's public bibliographic record and from the commit histories of Git repositories. Every account sees that same record. It is a snapshot, and nothing refreshes it.

A person can add a statement or a note from a page. An added statement is held in that browser as a proposal, and the engine evaluates the record again with it. It does not change the record that other people see.

## What to read first

Two sets of documents are open without an account, from the bar at the top of the application's first page.

- [Derivations](https://intertropical.groupbench.com/#/derivations) sets out what each adapter guarantees, one numbered statement at a time. Every statement is tagged as a definition, a convention, proved, tested, taken from a source, or open.
- [Architecture](https://intertropical.groupbench.com/#/architecture) describes the parts, the formats that cross each boundary, and the order of work.

## What it does not do

The tracking of samples, instruments and their schedules, runs, funding, reports and account settings are not built. Their pages are placeholders that name the modules they wait for. The record is not keyed to the account that is signed in, and no group or role limits what an account sees. No request is sent to a person or to an instrument. The repository is private, so the code cannot be read from outside.[^gaps]

[^summary]: The text of the application's first page is `web/src/site/summary.md` in the intertropical repository, which is private. Paths in these notes are relative to that repository.
[^readme]: `README.md`, section "State", and the blueprint's pages on profiles, acts and contracts in `docs/blueprint/`.
[^derivation]: `docs/derivation/README.md`, which lists the five programs and what an adapter does. The documents call an adapter a bridge. Chapter 15 states that a page is answered from what was stored.
[^server]: The sign-in is implemented in `src/intertropical/lab/server.py`, whose opening comment gives the steps. The interval between checks is its constant `CHECK_SECONDS`.
[^pages]: The pages and their states are declared in `web/src/pages.ts`, and a test holds that list to the table of pages in `docs/blueprint/interfaces.md`.
[^gaps]: `GAPS.md`, sections "Sign-in and the operating record" and "The pages".
