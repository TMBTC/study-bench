# Notes for Claude: adding a class to Study Bench

The owner is a student who learns visually, by trial and error, and by teaching. Hard rule from the owner: **everything in the app must be verified accurate or it is left out.** Report plainly what was and was not machine-checked. Flag syllabus problems (dates, numbering) instead of silently fixing them.

## Layout
- `src/launcher.html` is the class list page. `courses.json` lists the classes (id, code, name, term, path, localStorage key, note).
- `src/<class>/` holds a course: `template.html`, `app.js`, `pack.json` (all content as one data object), plus any generator scripts.
- `tools/build_site.py` assembles `courses/<id>/index.html` from a pack, template and app, then writes `index.html` and `sw.js`. Add the new class to `COURSES` in that script and to `courses.json`.
- Each class page stores progress in `localStorage` under its own key (for example `bio1005.v1`). The launcher reads `S.tot` and `S.days` from that key, so keep those fields in any new course app.

## Steps to add a class
1. Read the syllabus schedule. Note the term code, test dates, grading, calculator and notes rules, and any weekday/date or section-number mismatches against the book. Ask the owner about mismatches.
2. Extract the textbook text (`pdftotext`, one string per page) and find the printed-page to PDF-page offset on several pages.
3. Pick the first chapters or sections from the schedule (the next exam), read them in full, then write items **in your own words**, each with a printed page and a short excerpt.
4. Verify: every excerpt must be found on its stated page (normalize whitespace, quotes, hyphenation; two-column text interleaves lines, so use short single-line excerpts). For math, parse the displayed question with SymPy, solve independently, compare to the displayed answer, and confirm every wrong choice differs. Drop what fails and report kept/dropped counts.
5. **Never ship book text.** Strip excerpts (`ex`, `bx`) from `pack.json` before committing. Show page numbers only.
6. Labs must be built on pointer events (not HTML5 drag-and-drop). Test on an emulated iPhone with real touch events, including offline.
7. Run `python3 tools/build_site.py`, test, commit, push. GitHub Pages serves the repo root.

## Conventions
- Phone first. Tap targets at least 44px. Self-hosted fonts, no external requests.
- Course apps use the same look: tokens in the template `:root`, bottom tab bar, `Teach it` with Claude grading when the `claude` runtime exists and keyword matching otherwise (on GitHub Pages it is keyword matching only).
