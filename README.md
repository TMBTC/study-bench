# Syllabook

Syllabus + textbook: a personal study app for college classes. One app on the phone, one card per class. Each class has lessons (learn first), verified practice, hands-on labs, review cards, a teach-it mode and a plan built from its syllabus.

It is a static website (no server, no accounts). It works offline and keeps progress on the phone only.

## Put it on an iPhone

1. Open the site in **Safari** (not an in-app browser).
2. Tap **Share**, then **Add to Home Screen**.
3. Open it from the new icon. Study from the icon every time: progress saved in a Safari tab does not carry over to the icon.
4. Use **Back up or restore my progress** on the first screen now and then and keep the text in Notes.

## Classes

| Class | Folder |
| --- | --- |
| BSC 1005 Introduction to Biology | `courses/bio1005/` |
| MAT 1033 Intermediate Algebra | `courses/mat1033/` |

## Learn, then practice

Every class opens with **Learn**: short lessons with a picture, worked examples (each step says what to do and why, with a final check using real numbers) and quick check-yourself questions. Practice asks a gentle “learn it first?” before a topic whose lesson has not been taken.

## How accuracy is handled

- **Biology:** every question and flashcard cites a textbook page, and each cited sentence was checked against that exact page of the book. The public site and repo carry page numbers only, not book text.
- **Algebra:** every equation and inequality was parsed back from the displayed question and re-solved with SymPy. Every wrong choice was confirmed different from the answer. Section start pages and concept citations were checked against the book.
- Anything that could not be machine-checked (for example the English-to-equation step in word problems) is not claimed to be.

## Adding a class

Send the syllabus and textbook for the class to Claude. It reads the schedule and the book, builds a course pack (lessons, practice, labs, plan) in `src/<class>/`, adds a card to `courses.json`, and rebuilds. See `CLAUDE.md` for the steps.

## Building

```
python3 tools/build_site.py
```

Writes `index.html`, `courses/*/index.html` and `sw.js`. GitHub Pages serves the repository root.
