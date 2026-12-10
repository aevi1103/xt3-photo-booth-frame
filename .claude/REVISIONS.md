# Revision log

One entry per design or code change, newest first. Each entry: date, drawing sheet
revisions after the change, what changed and **why** (fit test, print problem, audit…),
and which outputs were regenerated. Sheets: 1 shell (XT3-BOOTH-001), 2 lens ring + pin (-002),
3 LOOK HERE sign (-003), 4 column brace (-004).

## 2026-12-09 — audit fixes (uncommitted at time of writing)
Sheets: 1 F · 2 H · 3 **C** · 4 B
- Sheet 3 sign note said pins show 4 mm; geometry gives 7 mm (15 mm pin, 8 mm hole in the sign),
  and they poke 3 mm through the roof into the case. Note now computed from new `PIN_HOLE_L`.
- Drawing notes no longer hard-code seam offsets (80/64) or pin counts (3 sign, 4 brace);
  computed from `SEAMS_X` and `pin_sites()`.
- `booth_assembly_guide` asserts `GUIDE` keys == guide part names.
- `export_plates.py`: removed unused multi-object-per-plate layout (now asserts one object per
  plate); bed volume read from `m.BED` instead of a duplicate; stale inlay comments fixed.
- `shell_body()` / drilled shell cached per run (`functools.cache`, callers get a copy).
- Added `.gitignore`; untracked `__pycache__/*.pyc` and `.DS_Store`.
- No geometry change: STL/STEP/GLB/3MF not regenerated. PDF regenerated.
  `exports/3MF/booth_all_plates.3mf` deliberately kept: the committed copy was re-saved in
  Bambu Studio (slice data, filament maps, extra object on plate 11) — regenerating wipes that.

## 2026-12-09 — 021a1f5 — CLAUDE.md added
- Project guidance for Claude Code. No design change.

## 2026-12-09 — 449996d — lens inlay replaced by glued-on lens ring
Sheets: 1 F · 2 **H** · 3 B · 4 B
- White lens ring prints separately and glues onto the flat front face; a thin back collar
  (0.8 wall × 1.5 long, 0.15 radial clearance) centres it in the lens hole.
- No recess in the front face: printed front face down, a recess's ledge strings.

## 2026-12-09 — 5af3e41 — lens inlay, pin checks, assembly guide
Sheets: 1 **F** · 2 **F** · 3 **B** · 4 **B**
- Lens ring changed to an inlay (reverted in 449996d).
- Fit adjustments from the first print (clearances, foot length, lens height).
- Pin hole wall check (`check_pin_skin`) added; assembly guide part names and sequence updated.

## 2026-12-07 — 720a0c2 — first version
Sheets: 1 A · 2 A · 3 A · 4 A
- Parametric case, 6-piece shell, sign, lens ring, column brace, pins; drawing; Bambu plates export.
