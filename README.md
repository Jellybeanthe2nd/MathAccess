# MathAccess

Turn a small LaTeX exam or problem set into a single HTML student copy with structured maths, question links, part headings and lettered choices. Runs locally in a browser with JavaScript. The exported page uses native MathML and needs no scripts, fonts to download, account, network, TeX installation or AI service.

## Start in a browser

1. Download and extract the whole repository. Open **index.html** with its neighbouring files intact. Choose **Load exam** or **Load problem set** to try the two synthetic examples. To read a finished example directly, open **exam.html** or **sample.html**.
2. Paste source or open a UTF-8 file. For a small project, select main.tex and its companion files together. The editor shows one combined source. Save the originals separately. Reloading discards changes.
3. Select English or French for generated labels and document language. The editor is English. Supply the prose in your chosen language.
4. After editing, Tab from the source to **Update preview** and press Enter. Check the count of removed solutions and expressions. Resolve any line errors. Numbers refer to the combined source. Compare marks, choices, formulas and order with the original.
5. Choose **Download student HTML**. Open worksheet.html in the student's browser and review the whole copy before sharing **only that file**. Keep the editor and source private.

Students can use the numbered links or heading navigation, zoom the page, and focus a displayed equation to scroll horizontally. Keep inline maths short. Browser fonts, assistive technology and language support affect reading and navigation. Validate with the intended reader.

## How answers are handled

Use the exact conventions in [exam.tex](exam.tex). The editor removes whole supported solution blocks before preparing the title, body or MathML. It treats both choice commands identically. It does not copy source annotations, filenames, a correctness field or solution counts into the export. Student mode is the only mode. Answer-key switches, unmatched boundaries and unsupported commands outside solutions block download. Edits invalidate the last export.

**This is not a redaction service.** Plain text, titles, question prompts, visible clues and choice wording are student-facing. It cannot tell whether those reveal an answer. Check the downloaded file yourself before distributing an assessment. Use trusted source. The app has no analytics or server calls. Your browser may retain form state or downloads.

## Accepted subset

- Use ordinary prose, blank lines between paragraphs and standalone plain headings with \title{...}, \section{...} or \subsection{...}. A fragment works. For full documents use \documentclass{exam} or \documentclass{article} and matching document boundaries. Allowed class options include addpoints and 10pt, 11pt or 12pt. A standalone \usepackage{amsmath}, \addpoints, \noprintanswers or \maketitle is accepted without loading packages. Percent starts a comment. Escape literal percent and dollar signs in prose.
- Put each environment boundary on its own line. In questions use \question[7] and optionally one parts list per question with \part[4]. Put the mark directly after the command. Scores are optional whole numbers 0–9999. Start each entry on a new line. Put two to 26 entries beginning with \choice or \CorrectChoice inside choices. Up to 26 parts. Use enumerate and \item for ordinary numbered exercises. Question numbers continue across lists.
- Use \begin{solution} and \end{solution} on separate lines, without nesting. A simple length such as [2cm] after the opening boundary is accepted. Other solution environments, custom answer macros, conditionals and teacher editions are outside scope.
- Use $...$ or \(...\) inline and \[...\] or $$...$$ for display. Examples include \frac{1}{2}, x^2, \sqrt{x}, \int_0^1 x\,dx and \sum_{i=1}^n i. See the command allowlist in worksheet.js. Bundled [KaTeX](https://katex.org/docs/options) handles expressions with strict errors and trust disabled. The outer reader recognizes a limited line-based document format. It never runs TeX.
- For projects, use a standalone \input{algebra} or \input{algebra.tex} and select algebra.tex with main.tex. Nested inputs are allowed once per file. Use simple letters, digits, hyphens and underscores. No folders, duplicate names, URLs, ZIPs, images, PDFs, bibliography, custom formatting, general macros or arbitrary compilation.
- Limits are 20 files, 200,000 bytes per import, 50,000 UTF-16 code units combined, 200 expressions and 1,000 code units per expression. Unsupported syntax may appear literally. Always review the result.

## Evidence and tests

[Comparison notes](BENCHMARK.md) describe the conversion failures this release targets. Run the following from the project folder with Python 3.12 in a virtual environment. These development tools are optional. Installation downloads test dependencies.

    python -m pip install playwright==1.62.0
    python -m playwright install chromium
    python test.py
    python compare.py

Set CHROMIUM to a local Chromium executable to use an existing browser. The offline browser suite was run on Linux headless Chromium 133. It opens index.html, checks both examples, keyboard actions, malformed input, injection attempts, multi-file import and downloaded HTML. Changing hidden solution content and removing the correct-choice marker must produce identical bytes. EXPORT_SAMPLE=1 regenerates the example HTML files. Keep the source examples synchronized with editor.js. Use only synthetic cases in bug reports.

### Manual checks still required

Test both editor and downloaded file. Record browser, OS, screen reader, voices, fonts and any maths add-on versions with the results. No VoiceOver, NVDA, braille, physical-device, Safari, Firefox or learner trials have been completed.

- With keyboard only, Tab and Shift+Tab through controls and preview. Check visible focus and no traps. Remove a closing delimiter and update. Confirm the error is announced and download disabled. Repair it and check status feedback. Test zoom at 200% and 400%, high contrast, clipping and scrolling.
- On macOS open the download in Safari and toggle VoiceOver with Command-F5. Use Control-Option-U to review headings and links. Jump to question 3, then move through the expression with Control-Option-Right. Try Control-Option-Shift-Down to interact where supported.
- On Windows use NVDA in browse mode with Firefox or Chrome. Check math support for the installed version and any required provider such as MathCAT. Use H and Shift+H for headings, Tab and Enter for question links, then Down Arrow to read. Try NVDA+Alt+M on the expression where supported and Escape to leave interaction.
- Confirm four questions and seven expressions. Check that the fraction numerator includes the subtraction, the denominator is x minus 3, the root covers 3, the integral runs from 0 to 2 and the sum from k equals 1 to 5. Listen for skipped or duplicated content. Repeat with a French source and French voice. If a reading is ambiguous, correct the handout or provide an alternative agreed with the learner before relying on it.

## License

Original code, examples and documentation are MIT licensed under LICENSE. The unmodified dist/katex.min.js from [KaTeX 0.19.8](https://www.npmjs.com/package/katex/v/0.19.8) is bundled under MIT, copyright Khan Academy and other contributors. Preserve vendor/LICENSE-KaTeX.txt. Playwright and Chromium are external test tools and are excluded from this distribution.
