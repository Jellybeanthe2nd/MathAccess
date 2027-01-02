# Experimental PDF import

**Use a trusted, student-only PDF.** PDF files lose LaTeX solution boundaries. The helper rejects some obvious answer headings but cannot reliably detect hidden text, answers, clues, images or omitted content. Do not use teacher copies or run the recovered text through a TeX compiler.

## Try the included example

Open index.html in the extracted MathAccess folder. Choose the file demo/student.review.txt. Compare it to demo/student.pdf. The five expressions are numbered in reading order for review, so check expression 4 (the integral) especially closely. Verify the full worksheet and tick the review box to enable download. Edits reset the check. Open the downloaded worksheet.html to try interactive reading.

## Convert your own PDF

The optional helper requires Python 3.10+ and TeX Live or MacTeX with kpsewhich and Computer Modern TFM files. Check that `kpsewhich cmr10.tfm` prints a path. From the extracted project root on macOS or Linux, run once with internet access

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r pdf/requirements.txt
```

For each student PDF, run locally, replacing the quoted path

```sh
.venv/bin/python pdf/import_pdf.py --student-only "/path/to/worksheet.pdf"
```

Open the resulting worksheet.review.txt in index.html. Existing files are never overwritten. The helper sends nothing over the network and never compiles the input. Keep drafts private. Check against the PDF, correct the editable source, update the preview and review before downloading. Share only the final student HTML. The checkbox is a reminder, not a security boundary.

## Scope and failure modes

- Target short, single-column pdfLaTeX worksheets in Computer Modern with generous vertical spacing. Maximum 5 MB, 5 pages and 8,000 glyphs per page. Each page must begin a new question. Use consecutive labels such as Problem 1., Question 1., Exercise 1., Exercice 1. or 1. and optional lettered parts (a), (b). Keep prompts short. Material before the first question on each page and isolated page numbers in the bottom margin are omitted. Restore any title, instructions or marks manually.
- Row grouping uses glyph centres, font sizes and gaps. Roman words separate inline maths from prose. The helper asks [Adam DePrince’s pdfmath](https://github.com/adamdeprince/pdfmath) to parse each region, then translates a few spacing, operator and matrix conventions for the existing MathAccess editor. Its structural confidence below 0.9 flags an expression for extra review. This heuristic cannot measure correctness or catch missing expressions.
- Adjacent lines can merge. Purely numeric expressions, unusual fonts, ligatures, punctuation, single letters, wrapped lines, labels, diagrams, tables and complex layouts can be lost or misread. No OCR, handwriting, scans, automatic answer removal, choice or points reconstruction. Stop and use original LaTeX if unsure. No general accessibility guarantee.
- pdfmath 0.1.0 (MIT, copyright 2026 Adam DePrince) and pdfminer.six (MIT) install separately with their own licences and notices. This helper uses pdfmath's Python API. No upstream source or weights are bundled.

## Reproduce

Install Playwright for Python, its Chromium browser and a full TeX installation including the packages in tests/gemini.tex. From the project root run

```sh
.venv/bin/python -m pip install playwright
.venv/bin/python -m playwright install chromium
PDF_PYTHON=.venv/bin/python .venv/bin/python pdf/test_import.py
.venv/bin/python test.py
```

The PDF test compiles only the repository fixture, rejects its answer-bearing version, exercises student versions at 11 and 12 pt, checks overwrite protection, imports through the file picker, tests review gating and compares all five exported English MathJax labels to the LaTeX baseline. These are two layouts of one worksheet. Safari, VoiceOver and NVDA remain unverified.
