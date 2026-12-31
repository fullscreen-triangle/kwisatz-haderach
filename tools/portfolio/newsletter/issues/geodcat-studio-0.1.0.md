+++
title = "GeoDCAT Studio 0.1.0"
date = 2026-12-11
dek = "The first release of the desktop program that turns any file into a record linked down to its bytes."
profile = "release"
story = "release/geodcat-studio/0.1.0"
corpus = "4734077f687c4b3630bcf6f41e7516e7a631e2b61101b857861fe5ed2a655017"
+++

GeoDCAT Studio 0.1.0 was released on 11 December 2026. It is the first release. [GeoDCAT Studio](../../product/geodcat-studio/) is a desktop program that turns any file into a record of slots. Each value is linked to the bytes, the time span or the other values it came from, and each empty slot is linked to its reason.

## What the release holds

The notes of the release describe the program part by part.

- **Records.** Any file in a chosen folder becomes a record. Readers fill slots with values that carry a basis (stated, supplied or derived), a depth and their sources. A slot that a reader cannot fill stays empty, with the reason.
- **Readers.** There are readers for files, text, activities (`FIT`, `GPX`, `TCX`, `KML`), images (PNG, and JPEG with `EXIF`), media containers and audio imprints. Video imprints are read through kage, when it is installed. The geocode reader runs on supplied claims.
- **Supplied values.** Any slot can be filled by hand. Supplied values are kept in the folder's `.studio/supplied.json`, and files are never written.
- **Views.** The record, its bytes as hex and text, the file's structure, the provenance of a value, charts and exports. A person's own LinkML schemas are projected onto the record.
- **Exports.** Records as JSON, provenance as `PROV-O TriG`, and the slot catalogue as LinkML.
- **Command line.** `geodcat-studio-cli` has the commands annotate, prov, catalogue, update-check, version and serve.

The program also checks for updates against the release manifest of its edition, and it can write starter schemas into a folder's `schemas/`.

## The file

The installer is `geodcat-studio-0.1.0-windows-x64-setup.exe`, for Windows 10 and 11, 64-bit. It is 4.6 MB, or 4574496 bytes. Its SHA-256 is:

```
9a57a8110f327268fe91e462265c48e8ba461c117497115be5fc2d41a53ff170
```

The version, the file, its size and its hash each rest on two independent records: the update channel of the program, and the file as the site serves it, hashed from its bytes. The date and the notes rest on the update channel alone. The installer is on the [page of GeoDCAT Studio](../../product/geodcat-studio/).
