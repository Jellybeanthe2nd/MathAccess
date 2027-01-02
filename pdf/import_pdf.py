"""Recover a teacher draft from a short student PDF. Never compile generated TeX."""
import argparse
import re
from pathlib import Path
from statistics import median
from unicodedata import normalize

from pdfmath.extraction.pdfminer_backend import extract_pages
from pdfmath.fonts.mathparams import Style
from pdfmath.fonts.tfm import load_tfm
from pdfmath.geometry.bbox import BBox
from pdfmath.latex.serializer import to_latex
from pdfmath.parse.driver import parse_region

QUESTION = re.compile(r'^(?:Problem|Question|Exercise|Exercice)?(\d+)[.)]')
PART = re.compile(r'^\(([a-z])\)')
KEY = re.compile(r'solution|answerkey|correctanswer|corrig[eé]|r[eé]ponse', re.I)


def char(g):
    return normalize("NFKC", g.unicode_from_pdf or "?")


def math_font(g):
    return g.font_name.split("+")[-1].startswith(("CMMI", "CMSY", "CMEX"))


def rows(page):
    # Group by optical centre so radicals and their contents stay together.
    # The gaps between scripts in a display can approach a full body em.
    em = median(g.size for g in page.glyphs)
    lines = []
    for g in sorted(page.glyphs, key=lambda g: -g.bbox.cy):
        if not lines or lines[-1][-1].bbox.cy - g.bbox.cy > 1.08 * em:
            lines.append([])
        lines[-1].append(g)
    for line in lines:
        yield sorted(line, key=lambda g: g.x)


def text(gs):
    return "".join(map(char, gs))


def equation(page, gs, display, flags, number):
    box = BBox(min(g.x for g in gs) - .2, min(g.bbox.cy for g in gs) - 3,
               max(g.x + g.pdf_width for g in gs) + .2, max(g.bbox.cy for g in gs) + 0.8 * max(g.size for g in gs))
    src, tree, _ = parse_region(page, box, Style.DISPLAY if display else Style.TEXT)
    if {g.id for g in src.glyphs} != {g.id for g in gs}:
        raise ValueError("Overlapping maths regions. Use the original LaTeX.")
    serialized = to_latex(tree)
    if serialized.unreproducible:
        raise ValueError("Incomplete formula. Use the original LaTeX.")
    tex = serialized.latex.replace(r'\sum\limits', r'\sum').replace(r'\intop\nolimits', r'\int')
    tex = re.sub(r"\\mskip (?:2\.99[0-9]|3\.00[0-9])mu", r"\\,", tex).replace(r'\mathrm{det}', r'\det')
    tex = tex.replace(r'\left( \begin{matrix}', r'\begin{pmatrix}').replace(
        r'\end{matrix} \right)', r'\end{pmatrix}')
    if not tex or re.search(r'[%$#\n]|\\(?:input|write|def|include|catcode|endinput|special)\b', tex):
        raise ValueError("Unrecognised mathematical content.")
    if tree.structural_confidence() < .9:
        flags.append(number)
    return r'\[' + tex + r'\]' if display else '$' + tex + '$'


def render(page, gs, flags, count):
    if not gs:
        return "", count
    # Treat ordinary words as barriers. Keep roman digits and operators in maths.
    raw = ''.join('~' if math_font(g) or len(char(g)) != 1 else char(g) for g in gs)
    words = list(re.finditer(r'[A-Za-z]{2,}', raw))
    prose = [m for m in words if m.group() not in ('det', 'sin', 'cos', 'tan', 'log', 'lim')]
    if not prose and any(map(math_font, gs)):
        return equation(page, gs, True, flags, count + 1), count + 1
    mask = [False] * len(gs)
    for match in prose:
        mask[match.start():match.end()] = [True] * len(match.group())
    parts = []
    start = 0
    for i in range(len(gs)):
        if mask[i]:
            continue
        if i and not mask[i-1]:
            continue
        end = i + 1
        while end < len(gs) and not mask[end]:
            end += 1
        if not any(map(math_font, gs[i:end])):
            continue
        while i < end and char(gs[i]) in ',:; ':
            i += 1
        while end > i and char(gs[end-1]) in ',.;: ':
            end -= 1
        if i == end:
            raise ValueError("Unclear inline expression.")
        parts.append((i, end))
    out = ''
    for a, b in parts + [(len(gs), len(gs))]:
        for j in range(start, a):
            g = gs[j]
            if j and g.x - gs[j-1].x - gs[j-1].pdf_width > .16*g.size:
                out += ' '
            c = char(g)
            if any(ch in c for ch in '\\{}%$#^_~') or not c.isprintable():
                raise ValueError("Unsupported text in PDF.")
            out += c
        if a != b:
            count += 1
            out += ' ' + equation(page, gs[a:b], False, flags, count)
        start = b
    return out.strip(), count


def draft(path):
    if path.stat().st_size > 5_000_000:
        raise ValueError("Limit is 5 MB.")
    if not load_tfm('cmr10'):
        raise ValueError("Install TeX Live or MacTeX with Computer Modern metrics.")
    lines = [r'\begin{questions}']
    n = part = count = 0
    flags = []
    for index, page in enumerate(extract_pages(str(path)), 1):
        if index > 5 or not page.glyphs or len(page.glyphs) > 8000 or page.warnings:
            raise ValueError("Use 1–5 short pages of selectable pdfLaTeX text.")
        if KEY.search(text(page.glyphs).replace(' ','')):
            raise ValueError("Possible solutions detected. Use a student-only PDF.")
        if any(not re.fullmatch(r'CM[A-Z]+\d+', g.font_name.split('+')[-1]) for g in page.glyphs):
            raise ValueError("Only Computer Modern fonts are supported.")
        started = False
        for gs in rows(page):
            raw = text(gs)
            if KEY.search(raw):
                raise ValueError("Possible solutions detected. Use a student-only PDF.")
            if gs[0].y < .1*page.height and raw.isdigit():
                continue
            q, label = QUESTION.match(raw), PART.match(raw)
            if q and not math_font(gs[0]):
                if int(q[1]) != n+1:
                    raise ValueError("Question numbers must start at 1 and be consecutive.")
                if part:
                    lines.append(r'\end{parts}')
                n, part, started = n+1, 0, True
                lines.append(r'\question')
                gs = gs[q.end():]
            elif not started:
                continue
            elif label:
                if ord(label[1])-96 != part+1:
                    raise ValueError("Check part numbering.")
                if not part:
                    lines.append(r'\begin{parts}')
                part += 1
                lines.append(r'\part')
                gs = gs[label.end():]
            result, count = render(page, gs, flags, count)
            if result:
                lines.append(result)
        if not started:
            raise ValueError("Each page must start a numbered question. Try the original LaTeX.")
    if not n or not count:
        raise ValueError("No numbered maths questions found.")
    if part:
        lines.append(r'\end{parts}')
    lines.append(r'\end{questions}')
    review = ', '.join(map(str,flags)) or 'none flagged'
    return f'% MathAccess PDF draft | Questions {n} | Expressions {count} | Check especially: {review}\n' + '\n'.join(lines) + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--student-only", action="store_true", required=True,
                        help="I checked that the PDF contains no answers or private material.")
    args = parser.parse_args()
    try:
        output = draft(args.pdf)
        target = args.pdf.with_suffix('.review.txt')
        with target.open('x', encoding='utf-8') as f:
            f.write(output)
    except FileExistsError:
        parser.error("Review file already exists. Move it before trying again.")
    except (ValueError, OSError) as e:
        parser.error(str(e))
    except Exception:
        parser.error("Could not decode this PDF. Use the original LaTeX.")
    print(output.splitlines()[0])
    print(f"Open {target} in MathAccess. Check every question against the PDF before sharing.")


if __name__ == '__main__':
    main()
