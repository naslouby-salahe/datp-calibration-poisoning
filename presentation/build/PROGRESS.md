# DATP-CP presentation build — progress record

Single source of truth: `build/*.py` (`slides.py`, `anim.py`, `notes.py`, `lib.py`, `build_deck.py`).
Regenerate both decks: `PY=<python with requirements.txt> bash build/qa/run.sh` (LibreOffice + poppler for rendering).
The notes-free deck is derived from the saved notes package (notes slides and notes master dropped), so slides are identical.

| Phase | State |
|---|---|
| Claim ledger (`verify_claims.py` -> `claims_ledger.md`, `claims.json`) | done, 49 claims re-derived from `results/analysis/*.csv`, 0 failed |
| Slides 1-14 (no backup slides) | done |
| Animations | 16 clicks / 16 effects (one 0.4 s fade per click), `qa/anim_audit.py` PASS |
| Speaker notes (`notes.py`) | done, 929 spoken words, 7:38 at 150 wpm (estimate, no rehearsal), `qa/notes_audit.py` PASS |
| Parity / white background / identical render | `qa/parity_audit.py`, `qa/visual_audit.py <dir>` PASS |
| Real PowerPoint | `qa/com_playback.ps1` (Windows host): opened both files, 16 clicks, slideshow played, every click state captured |

Known limitations: charts are native shapes, not chart objects; cluster diagrams on slides 5, 10, 11 are schematic;
poster URL from the task could not be downloaded (logo verified against the conference website header asset instead); no oral rehearsal.


## Final surgical corrections (2026-12-13)
Done: slide 1 presenter tag; 3 legend size; 4 histogram upper tail ~5% + subtitle; 6 calibration-scores -> contamination -> threshold-changes strip + scope sentence;
8 simplified (workflow, 9/20/3/4 config, compact split, matched control); 9 detection-rate definition + 40%-only CI table; 10 subtitle + dotted "may change" Cluster clients;
11 condition label; 12 subtitle + trimmed right column; 13 contribution wording + defense-scope sentence; 14 minimal closing (thanks, name, email, DOI, small QR).
Notes: all specified sentence replacements applied; 945 words, 16 click markers; timing 7:21 @160, 7:44 @150, 8:11 @140, 8:42 @130 wpm (estimates, no rehearsal).
Audits: anim 16 clicks/16 effects; notes, parity, visual PASS; verify_claims 49/49; PowerPoint COM open+playback re-run on final files (14 slides, 16 clicks, no transitions/auto-advance).
Unchanged pixel-identical vs baseline: slides 2, 5, 7.
Limitations: no oral rehearsal; conference poster URL not fetched; charts are native shapes; cluster diagrams schematic.

## Speaker notes final refinement (2026-12-13)
Notes rewritten for word-for-word delivery (1136 words, 16 click markers, no timing lines). Applied by surgical edit of ppt/notesSlides/*.xml only
(99 package entries; 14 notes parts differ, everything else byte-identical); notes.py updated and verified to regenerate identical notes XML.
Notes-free deck I2COMSAPP2026_Paper48_Naslouby.pptx untouched.
