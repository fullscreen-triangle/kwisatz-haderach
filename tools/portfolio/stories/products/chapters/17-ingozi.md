+++
title = "Ingozi"
tagline = "The engine of a fighting game in which every blow costs both fighters."
division = "creative"
label = "A fighting game's engine"
field = "Game engine"
family = "sound"
card = "The engine of Herere yeNgozi, a fighting game in three dimensions, computes what one contact does to two bodies, what each heart can still deliver and what each fighter carries into the next fight, with no list of moves and no meter."
dek = "In Herere yeNgozi every blow costs the fighter who gives it and the fighter who receives it, and nothing is undone. Its engine, ingozi, holds no list of moves and no meter of a fighter's condition. It holds numbered statements, each tagged with what backs it, and final code that gives the same bits as its prototype on every case of its fixtures."
download = { glob = "ingozi/herere-*-windows-x64-setup.exe", platform = "Windows 10 and 11, 64-bit" }
describes = { version = "0.0.0.20261231", build = "5773315dd8b9", source = "ingozi@aee896c" }
+++

**Herere yeNgozi** is a fighting game in three dimensions, and its short name is **herere**. Its engine is **ingozi**. In the game every blow costs the fighter who gives it and the fighter who receives it. Nothing is undone, and a fighter carries their body and heart from one fight to the next. There is no list of moves and no meter of a fighter's condition.[^readme]

The engine decides what happens. The game draws it and takes the player's hands. Every answer is computed by fixed rules, and no language model takes part.[^scope]

## A blow that costs both fighters

The blueprint gives the game one catch: the injuries are realistic. A player aims a limb at a point, with some effort. What that turns out to be follows from the two bodies at that instant. A blow can glance. The same blow can break the hand that gave it, break a jaw, or end the fight.[^blueprint]

The derivation fixes this in principles, each a convention with its reason. The engine holds what happened, and no verdict: no field says "injured", "health" or "damage". No act has a number of its own, so there is no table from a kind of blow to an effect. Nothing is undone: an act is added to a fighter's record and stays. The same request gives the same answer, so a fight can be replayed.[^scope]

Every numbered statement carries one of six tags, and the tag says what backs the statement.[^tags]

| Tag | Letter | What backs it |
|---|---|---|
| definition | D | Nothing is claimed. |
| convention | C | The reason given beside it. |
| proved | T | A proof written out in the derivation. |
| tested | X | A test, named beside it, which fails otherwise. |
| source | S | The document it names, and how that document presents it. |
| open | O | Nothing yet. |

A proved statement is true of real numbers, and the engine computes in doubles. Where the two part, a convention says what the engine does, and a tested statement checks it.

## What the engine holds

The table gives, for each part, the statements proved, the cases its tests run on, and the source named.[^tags]

| Part | Proved | Cases | Source |
|---|---|---|---|
| exhaustion and recovery | T3.1–T3.8 | 238, 133 | the residual algebra of mekaneck |
| the heart at one state | T4.1–T4.3 | 158 | the paper *Cardiac equations of state*, in brut |
| circulations and lesions | T5.1–T5.6 | 122 | the language Vitruvius, in hehahe |
| a contact | T6.1–T6.7 | 239 | elementary mechanics |
| tolerances | T6.8, T6.9 | 197 | — |
| segments, a strike | T13.6 | 152 | hehahe |
| a muscle | T14.1–T14.5 | 199 | hehahe |
| the heart at work | T14.6–T14.9 | 145 | the same paper; textbooks, not opened |
| choosing an act | T8.5–T8.10 | 302 | — |
| an exchange | T13.1–T13.5, T14.10 | 71 | — |
| a fight, a rest, a reading | T15.1–T15.3 | 41 | — |
| the record | T16.1–T16.4 | 89 | — |
| the hand | T17.1, T17.2 | 52 | — |
| the cost of a pause | T18.1–T18.3 | 49 | — |

The tools hehahe, brut and mekaneck are the author's own. Each idea is stated again in the derivation, and no code of them is in the engine.[^scope]

### Exhaustion and recovery

A quantity $S$ stands above a floor $\beta$. An event of power $\kappa$ closes that fraction of the gap between them:

$$
S' = \beta + (S - \beta)(1 - \kappa), \qquad 0 < \kappa < 1.
$$

A cascade of events leaves the fraction $R = (1 - \kappa_1)(1 - \kappa_2) \cdots (1 - \kappa_n)$ of the first gap. Powers multiply and do not add: two events of power one half close three quarters of the gap. No finite cascade reaches the floor. An effort is an event on a reserve. A rest is an event on the deficit below the reserve's ceiling. So a reserve that was drawn on never returns to its ceiling.[^residual]

### The heart

Each fighter has a simulated heart, with a state of five numbers. Two lines are taken from the author's paper. For the ventricle when a beat ends, $P = E_{es}(V - V_d)$. For the arteries, $P = E_a \cdot SV$. The volume of a beat follows from them, with a proof:

$$
SV = \frac{E_{es}\,(EDV - V_d)}{E_{es} + E_a}.
$$

Here $E_{es}$ and $E_a$ are the elastances of the ventricle and of the arteries. $EDV$ is the volume when a beat begins, and $V_d$ the volume at which the ventricle holds no pressure. A beat stays inside its bounds, so a heart cannot empty itself. The paper gives a heart at rest with a beat of 67 millilitres, and a test holds the engine to it.[^heart]

### A contact

A blow is one contact of two parts. Five numbers describe it: the effective masses $m_1$ and $m_2$, their speeds along the line of the contact, and the restitution $e$. With $v$ the closing speed, the impulse is

$$
J = (1 + e)\,\mu\,v, \qquad \mu = \frac{m_1 m_2}{m_1 + m_2},
$$

and the two parts together lose the kinetic energy

$$
A = \tfrac{1}{2}\,\mu\,v^2\,(1 - e^2).
$$

Both parts receive the same impulse. That is the rule of the game, derived: the hand takes what the jaw takes. The reduced mass $\mu$ is below both masses, so a fast hand with nothing behind it delivers little.[^blow]

### Circulations and lesions

A body is a set of circulations. Each is a closed loop: a path out and a path back over elements with a gain above zero. An injury is a lesion, of two kinds. An attenuation multiplies the gain of one element by a factor above 0 and below 1. A severance removes one element. The derivation proves that no number of attenuations is a severance. So there is no single scale of injury from light to heavy. A bruised muscle works, and delivers less. A limb with a severed loop does not complete what it began. A knockout is the loop that keeps a fighter upright, open. It can happen at the first blow of a fight.[^body]

### Tolerances

Two tolerances decide what a load does to a part. A load at or below the first causes no lesion, one at or above the second a severance, and one between them an attenuation. For a load $L$ and tolerances $b$ and $s$, its power is $(L - b)/(s - b)$. The load is the impulse of the contact. Both tolerances are multiplied by what is left of the part, so the same blow does more to a damaged part. These rules are conventions. The module is handed its tolerances and holds none.[^blow]

### The muscle and the strike

The segments of a body follow from its mass and its height, by a table that hehahe holds. The mass behind a strike is the mass of the segments joined behind the striking part. The strike follows the smoothest movement. Over a fraction $\tau$ of its time it has covered the fraction $10\tau^3 - 15\tau^4 + 6\tau^5$ of its distance. Its peak speed is fifteen eighths of its distance over its time, and a strike lands at that speed.[^exchange]

A muscle sets the time. Let $a$ be the share of the muscle that is called on, $v$ the speed at which its fibre shortens, and $V = v_{max}(1 + 3a)$. The muscle model that hehahe holds gives the force

$$
F = F_0 \, a_f \, a \, \frac{V - 4v}{4v + a_f V}.
$$

A strike is thrown in the shortest time in which the muscle can throw it. For a body of 75 kilograms and 1.80 metres the engine gives an arm of 3.7 kilograms and a reach of 0.66 metres. With the muscle of hehahe's example, that strike takes 0.325 seconds and lands at 3.8 metres per second.[^muscle]

A strike is work, and work that the heart has not paid for is drawn from the bodily reserve. A fighter can call on as much of a muscle as that reserve holds, so a tired fighter throws the same strike slower. The heart is driven by the share of the reserve that is owed.[^muscle]

### Choosing an act, and the cost of thinking

Acts are handed to the engine, and it holds none. For each act of a fighter and each act of the opponent, a table holds what the fighter gives and what the fighter receives. The balance of an act is the first less the second. A fighter who can read the act the opponent has begun responds with the open act of greatest balance. Otherwise the fighter plans from their record of the opponent. Each act is held to be as likely as its count plus one, over the sum of the counts plus the number of acts. So an act never seen is not impossible.[^movers]

Thinking is effort. Weighing one act draws on the mental reserve, by the law of exhaustion. A mind that cannot weigh even one act keeps the first act of habit. The derivation proves that a tired mind never chooses better.[^movers]

### An exchange, a fight and a rest

In an exchange each fighter thinks and plans, and the two acts meet. Each body takes its lesions, each bodily reserve is settled for the work done, and each record grows. The quicker strike lands first, and the slower one lands only when its act is still open.[^exchange]

One test runs four cases that differ in an effort or in a tolerance, and in nothing else. The strike glances. It bruises the jaw. It breaks the hand on a hard jaw. It breaks the jaw, and the struck fighter has no act left.[^exchange]

A fight is exchanges, one after another, until a fighter has no open act. The engine says who cannot continue, and names no winner. A rest between two fights gives back wind and mind, never all of either, and heals no lesion.[^fight]

### The pause, and a fighter's own reading

The engine stores no reading of a body. A pause shows the fighter's own reading. It holds the pulse, the breath, which acts still complete, and how each part feels: whole, hurt or gone. A pause is an act of the fighter, and it costs the mind. In a fight its power is

$$
\kappa + (1 - \kappa)\,\frac{o + b}{2}.
$$

Here $\kappa$ is the power of a pause between two bodies with no lesion. The share of their body that the fighter has lost is $o$, and $b$ is how far behind the opponent they are. In one tested case a fighter has lost half of the body, and the opponent nothing. A pause of power 0.055 costs the first 0.527, and the second 0.055.[^pause]

### The hand

The player leads one fighter. A lead is one of the fighter's acts and an effort above 0 and at most 1. An input names an aim, a limb and a load, and never a move. The fighter still pays for the choice, by weighing that one act. A mind with nothing to spare does not answer the hand. The fighter then does the first open act of habit.[^hand]

### The record and its replay

A record holds everything that changed a fighter, in order. Its entries are of five kinds: weighed, did, lesion, paused and rested. To replay a record is to apply its entries to the fighter as first declared. The derivation proves that a record gives back the fighter that made it. It also proves that a record with an entry taken out, or one put in, is refused.[^record]

## How it is built

A module begins as a statement in the derivation, with its tag. A prototype in Python follows, with a test for every statement tagged tested. The prototype writes a fixture: a file of cases with its answers. The final code in Rust is held to the fixture. The interface in TypeScript comes last, and decides nothing.[^readme]

The rule between Python and Rust is the same bits, and not a tolerance. The engine computes in doubles, with the four operations and the square root, in one written order. It opens no file and reads no clock. A request outside the domain of a statement is refused by a short code, such as `state_not_above_floor`. Nothing is repaired.[^conformance]

On 29 December 2026 the Rust gave the bits of the Python on all 2187 cases of the fifteen fixtures. The agreement was measured on one machine.[^conformance]

## The program

The program `herere` is one file. It carries the engine and the built interface, and it needs no connection to any other machine. When it starts, it takes a port on the loopback address, `127.0.0.1`, and listens on no other. The first choice is 7817. It makes the token of the run and opens the browser at its page, with the token after the `#` of the address. A browser never sends that part to a server. A request to the engine must carry the token, which is made anew at each start and never written to disk.[^shipping]

A save is one file for one fighter. A damaged save is refused and left as it is. A player commits to one fighter. The program adds every fight to that fighter's record, and gives them back as the last fight left them.[^shipping]

## The sound

Each sound of a fight is made from what the engine answered, and none is recorded. The sounds are a strike that lands, a part that breaks, the air of a strike, a foot and a body on the ground, each fighter's breath and the player's own heart.[^sound]

The engine that makes the sounds is heihachi's, the author's tool for audio. Its own page is [Heihachi Studio](12-heihachi.html). The program carries that engine as one file, and the page loads it when the player turns the sound on. The repository says that no one has heard the sounds yet. Each was rendered and measured.[^sound]

## What works today, and what is made up

Fourteen modules of the engine exist in Python and in Rust. The program opens a page that shows a fight, a blow, the heart and a cascade, computed by the engine, beside a ground in three dimensions. Two figures play the fight back. The player fights by hand.[^readme]

By the repository's `README.md`, the mass behind a strike comes from a mass and a height. Its time comes from a muscle and from what the body has left. The muscle is the example of hehahe, and the heart is the one of brut's paper. The loops, the tolerances and the size of the bodily reserve are made up. No fighter of the game is entered.[^readme]

## Installing it

On Windows the game is installed by one file, `herere-<version>-windows-x64-setup.exe`. It needs no administrator rights. It installs one program, `herere`, into the folder `Programs\herere` under the player's local application data, with an entry in the Start menu. Starting the program opens the game's page in the browser of the same machine.[^packaging]

A fighter and their record are kept elsewhere, in the folder `herere` of the player's application data. Neither installing nor removing the program touches them.[^packaging]

The workspace has had no release, and its version is `0.0.0`. The version of a build is therefore the version of the workspace followed by the day of the commit it was built from. The build offered here is `0.0.0.20261231`, of commit `2898a93`. It was tried on 31 December 2026 on the machine that built it. The installed program served its page, and the engine answered a request that carried the token of the run. A request without the token was answered with status 401. After removal the folder and its folder in the Start menu were gone. The installer is 10.6 MB.[^packaging]

The repository lists four limits of the build.[^packaging]

- The installer is for Windows on x64 only.
- It is not signed, so Windows asks before it runs it.
- The program opens a console, and closing it stops the game.
- The program does not look for a newer build.

## What is not built yet

The build order runs from step 0 to step 9, and only step 0 is closed. The next step is one blow between two figures. It waits for the mass and the height of each fighter and for the choice of controls. It also waits for the tolerances of a jaw, a hand and a head, each with a source.[^order]

A fight does not run in time: an exchange waits for the hand. The opponent does not yield. The ground, the weather and a passer, such as an animal that runs through, have statements and no code. The meshes of the two fighters are not made. For a release, the shipping page still lists a file and an installer for macOS and for Linux, a signature, a program with no console window, and an update that keeps the save.[^order]

[^readme]: The ingozi repository is private. This page describes the game as built from its commit `2898a93`, and the installer as its commit `aee896c` documents it. Paths in these notes are relative to that repository. This note: `README.md`.
[^scope]: `docs/derivation/README.md` and `docs/derivation/01-scope.md`.
[^blueprint]: `docs/blueprint/index.md`.
[^tags]: `docs/derivation/README.md`. The statements by tag are in `docs/derivation/10-ledger.md`, and the cases of each fixture in `docs/architecture/conformance.md`.
[^residual]: `docs/derivation/03-exhaustion-and-recovery.md`.
[^heart]: `docs/derivation/04-the-heart.md`.
[^body]: `docs/derivation/05-the-body.md`.
[^blow]: `docs/derivation/06-a-blow.md`.
[^exchange]: `docs/derivation/13-an-exchange.md`.
[^muscle]: `docs/derivation/14-the-muscle-and-the-heart-at-work.md`.
[^movers]: `docs/derivation/08-movers.md`.
[^fight]: `docs/derivation/15-a-fight-a-rest-and-the-pause.md`.
[^pause]: `docs/derivation/07-readings.md`, chapter 15 for the reading, and `docs/derivation/18-the-cost-of-a-pause.md`.
[^hand]: `docs/derivation/17-the-hand.md`.
[^record]: `docs/derivation/16-the-record.md`.
[^conformance]: `docs/architecture/conformance.md`.
[^shipping]: `docs/architecture/shipping.md`.
[^sound]: `herere/web/src/sound/README.md`.
[^packaging]: `packaging/README.md` and `packaging/windows/README.txt`.
[^order]: `docs/blueprint/build-order.md`, `docs/blueprint/herere.md` and `docs/derivation/09-what-exists-and-what-is-held.md`. For a release, `docs/architecture/shipping.md`.
