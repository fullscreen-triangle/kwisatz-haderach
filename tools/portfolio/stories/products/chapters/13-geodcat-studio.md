+++
title = "GeoDCAT Studio"
tagline = "Turns any file into a record linked down to its bytes."
division = "information"
label = "Records of files, down to the bytes"
field = "File records and provenance"
family = "recordings"
card = "A desktop program that turns any file into a record of slots, each value linked to the bytes, time span or other values it came from, and each empty slot to its reason."
dek = "A program for one person's machine. Point it at a folder of notes, watch recordings, audio or video, and every file becomes a record. Each slot holds a value with its basis, its depth and its sources down to the bytes, or stays empty with the reason. Which slots matter is for the person to decide."
download = { glob = "geodcat-studio/geodcat-studio-*-windows-x64-setup.exe", platform = "Windows 10 and 11, 64-bit" }
describes = { version = "0.1.0", build = "9a57a8110f32" }
+++

A file on a disk says more than its name, and less than people tend to assume. A video from a phone may state when it was created, where, with which codecs and at which frame size. A watch recording states its first and last position fixes and the sensors that were paired. A note can contain a date and a coordinate typed by a person. Every one of these statements sits at a particular place in the file, written there by a particular program. A different program may have rewritten it since. Software that reads such files usually reports the statements and discards the places. The result is a table of values with no way back to where each one came from.

GeoDCAT Studio keeps the way back. It turns each file into a **record**: a set of named slots, each either filled with a value or empty with a reason. A filled slot carries its sources: the byte ranges it was read from, the span of the recording's own time it was computed over, or the other slots it was computed from. It also carries its *basis* and its *depth*, which together say how the value was obtained. Nothing in the record is a judgement about the file. The program does not decide which slots matter, how many must be filled or what the values mean taken together. Those questions belong to the person using it, who can see, for any value, exactly what it rests on.[^readme]

The studio is the desktop form of **geodcat-ap-plus-consumer**, a Rust workspace begun in October 2026 to read sports-watch recordings into metadata records. That workspace later grew a reader for the place and time of recordings, described on the page [GeoDCAT geocoding and rotation](05-geocoding-recordings.html). The studio adds no new physics. It puts the workspace's readers, and the video imprints of [kage](06-kage.html), behind one record model and one window, and it ships as an installer with versions and updates.[^crate]

## A record is a set of slots

A **slot** is a name with a type and a short description: `media.created` is a date-time, "Stated creation time"; `activity.first_fix` is a point, "First fix". Slots are grouped under the **reader** that fills them. The standard edition carries nine readers and 74 slots.[^catalogue]

| Reader | Slots | Reads | Runs |
|---|---|---|---|
| file | 6 | every file: name, size, modification time, SHA-256, format, media type | at once |
| text | 6 | plain text: encoding, lines, words, and dates, coordinates and addresses written in it | at once |
| activity | 14 | FIT, TCX, GPX and KML recordings: vendor, product, fixes, first and last fix, bounding box, channels, sensors | at once |
| image | 8 | PNG and JPEG: size, bit depth, and the camera, software, time and position of an EXIF block | at once |
| media | 9 | WAV and MP4-family containers: stated duration, creation time, codecs, frame size, sample rate, position, device, software | at once |
| imprints | 9 | decoded audio: rate, channels, duration, and readings of mains hum, noise floor, bandwidth and stereo field | in the background |
| kage | 13 | decoded video: frame rate, shots, and readings of sensor noise, mains flicker, star-field rotation and the drift of the sun or moon | in the background |
| geocode | 4 | a claimed place and time, tested against a catalogue of datasets | in the background, once its inputs are supplied |
| user | 5 | values a person supplies: a claimed place, radius and window, and a note | when supplied |

Each reader runs on every file it applies to, and each of its slots ends in one of two states. A **filled** slot holds a value: text, a number with its unit, an instant in Coordinated Universal Time (UTC), a point, a bounding box, a list, or a closed interval. An interval is never collapsed to a point.[^model] An **empty** slot holds a reason. The reason is not an error message. It states why this reader has no value for this slot of this file. "The wav container does not state it." "Kage is not installed", followed by where to put it. "Below resolution: 3.0 s of audio; 8 s needed for two frames." "Waits for supplied claim.radius_m."

### Basis and depth

Two short labels say how a filled value was obtained. The **basis** is one of three, defined in the record model as follows.[^model]

- **stated**: fixed by definition.
- **supplied**: provided from outside the reader: the file system, a vendor field, a person.
- **derived**: computed by a reader from stated and supplied values.

MPEG-4 Part 14 (MP4) is a video format of the Moving Picture Experts Group (MPEG). A creation time read from an MP4 header is *supplied*: the writing program put it there, and the reader only decodes it. A file's SHA-256 is *derived*: the reader computed it from every byte. The distinction matters for what a value can be used for. A supplied value is as good as the program that wrote it; the media reader's note on `media.created` says that "many writers put local time here, or the time the file was re-encoded". A derived value is as good as the computation and its inputs.

The **depth** counts steps from the raw bytes. A value read directly from the file's bytes has depth 1. A value taken from the file system or typed by a person has depth 0, since it never passed through the file. A value computed from other slots has a depth one greater than the deepest of them:

$$
d(v) \;=\; 1 + \max_{u \,\in\, \mathrm{slots}(v)} d(u),
$$

where $\mathrm{slots}(v)$ are the slots $v$ cites. `file.format` is read from the first bytes (depth 1), and `file.media_type` follows from `file.format` (depth 2). An activity's fix span is the difference between its first and last fix times, both depth 1, so it has depth 2.

### Sources

A filled value names where it came from, as one or more **sources** of five kinds.[^model]

| Source | What it names |
|---|---|
| bytes | a byte range of the file, end exclusive |
| part | a named part of the file's structure: a box, a chunk, a message, an element |
| time | a window of the recording's own time, in seconds from its start |
| slot | another slot, which this value was computed from |
| external | something outside the file: the file system, a person, a catalogue |

The first two are what "down to the bytes" means in practice. When the studio says a video was made at a given position, the position cites eight bytes at a stated offset. Clicking a source in the interface highlights its bytes in a hex view, or its part in the tree of the file's structure.

```chart
{"caption": "Every slot of seven sample records, as the studio wrote them: a two-line note, one run saved as FIT, TCX and GPX, a still frame, a 3 s tone and a 3 s video (the book's `13-studio.py`, reading `geodcat-studio-cli annotate --json`; values left out). 158 slots, 106 filled and 52 empty. Click **empty** in the state bars: the reasons below fill with the 25 slots whose file does not hold them, 13 kage slots that wait for a tool, and 8 geocode slots that wait for supplied values. Click **kage** in the matrix: all 13 are the video's. Click **bytes of the file** in the citations: 57 values, every reader but the user's.",
 "spec": {"version": "spectacular/v0", "data": {"url": "13-slots.csv"},
  "fields": {"file": {"type": "nominal", "domain": ["note.txt", "run.fit", "run.tcx", "run.gpx", "frame.png", "clip.wav", "clip.mp4"]},
             "kind": {"type": "nominal"},
             "reader": {"type": "nominal", "domain": ["file", "text", "activity", "image", "media", "imprints", "kage", "geocode", "user"]},
             "slot": {"type": "nominal"},
             "state": {"type": "nominal", "domain": ["filled", "empty"]},
             "basis": {"type": "nominal", "domain": ["supplied", "derived", "empty slot"]},
             "depth": {"type": "nominal", "domain": ["0", "1", "2", "empty slot"]},
             "cites": {"type": "nominal", "title": "a filled value cites", "domain": ["bytes of the file", "decoded samples", "other slots", "the file system", "a person", "no location given", "empty slot"]},
             "why_empty": {"type": "nominal", "title": "why a slot is empty", "domain": ["the file does not hold it", "a tool is missing", "waits for a supplied value", "below resolution", "a precondition is unmet", "an earlier slot is empty", "filled"]}},
  "layout": {"columns": 2},
  "views": [
   {"id": "m", "type": "matrix", "title": "Slots by file and reader", "x": "reader", "y": "file", "height": 280, "span": 2},
   {"id": "s", "type": "bars", "title": "State", "field": "state"},
   {"id": "b", "type": "bars", "title": "Basis", "field": "basis"},
   {"id": "d", "type": "bars", "title": "Depth", "field": "depth"},
   {"id": "c", "type": "bars", "title": "A filled value cites", "field": "cites"},
   {"id": "w", "type": "bars", "title": "Why a slot is empty", "field": "why_empty", "span": 2}]}}
```

Seven of the 106 filled values in the figure name no location. They are the lists of channels and sensors an activity reader assembles across a whole file, and the codec name the audio decoder reports. The record shows them as they are, without a source, and does not invent a range to fill the gap.

## Down to the bytes

Citing bytes needs a map of the file. Before any reader runs, the studio walks the file's structure and lists its **parts**: named byte ranges in the vocabulary of the format.[^structure]

- **MP4, QuickTime movies, MP4 audio (M4A) and the High Efficiency Image File Format (HEIF)**: the nested boxes (`ftyp`, `moov`, `mvhd`, `trak`, `udta` and the rest), with the fields of the movie and track headers.
- **Waveform Audio (WAV) and other files of the Resource Interchange File Format (RIFF)**: the chunks, with the fields of the `fmt ` chunk.
- **Garmin's Flexible and Interoperable Data Transfer (FIT) format**: the file header and every definition and data message, with the fields of each.
- **GPS Exchange Format (GPX), Training Center XML (TCX) and Keyhole Markup Language (KML)**: the XML elements, with their byte offsets in the text.
- **PNG and JPEG**: the chunks and segments, with the header fields and an Exchangeable Image File Format (EXIF) block when there is one.

While walking, the studio decodes the values a format states plainly and records the bytes each came from. The walker is written defensively: a length field that points beyond the end of the file stops the walk with a note, never a crash. A large file is read by seeking, never loaded whole. Readers then cite these **anchors** instead of decoding the same bytes again.[^structure]

The MP4 location field shows why the map has to be exact. Apple's tools write a position as ISO 6709 text in a box named `©xyz`. FFmpeg writes a 3GPP `loci` box instead, whose longitude and latitude are signed 32-bit numbers in 16.16 fixed point:

$$
\lambda \;=\; \frac{L_{\text{lon}}}{2^{16}}, \qquad \varphi \;=\; \frac{L_{\text{lat}}}{2^{16}} ,
$$

with $L$ the integers as stored. A reader that knows only `©xyz` finds no position in an FFmpeg file and reports none, which is true of what it looked at but not of the file. The studio reads both, and its value says which box it came from. For a `loci` box the detail reads "written as a 3GPP loci box (16.16 fixed point)", and the source is the eight bytes of the two integers.[^loci]

```chart
{"caption": "Every byte range that a slot of the sample video cites, on the file's own offsets (45,767 bytes; the book's `13-studio.py`). Brush from about 41,800 to 42,400 to keep the header fields of the movie: creation time, duration, frame size and the first codec. Click **media.position**: eight bytes at 45,748, the two 16.16 integers of the `loci` box, beside the software name the writer left at 45,719. The SHA-256 spans every byte; the format, bytes 4 to 12, is the `ftyp` box and its major brand.",
 "spec": {"version": "spectacular/v0", "data": {"url": "13-bytes.csv"},
  "fields": {"reader": {"type": "nominal", "domain": ["file", "media"]},
             "slot": {"type": "nominal"},
             "first_byte": {"type": "quantitative", "title": "byte offset"},
             "end_byte": {"type": "quantitative", "title": "end (exclusive)"},
             "bytes": {"type": "quantitative", "title": "bytes cited"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "i", "type": "interval", "title": "Byte ranges cited, by slot", "low": "first_byte", "high": "end_byte", "label": "slot", "color": "reader", "height": 320, "span": 2},
   {"id": "r", "type": "bars", "title": "Reader", "field": "reader"},
   {"id": "s", "type": "bars", "title": "Slot", "field": "slot"}]}}
```

Time works the same way for media whose samples can be addressed. For uncompressed audio the map from time to bytes is exact,

$$
b(t) \;=\; b_0 + \lfloor t \cdot f_s \rfloor \cdot a ,
$$

with $b_0$ the first byte of the data chunk, $f_s$ the sample rate and $a$ the block alignment. A value computed over a stretch of a WAV file can therefore cite both the time window and the bytes that hold it. For compressed audio and video no such map exists, so values computed from decoded samples cite only the time window.[^model]

## Empty is a value

Most metadata tools leave an empty field blank. In the studio an empty slot is as much a part of the record as a filled one, because its reason says what kind of absence it is. Six kinds appear in the sample records above.

| Kind of reason | Example | What changes it |
|---|---|---|
| the file does not hold it | "the wav container does not state it" | a different file |
| a tool is missing | "kage is not installed" | installing the tool |
| waits for a supplied value | "waits for supplied claim.radius_m" | a person supplying it |
| below resolution | "3.0 s of audio; 8 s needed for two frames" | a longer recording |
| a precondition is unmet | "one channel" | a stereo recording |
| an earlier slot is empty | "no hum was read, so no grid area follows" | the earlier slot filling |

The distinction matters to anyone building on the record. "This container does not state a device" is a fact about the file. "Kage is not installed" is a fact about the machine, and will change when the tool is put in place. Nothing in the record pretends that an absent value is a negative finding.

## Chains of slots

Some readers take slots as well as files. The geocoder tests a claimed place and time against a catalogue of datasets: grid frequency records, the sun, the stars. Its method is the subject of the page on [geocoding and rotation](05-geocoding-recordings.html). In the studio it takes four slots, `claim.place`, `claim.radius_m`, `claim.from` and `claim.to`, and runs only when all four are filled. Until then its run is *waiting*, and each of its slots is empty with the reason naming the slots it still lacks.[^geocode]

Those four slots belong to the **user** reader: values a person supplies. A supplied value is a source like any other. It is stored with who supplied it and when, its source is a person, and the record keeps its history. When a person supplies a radius, the geocoder's inputs change, and the studio runs it again. Runs are kept by the file's digest, the reader and a digest of the run's inputs. The same bytes with the same inputs give the same run, so nothing is recomputed while it cannot change. A renamed or copied file keeps its record.[^workspace]

Supplied values are how slot filling chains. A person who needs a recording's place and time supplies the claim. The geocoder fills its slots or says why it cannot, and a schema (below) can name the geocoder's slots among its own. Each link in such a chain is visible, and each value's depth says how many steps it lies from the bytes.

```chart
{"caption": "What every filled slot of the seven records rests on, as a graph in layers (the book's `13-studio.py`): sources on the left, values to the right, one layer further for each step of computation. Slots that take part in a chain are their own nodes; the rest are grouped by reader, as in **media slots**. Click **file.media_type** or **activity.bbox**: depth-2 values, one step past the slots read from bytes. Click **awaited** in the link bars: the geocoder's inputs for the tone and the video. For the video a place and a window were supplied and the radius was not, so the geocoder still waits.",
 "spec": {"version": "spectacular/v0", "data": {"url": "13-chain.csv"},
  "fields": {"file": {"type": "nominal", "domain": ["note.txt", "run.fit", "run.tcx", "run.gpx", "frame.png", "clip.wav", "clip.mp4"]},
             "source": {"type": "nominal"},
             "target": {"type": "nominal"},
             "link": {"type": "nominal", "domain": ["rests on", "supplied", "awaited"]}},
  "layout": {"columns": 2},
  "views": [
   {"id": "g", "type": "layers", "title": "What each value rests on", "source": "source", "target": "target", "height": 560, "span": 2},
   {"id": "f", "type": "bars", "title": "File", "field": "file"},
   {"id": "l", "type": "bars", "title": "Link", "field": "link"}]}}
```

## Schemas a person writes

The record answers "what does this file hold?". A person's question is usually narrower: does it hold what a catalogue entry needs, or what a report on an interview recording needs? The studio leaves that question to **schemas** the person writes, in LinkML, the schema language of the Linked Data Modeling Language project.[^schema]

A schema file in a workspace's `schemas/` folder declares classes and their slots. The studio **projects** each record onto every class: for each slot of the class, it shows what the record holds. A class slot is matched to a record slot by its `slot_uri`, by an `exact_mappings` entry, or by its name. A required slot is marked, and a slot with no match says so. Every row with no value carries a button that opens the form for supplying it. The projection does not judge whether the record is enough for the class. The module's own header puts it in one line: a projection "lists, slot by slot, what the record holds; it does not judge whether that is enough."[^schema]

The studio's own catalogue is available as LinkML too, so a schema can import the 74 slots by their URIs instead of repeating them. Three starter schemas come with the standard edition: an archive catalogue entry, a capture claim and an activity summary. They are written into `schemas/` on request, as examples to edit.[^starters]

## Provenance as a graph

Everything in a record can be exported as a provenance graph in TriG, using the Provenance Ontology (PROV-O) of the World Wide Web Consortium (W3C). Each file becomes one named graph.[^prov]

- The file is a `prov:Entity` and a `dcat:Distribution`, named by its SHA-256.
- Each reader run is a `prov:Activity` that used the file and is associated with the reader, a `prov:SoftwareAgent`. The reader acts on behalf of the product, named with its edition and version.
- Each filled slot is an entity generated by its run. It is `prov:wasDerivedFrom` the byte ranges it cites, as `urn:sha256:<digest>#bytes=<start>-<end>`, from time windows as Media Fragments (`#t=`), and from the other values it was computed from.

The graph therefore carries the same links as the interface, in a form other tools can query. A folder's records can also be exported as one JSON file, the same structure the program's API serves.

## The program

The studio is two executables. `geodcat-studio` is the program people start: it has no console window, starts the studio or finds the copy already running, and opens it in the default browser. A folder dropped on it is added to the folder list. `geodcat-studio-cli` does the same work from a terminal. Its `annotate` prints the records of files and `prov` writes the provenance graph of a folder. `catalogue` prints every reader and slot or the LinkML schema, and `serve` starts the studio and prints its address.[^program]

The studio's server listens only on the loopback interface, so no other machine can reach it. Every request must carry a token that the start-up address holds in its fragment, the part of a URL a browser never sends to a server. Other programs on the same machine cannot use the studio without it. The interface is built into the executable, and nothing is fetched from the network to show it.[^server]

The window has a sidebar of folders and files, and seven tabs for the selected file.

| Tab | What it shows |
|---|---|
| Record | every reader's run and slots, values with their basis, depth and sources, reasons for empty slots, and the form for supplying a value |
| Bytes | a hex view; clicking a source scrolls to its bytes and highlights them |
| Structure | the tree of parts, each with its byte range |
| Provenance | the runs, their inputs and the sources of each value as a graph |
| Schemas | the record projected onto each class of the workspace's schemas |
| Views | charts: a recording's track and channels, values placed on the recording's time line, point values by latitude and longitude; the audio or video itself, which a click on the time line plays from that moment |
| Export | the record as JSON, the provenance graph of the file or the folder, and the catalogue as LinkML |

The slow readers, imprints, kage and the geocoder, run in the background. Their slots show *running* until they finish, and the rest of the record is usable meanwhile. Kage and FFmpeg are separate programs. The studio looks for them in a fixed order: an environment variable naming each, a `tools` folder beside the executable, the executable's own folder, then the system path. When one is missing, its reader's slots are empty and the reason says where to put it.[^tools]

## Versions, editions and updates

The studio has a version number of its own, major.minor.patch, independent of the rest of the workspace. A released version is never rebuilt under the same number. The release script refuses to overwrite a version folder, and each release lists its changes in the changelog that ships with it.[^release]

An **edition** is one TOML file. It gives the product's name, its release channel, the Windows installer's application identifier, the readers it carries, the starter schemas it offers and where it looks for updates. The edition is chosen when the program is built and compiled into it. A build for one organisation therefore differs from the standard one by a single file. It has its own name, its own identifier so that it installs beside other editions, its own update address and its own readers.[^edition]

Each release produces an installer and a portable zip of the same files. The installer is built with Inno Setup and installs per user, without administrator rights, into the user's own programs folder. It adds a Start-menu entry and, if asked, a desktop shortcut. Running a newer installer upgrades in place and keeps the folder list, settings and supplied values. The release also writes a manifest, `latest.json`, holding the version, the release date, the notes and, for each download, its address, size and SHA-256.[^release]

The standard edition reads its manifest from `https://groupbench.com/download/geodcat-studio/latest.json`, beside the installer offered at the top of this page. The **Updates** button, and `geodcat-studio-cli update-check`, read the manifest and compare its version with the running one. A manifest for another edition is refused rather than compared. When a newer version exists, the dialog shows its notes, the download links and their checksums. The program downloads and installs nothing by itself, so an update happens only when its user runs a new installer.[^edition]

## What it does not do

The first release runs on 64-bit Windows only; the code is portable, and other platforms wait on builds and installers for them. Kage is not bundled with the standard installer, so its 13 video slots stay empty until kage is placed in the tools folder. The studio reads files on the machine it runs on and contacts the network only to fetch an update manifest when asked.[^limits]

The rest is deliberately outside the program. It does not rank files, score records or say whether a file is what someone claims it is. A record is a list of what each reader could and could not fill, each value with what it rests on. What a person concludes from it is their own work, and the studio's part is to make every step of that work traceable to the bytes.

[^readme]: geodcat-ap-plus-consumer `studio/README.md`, opening paragraphs; `crates/gdc-studio/src/model.rs`, module header ("The record of a file: its structure (byte ranges), and the values readers gave its slots, each with its basis, depth and sources down to the bytes").
[^crate]: geodcat-ap-plus-consumer, crate `crates/gdc-studio` and the interface in `studio/`; the workspace's `README.md` §1 for the origin in sports-watch recordings.
[^catalogue]: `geodcat-studio-cli catalogue`, standard edition 0.1.0; slot definitions in `crates/gdc-studio/src/readers.rs`.
[^model]: `crates/gdc-studio/src/model.rs`: `enum Basis`, `enum State`, `enum Value` ("A closed interval containing the quantity. Never collapsed to a point"), `enum Source`, `struct SlotValue` (depth: "Steps between this value and the raw bytes"), and `enum TimeMap` ("Uncompressed samples: byte = data_start + floor(t · rate) · block_align").
[^structure]: `crates/gdc-studio/src/structure.rs`, module header ("a malformed length ends the walk with a note, never a panic"), functions `walk`, `fit`, `xml`, `png`, `jpeg` and the RIFF and MP4 walkers; `struct Anchor` in `model.rs`.
[^loci]: `crates/gdc-studio/src/structure.rs`, the `loci` and `©xyz` arms of the MP4 walker; `readers.rs`, the media reader's position lookup.
[^geocode]: `crates/gdc-studio/src/readers.rs`, the geocode reader (`takes: ["claim.place", "claim.radius_m", "claim.from", "claim.to"]`); crate `crates/gdc-geocode`.
[^workspace]: `crates/gdc-studio/src/workspace.rs`, module header ("the same bytes and inputs give the same run").
[^schema]: `crates/gdc-studio/src/schema.rs`, module header; `studio/src/views/schemas.ts`.
[^starters]: `studio/starters/`; the edition's `starters` list in `studio/editions/standard.toml`.
[^prov]: `crates/gdc-studio/src/prov.rs`, module header and the writer of each graph.
[^program]: `crates/gdc-studio/src/bin/studio.rs` (header: "double-click it, or drop a folder on it"), `crates/gdc-studio/src/bin/cli.rs`.
[^server]: `crates/gdc-studio/src/server.rs`, module header ("loopback only, every API request carrying the token that the address given at start holds in its fragment"); `build.rs` embeds the interface.
[^tools]: `studio/README.md`, section "Tools".
[^release]: `studio/README.md`, section "Versions and updates"; `studio/release.sh`; `studio/release/package.py`; `studio/installer/studio.iss`; `studio/CHANGELOG.md`.
[^edition]: `crates/gdc-studio/src/edition.rs`, module header and the update check; `studio/editions/standard.toml`.
[^limits]: `studio/README.md`, sections "Tools" and "Versions and updates"; `studio/installer/studio.iss` (64-bit Windows).
