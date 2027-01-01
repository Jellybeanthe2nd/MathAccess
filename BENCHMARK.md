# What happens to one student exam?

[exam.tex](exam.tex) is synthetic. Its reference PDF produced with [exam.cls 2.704](https://ctan.org/pkg/exam) hides the solution. With the answer switch reversed, the control PDF contains the sentinel SECRETORCHID. The student should receive two questions, three choices, two parts and marks of 7, 4 and 9. The expressions require a fraction, a square root and two powers.

| Conversion | Result for this file |
| --- | --- |
| Pandoc 3.9, HTML5 with MathML | Included the solution, flattened choices and omitted the two parts. Only the fraction survived. |
| LaTeXML 0.8.8, HTML5 defaults | Included the solution and reported seven errors, including undefined exam commands. Produced all three MathML expressions. |
| LaTeXML with the [Purdue guide's workaround](https://www.purdue.edu/innovativelearning/tools-resources/accessibility/digital-instructional-materials-accessibility-checklist/digital-math/) | Produced nested lists and maths. Included the solution and lost all marks despite reporting success. |
| TeX4ht via make4ht 0.4c and 0.4e, HTML5 with mathml | Hid the solution and retained the maths. Choices were text in a paragraph. Four points appeared beside part b instead of a. Nine points disappeared. |
| MathAccess | The downloaded file excluded the sentinel. Three MathML expressions, two question links, part headings with correct marks and three ordered-list choices were present. |

Run python test.py first to exercise the editor. Run python compare.py to inspect the included export and repeat the default conversions with installed binaries. It reports missing tools, prints text and counts tags. You can select tools individually, for example python compare.py pandoc. The script creates a temporary directory for each converter and takes only the fixed fixture. Review warnings and output even on exit code zero. The LaTeXML test installation also reported missing bindings, including exam.cls. Results apply only to these configurations.

The Purdue check was separate. No external Perl binding is included or fetched. To reproduce it, independently review [the binding](https://www.math.purdue.edu/~arshak/test/latexml/exam.cls.ltxml) before placing it beside a copy of exam.tex in an isolated directory and running latexmlc --format=html5 --dest=exam.html exam.tex. Bindings are executable code. Check for SECRETORCHID anywhere in the output and inspect each mark.

These are document checks on one fixture. They do not establish screen-reader compatibility, a general converter ranking or suitability for high-stakes assessments.
