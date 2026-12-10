# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

A 3D-printable "vintage photobooth" case for a Fujifilm X-T3 on a tripod plus an iPad Pro (landscape), modelled parametrically in **build123d** Python and driven by the `cad` CLI (text-to-cad plugin; use the `text-to-cad:cad` / `engineering-drawing` / `print3d` skills). Printed in PLA on a Bambu Lab X2D. There is no test suite, linter or package manifest — correctness is enforced by `assert`s inside the model code.

## Commands

```sh
cad run src/xt3_booth_case.py       # build every @model (shell, assembly, print parts, assembly guide); prints document ids
cad model export <doc-id> exports/STL/booth_x.stl exports/3MF/booth_x.3mf   # export one built document
cad run src/export_plates.py        # -> exports/3MF/booth_all_plates.3mf (Bambu Studio project, one part per plate)
cad run src/xt3_booth_drawing.py    # -> PDF/xt3_booth_drawing.pdf (multi-sheet engineering drawing)
```

`cad run` pins the cad release and resolves dependencies itself — don't pip-install build123d. After changing the model, regenerate the affected files in `exports/` (STEP/STL/3MF/GLB) and the PDF; they are committed alongside source changes.

`exports/3MF/booth_all_plates.3mf` is re-saved by hand in Bambu Studio (slice data, filament maps, extra objects). Running `export_plates.py` overwrites all of that, so only regenerate it when the printed geometry changes, and say so first.

## Architecture

- **[src/xt3_booth_case.py](src/xt3_booth_case.py)** is the single source of truth. Everything is derived from the constants at the top (measured sizes of camera, lens, iPad, tripod clamp/column + `ALLOW` clearance). Comments record *why* a number is what it is, often from fit tests on earlier prints — keep that history when editing values.
  - Coordinates: front wall inner face `y=0` (lens points −Y), floor inner face `z=0`, back open (+Y). `XC` is the shared screen/lens/tripod centre line.
  - `shell_body()` builds the whole one-piece shell; `shell()` subtracts pin holes; `shell_piece(name)` slices it into 6 pieces (`PIECES`: 3 columns split at `SEAMS_X` × top/bottom split at `SEAM_Z`) and asserts each is one solid that fits the X2D bed front-face-down.
  - Separate printed parts: `crest()` + `look_here()` (two-colour sign), `lens_ring()` (white, glued on), `column_brace()`, `pins()`.
  - `pin_sites()` is the one list of alignment pins, tagged by group (`bottom`/`top`/`level`/`sign`/`brace`); holes, pin count, drawing notes and the assembly animation all read from it. `check_pin_skin()` asserts holes don't break out of walls.
  - `@model` functions are what `cad` builds/shows: `booth_shell`, `booth_assembly` (asserts lens clearance for both lenses), `booth_assembly_guide` (animated GLB driven by the `GUIDE` keyframe dict — part names must match), and `print_*` per-part exports.
  - `*_ghost()` shapes (camera, tripod, iPad) are reference envelopes only, never printed.
- **[src/export_plates.py](src/export_plates.py)** imports the case module and hand-writes a Bambu Studio 3MF: per-plate layout from `PLATES`, auto-orientation by minimum overhang area (shell pieces forced front face down), filament slots (1 brown, 2 white), and print settings from [src/bambu/x2d_project_settings.config](src/bambu/x2d_project_settings.config). Adding a printed part means adding it to `PLATES` here too.
- **[src/xt3_booth_drawing.py](src/xt3_booth_drawing.py)** builds the PDF with `cad.eng_drawing` from the same constants; notes and dimension text are computed from them. Bump the sheet `revision` when the design changes.

## Revision log

[.claude/REVISIONS.md](.claude/REVISIONS.md) records every change, newest first. After **every** change to the design or the scripts, add an entry before finishing: the date, the drawing sheet revisions after the change (bold the ones that were bumped), what changed and *why* (a fit test, a print problem, an audit finding), and which outputs were regenerated or deliberately left alone. Read it before changing a value, so you don't undo an earlier fix. Add the commit hash when the change is committed.

## Conventions

- Design constraints that recur: printed front face down (no recesses/grooves on the front face — they string), every piece must fit `BED = (235.5, 256, 256)` (dual-nozzle volume), pins only align and glue holds.
- When a part is renamed/added, update all three scripts plus `GUIDE` and the export filenames.
