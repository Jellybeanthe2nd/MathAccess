# MathAccess

Turn a small LaTeX exam or problem set into a single HTML student copy with structured maths, question links, part headings and lettered choices. Runs locally in a browser with JavaScript. Choose interactive MathJax or script-free MathML. Neither export needs a server, account, TeX installation, network or AI service.

## Start in a browser

1. Download and extract the [release ZIP](https://github.com/Jellybeanthe2nd/MathAccess/releases/latest). No installation is required. Open **index.html** with its neighbouring files intact. Choose **Load exam** or **Load problem set** to try the two synthetic examples. To read a script-free example directly, open **exam.html** or **sample.html**.
2. Paste source or open a UTF-8 file. For a small project, select main.tex and its companion files together. The editor shows one combined source. Save the originals separately. Reloading discards changes.
3. Select English or French for generated labels and document language. The editor is English. Supply the prose in your chosen language.
4. After editing, Tab from the source to **Update preview** and press Enter. Check the count of removed solutions and expressions. Resolve any line errors. Numbers refer to the combined source. Compare marks, choices, formulas and order with the original.
5. Choose the format and select **Download student HTML**. Open worksheet.html in the student's browser and review the whole copy before sharing **only that file**. Keep the editor and source private.

## Read and explore

**MathJax** is the default. The single HTML file includes its own JavaScript, SVG maths renderer and English and French speech rules. Expect about 3.5 MB per sheet. Open it in a browser outside mail or LMS previews. Your screen reader provides the voice. The classroom preview in the editor uses native MathML, so check speech in the download.

1. Use the question links or your screen reader’s list of headings.
2. Press Tab (Option + Tab in Safari) to focus a formula.
3. Press Enter, then Down to go inside it. For a fraction, listen for the numerator and use Right for the denominator. Up returns to the parent. Escape leaves exploration.
4. Use H on a focused expression for MathJax help. If the screen reader intercepts arrows, use its pass-through command.

**MathML** produces a much smaller file for platforms that restrict scripts. It relies on the browser and screen reader for maths support. Both formats include native MathML before enhancement. The content policy permits only the fixed bundled script in the interactive file and blocks network loads. MathJax may save local menu preferences. Additional languages, optional online extensions and dynamically downloaded glyphs are not included. If an unusual symbol fails, try native MathML and review the result.

Students can use the numbered links or heading navigation, zoom the page, and focus a displayed equation to scroll horizontally. Keep inline maths short. Browser fonts, assistive technology and language support affect reading and navigation. Validate with the intended reader.

## How answers are handled

Use the exact conventions in [exam.tex](exam.tex). The editor removes whole supported solution blocks before preparing the title, body or MathML. It treats both choice commands identically. It does not copy source annotations, filenames, a correctness field or solution counts into the export. Student mode is the only mode. Answer-key switches, unmatched boundaries and unsupported commands outside solutions block download. Edits invalidate the last export.

**This is not a redaction service.** Plain text, titles, question prompts, visible clues and choice wording are student-facing. It cannot tell whether those reveal an answer. Check the downloaded file yourself before distributing an assessment. Use trusted source. The app has no analytics or server calls. Your browser may retain form state or downloads.

## Importing existing worksheets

Upload a UTF-8 source file or paste its contents. Check the preview, question counts and removal notices before sharing. The editor keeps the original source visible. Conversion notices stay in the editor.

- Try [the three-problem example](tests/gemini.tex) or [its chat-escaped version](tests/gemini-paste.txt). Expect three questions, two lettered parts, five expressions and two removed solutions. This is a converter fixture, including a redundant solution definition with amsthm. Compiling the original in a TeX editor may give an environment conflict.
- The importer recognizes chat escaping only when the class line and every nonempty line before the final document end have an extra trailing backslash. It repairs common copied display delimiters, indentation entities, sum subscripts, alphabetic labels, thin spaces and matrix row breaks. Check these in the preview.
- Use standalone problem, exercise or question environments. A simple newtheorem declaration is optional. Inside each problem, one enumerate list with plain items or the option `[label=(\alph*)]` becomes lettered parts. Check references after renumbering.
- Recognized package names are geometry, amsmath, amssymb, amsthm, mathtools, enumitem, fancyhdr, xcolor, hyperref, amsfonts and graphicx. Packages are never executed. Only basic geometry options are accepted. Common paper sizes, sidedness, simple author/date fields, page styles and running heads are ignored. Move important instructions into the body.
- A bold title and simple number-set definitions such as `\newcommand{\R}{\mathbb{R}}` work. Arguments, arbitrary macro expansion and conditional solution toggles are unsupported. Only the example’s simple solution formatting wrapper is recognized.
- Use det, gcd, displaystyle and mathbb with a backslash. Inside maths use matrix, pmatrix, bmatrix or vmatrix with equal-length rows and no nesting. A two-entry column is blocked because speech may confuse it with a binomial. Use square vmatrix for determinants. Check matrix entries in the exported file.

## Accepted subset

- Use ordinary prose, blank lines between paragraphs and standalone plain headings with \title{...}, \section{...} or \subsection{...}. A fragment works. For full documents use \documentclass{exam} or \documentclass{article} and matching document boundaries. Additional class options include addpoints and 10pt, 11pt or 12pt. A standalone \usepackage{amsmath}, \addpoints, \noprintanswers or \maketitle is accepted without loading packages. Percent starts a comment. Escape literal percent and dollar signs in prose.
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

Set CHROMIUM to a local Chromium executable to use an existing browser. The v1 browser suite ran with Chrome on macOS in offline mode. It checks English and French speech text, keyboard exploration and both export modes. It opens index.html, checks both examples, keyboard actions, malformed input, injection attempts, multi-file import and downloaded HTML. Changing hidden solution content and removing the correct-choice marker must produce identical bytes. EXPORT_SAMPLE=1 regenerates the example HTML files. Keep the source examples synchronized with editor.js. Use only synthetic cases in bug reports.

### Rebuild the bundled script (maintainers only)

The repository includes vendor/offline.js. With Node.js 22+, npm and Python 3, run the following to regenerate it from the pinned packages.

    npm ci --ignore-scripts
    npm run build
    git diff --exit-code -- vendor/

The build embeds the speech worker and its rule maps in MathJax’s MathML-to-SVG component, then computes a script hash for each language. No user data is inserted into JavaScript. Review the adapter when upgrading MathJax. Run the browser suite again after any change.

### Reading a whole question

With a screen reader in the downloaded MathJax worksheet, click the text inside the question box or Tab to **Read prompt** (Option + Tab in Safari). The button label includes the prompt, maths and any parts or choices. Press Enter to request a repeat. Click a formula or Tab onward to explore it independently. Text remains selectable. Formula-only items keep their own maths controls. The native MathML preview and script-free export use the reader’s standard controls.

Safari with VoiceOver read the first English problem through the displayed sum in one pass after a text click. Screen reader verbosity and focus changes can affect announcements. Replay depends on live region support.

### Speech in interactive exports

From 1.0.1, MathJax uses ClearSpeak to announce the ends of roots and fractions and read binomial coefficients as combinations. For example, $\sqrt{x}+1$ ends with “end root plus one” and $\sqrt{x+1}$ ends with “plus one end root”. Re-export existing worksheets to get the new rules. The native MathML option uses the reader’s own speech settings.

The current build also speaks parentheses, absolute value boundaries, capital letters and vector arrows. Local adjustments to the bundled Speech Rule Engine rules mark subscripts, binomials and French exponent boundaries. These changes add words to simple expressions.

The [speech test set](speech-pairs.txt) contains 73 comparisons, with one pair per line separated by a semicolon. The offline browser suite compares all 142 distinct expressions in each language, ignoring capitalization. It allows equivalent division symbols to sound alike. Distinct labels can still sound similar or convey an incorrect meaning. In particular, check the scope of accents over multiple symbols and use explicit grouping for sums and products.

The offline browser tests check generated text and keyboard focus labels in English and French. Try both roots and $\binom{5}{2}$ with your screen reader. Listen for “5 choose 2” or “2 parmi 5”. Exploring inside the binomial may still announce parentheses and rows. Implicit multiplication can still sound like adjacent terms.

### Verification and remaining manual checks

Test both editor and downloaded file. Record browser, OS, screen reader, voices, fonts and any maths add-on versions with the results. In 1.0.1, a Safari VoiceOver spot check of the downloaded English worksheet confirmed both root boundaries and “five choose two” on keyboard focus. VoiceOver sometimes repeated the start of the phrase. In version 1.0.0 on macOS and Safari 27.0.1, VoiceOver read the downloaded English exam as “six thirds”, “the square root of 25” and “x squared x cubed”. Exploration announced numerator 6 and denominator 3. Some speech repeated and multiplication was implicit. This spot check covers only these examples. French speech audio, NVDA, braille, Firefox and learner trials are unverified.

- With keyboard only, Tab and Shift+Tab through controls and preview. Check visible focus and no traps. Remove a closing delimiter and update. Confirm the error is announced and download disabled. Repair it and check status feedback. Test zoom at 200% and 400%, high contrast, clipping and scrolling.
- On macOS open the download in Safari and toggle VoiceOver with Command-F5. Use Control-Option-U to review headings and links. Jump to question 3, then move through the expression with Control-Option-Right. Try Control-Option-Shift-Down to interact where supported.
- On Windows use NVDA in browse mode with Firefox or Chrome. Check math support for the installed version and any required provider such as MathCAT. Use H and Shift+H for headings, Tab and Enter for question links, then Down Arrow to read. Try NVDA+Alt+M on the expression where supported and Escape to leave interaction.
- Confirm four questions and seven expressions. Check that the fraction numerator includes the subtraction, the denominator is x minus 3, the root covers 3, the integral runs from 0 to 2 and the sum from k equals 1 to 5. Listen for skipped or duplicated content. Repeat with a French source and French voice. If a reading is ambiguous, correct the handout or provide an alternative agreed with the learner before relying on it.

## Contributing

Report conversion problems with the smallest synthetic input, expected reading, observed output, browser and assistive technology versions. Never include private exams, answer keys or student data. Include a regression test with parser or export changes.

## Development credits

Jellybeanthe2nd directs MathAccess. OpenAI Codex helped write the code, documentation and tests. MathAccess runs offline without an AI model or API.

## License

Original code, examples and documentation are MIT licensed under LICENSE. The unmodified dist/katex.min.js from [KaTeX 0.19.8](https://www.npmjs.com/package/katex/v/0.19.8) is bundled under MIT, copyright Khan Academy and other contributors. Preserve vendor/LICENSE-KaTeX.txt. Playwright and Chromium are external test tools and are excluded from this distribution.

The interactive export includes [MathJax](https://github.com/mathjax/MathJax) 4.1.3 and Speech Rule Engine, with offline loading modifications. See [third-party notices](vendor/THIRD-PARTY.txt) for the Apache 2.0 license, credits and other licenses. These notices also travel inside each interactive file.
