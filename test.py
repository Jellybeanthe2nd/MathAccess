"""Exercise the same local files a teacher and student open."""
from pathlib import Path
from tempfile import TemporaryDirectory
import os
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parent
with sync_playwright() as pw, TemporaryDirectory() as tmp:
    browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
    page = browser.new_page(offline=True)
    page.on("console",lambda m:errors.append(m.text[:200]) if m.type=="error" else None)
    page.set_default_timeout(9000)
    requests, errors = [], []
    page.on("request", lambda r: requests.append(r.url))
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto((root / "index.html").as_uri())
    source = page.locator("#source")
    save = page.locator("#save")
    frame = page.frame_locator("iframe")
    print(page.locator("#status").inner_text(),page.locator("#error").inner_text(),errors)
    assert source.input_value() == (root/"sample.tex").read_text()
    frame.locator("math").first.wait_for()
    assert frame.locator("math").count()==7
    assert frame.locator("mfrac,msqrt,msup").count()>=5
    for bad in ["\\begin{enumerate}\n\\item\n\\end{enumerate}","", "$x",r"$\href{javascript:alert(1)}{x}$",r"\input{private}",
                r"\item orphan",r"$\frac{1}$","\\begin{enumerate}\n\\item a",r"$\def\x{x}$"]:
        source.fill(bad)
        assert save.is_disabled()
        page.click("#update")
        assert page.inner_text("#error") and save.is_disabled(),bad
    source.fill("\\title{</title><script>bad()</script>}\n<img src=x> % hidden\n\nA \\(a<b\\)\n$$x^2$$")
    source.press("Tab")
    assert page.locator("#update").evaluate("b=>b===document.activeElement")
    page.keyboard.press("Enter")
    frame.locator("h1").wait_for()
    assert frame.locator("script,img").count()==0
    assert frame.locator("p").count()==2
    assert "hidden" not in frame.locator("body").inner_text()
    assert frame.locator("math").count()==2
    page.select_option("#language","fr")
    assert 'lang="fr"' in page.locator("iframe").get_attribute("srcdoc")
    page.on("dialog",lambda d:d.accept())
    # The same synthetic exam that produced a visible key in other converters.
    exam = (root/"exam.tex").read_text()
    page.click("#exam")
    assert source.input_value()==exam
    assert "Solution blocks removed 1" in page.inner_text("#status")
    expected = page.locator("iframe").get_attribute("srcdoc")
    if not os.getenv("EXPORT_SAMPLE"):
        assert expected==(root/"exam.html").read_text()
    assert expected and "SECRETORCHID" not in expected
    assert "CorrectChoice" not in expected and "second option" not in expected
    assert "solution" not in expected.lower()
    def enhanced(name, count, lang):
        with page.expect_download() as dl:
            save.press("Enter")
        target=Path(tmp)/name
        dl.value.save_as(target)
        data=target.read_text()
        assert data.count("<script>")==1 and "SECRETORCHID" not in data
        assert "CorrectChoice" not in data and "second option" not in data
        assert "SENTINEL" not in data
        viewer=browser.new_page(offline=True)
        viewer.on("pageerror", lambda error: errors.append(str(error)))
        viewer.on("request", lambda request: requests.append(request.url))
        viewer.on("console", lambda m: errors.append(m.text[:220]) if m.type=="error" else None)
        viewer.goto(target.as_uri())
        formula=viewer.locator('mjx-container[data-semantic-locale="'+lang+'"]')
        formula.nth(count-1).wait_for(timeout=9000)
        phrases=formula.evaluate_all("nodes=>nodes.map(n=>n.getAttribute('data-semantic-speech-none'))")
        print(lang, phrases if count < 20 else f"{count} expressions")
        assert all(phrases) and len(phrases)==count
        assert "empty" not in " ".join(phrases)
        if lang=="fr" and not name.startswith(("pairs-", "gemini-")):
            assert "racine" in phrases[1]
        if name=="sets.html":
            assert "real numbers" in phrases[3] and "integers" in phrases[5]
            assert "matrix" in phrases[8] and "determinant" in phrases[9]
        if name.startswith("gemini-"):
            buttons=viewer.locator(".prompt button")
            buttons.nth(2).wait_for()
            assert buttons.count()==3
            first=buttons.first
            prefix="Read prompt" if lang=="en" else "Lire l’énoncé"
            text=f"Show that for every integer {phrases[0]}, {phrases[1]}"
            assert first.get_attribute("aria-label")==prefix+". "+text
            assert phrases[3] in buttons.last.get_attribute("aria-label")
            assert phrases[4] in buttons.last.get_attribute("aria-label")
            viewer.locator(".prompt p").first.click(position={"x":8,"y":12})
            assert first.evaluate("b=>b===document.activeElement")
            viewer.keyboard.press("Enter")
            viewer.wait_for_function("s=>document.querySelector('.announce').textContent===s",arg=text)
            viewer.keyboard.press("Tab")
            assert viewer.evaluate("document.activeElement.closest('mjx-container') !== null")
            viewer.locator("mjx-container").first.click()
            assert not first.evaluate("b=>b===document.activeElement")
            assert phrases[-1]=={
                "en":"the determinant of the 2 by 2 matrix Row 1: 3 1 Row 2: 2 4",
                "fr":"déterminant de la matrice de dimension 2 par 2 Rangée 1: 3 1 Rangée 2: 2 4",
            }[lang]
            assert "root" in phrases[2] or "racine" in phrases[2]
        if name.startswith("pairs-"):
            spoken = dict(zip(expressions, phrases))
            # Compare every expression, including across the original pair boundaries.
            by_label = {}
            for expr, label in spoken.items():
                by_label.setdefault(label.casefold(), set()).add(expr)
            duplicates = [group for group in by_label.values() if len(group) > 1]
            assert all(group == {r"a\div b", "a/b"} for group in duplicates), (lang, duplicates)
            for expr, en, fr in [
                ("x_i+1", "end subscript plus 1", "fin indice plus 1"),
                ("|x|+1", "end absolute value plus 1", "fin de valeur absolue plus 1"),
                (r"\cos(x)y", "close paren y", "parenthèse droite y"),
                (r"\vec{x}+y", "vector arrow", "flèche de vecteur"),
                (r"\Delta", "cap Delta", "Delta majuscule"),
                ("x^n+1", "power plus 1", "fin exposant plus 1"),
                (r"\binom{n}{k}+1", "end binomial plus 1", "fin du coefficient binomial plus 1"),
            ]:
                assert (en if lang == "en" else fr) in spoken[expr], (lang, expr, spoken[expr])
        if name.startswith("scope-"):
            root_word, end, choose, variable, fraction = {
                "en": ("the square root of", "end root", "binomial 5 choose 2 end binomial", "binomial n choose k end binomial",
                       "the fraction with numerator 1 and denominator x"),
                "fr": ("la racine carrée de", "fin racine", "coefficient binomial 2 parmi 5 fin du coefficient binomial", "coefficient binomial k parmi n fin du coefficient binomial",
                       "fraction avec numérateur 1 et dénominateur x"),
            }[lang]
            finish = "end fraction" if lang=="en" else "fin fraction"
            assert phrases == [
                f"{root_word} x {end} plus 1", f"{root_word} x plus 1 {end}",
                choose, variable, f"{root_word} {root_word} x {end} plus 1 {end}",
                f"{fraction} {finish} plus 1", f"{fraction} plus 1 {finish}",
            ]
            for i, phrase in enumerate(phrases):
                viewer.locator("nav a").nth(i).click()
                viewer.keyboard.press("Tab")
                label = viewer.evaluate("document.activeElement.getAttribute('aria-label')")
                assert label and label.startswith(phrase + ","), label
        if name=="exam-explore.html":
            assert phrases==["the fraction with numerator 6 and denominator 3 end fraction","the square root of 25 end root","x squared x cubed"]
            viewer.locator("nav a").first.click()
            viewer.keyboard.press("Tab")
            assert "Choice A. One" in viewer.evaluate("document.activeElement.getAttribute('aria-label')")
            viewer.keyboard.press("Tab")
            assert viewer.evaluate("document.activeElement.closest('mjx-container') !== null")
            viewer.keyboard.press("Enter")
            viewer.keyboard.press("ArrowDown")
            assert "Numerator 6" in viewer.locator("main").aria_snapshot()
            viewer.keyboard.press("ArrowRight")
            assert "Denominator 3" in viewer.locator("main").aria_snapshot()
            viewer.keyboard.press("Escape")
            viewer.set_viewport_size({"width":320,"height":640})
            assert viewer.evaluate("document.documentElement.scrollWidth<=320")
        viewer.close()
        return data

    first=enhanced("exam-explore.html",3,"en")
    if os.getenv("EXAM_OUTPUT"):
        Path(os.environ["EXAM_OUTPUT"]).write_text(first)
    page.select_option("#language","fr")
    enhanced("exam-fr.html",3,"fr")
    page.select_option("#language","en")
    # Changing the entire key, including a title and maths, must be invisible.
    changed=exam.replace(r"\CorrectChoice",r"\choice").replace("SECRETORCHID.",
        "\\title{SENTINEL}\n$999$\n<script>throw Error()</script>")
    source.fill(changed)
    page.click("#update")
    assert page.locator("iframe").get_attribute("srcdoc")==expected
    assert enhanced("changed.html",3,"en")==first
    scope = [r"\sqrt{x}+1", r"\sqrt{x+1}", r"\binom{5}{2}", r"\binom{n}{k}",
             r"\sqrt{\sqrt{x}+1}", r"\frac{1}{x}+1", r"\frac{1}{x+1}"]
    source.fill("\\begin{questions}\n" + "\n".join(
        "\\question $" + expr + "$" for expr in scope) + "\n\\end{questions}")
    page.click("#update")
    for lang in ("en", "fr"):
        page.select_option("#language", lang)
        enhanced(f"scope-{lang}.html", len(scope), lang)
    page.select_option("#language","en")
    pairs = [line.split(";") for line in (root/"speech-pairs.txt").read_text().splitlines()]
    expressions = list(dict.fromkeys(expr for pair in pairs for expr in pair))
    source.fill("\\begin{questions}\n" + "\n".join(
        "\\question $" + expr + "$" for expr in expressions) + "\n\\end{questions}")
    page.click("#update")
    for lang in ("en", "fr"):
        page.select_option("#language", lang)
        enhanced(f"pairs-{lang}.html", len(expressions), lang)
    page.select_option("#language","en")
    for bad in [exam.replace(r"\part[9]",r"\part [9]"),
                exam.replace("noprintanswers","printanswers"),
                exam.replace("{exam}","[answers]{exam}"),
                exam.replace(r"\end{solution}",""),
                exam.replace(r"\begin{solution}",""),
                exam.replace("solution","solutionorlines"),
                exam.replace("SECRETORCHID",r"\begin{solution}"),
                exam.replace(r"\part[9]",r"\part[3.5]"),
                exam.replace(r"\end{choices}",""),
                exam.replace(r"\begin{solution}",r"\begin{solution} text"),
                exam.replace("One",r"\ifprintanswers One\fi"),
                exam.replace("One",r"\input{secret}")]:
        source.fill(bad)
        page.click("#update")
        assert page.inner_text("#error") and save.is_disabled(),bad
        assert not page.locator("iframe").get_attribute("srcdoc")
    def upload(name, text):
        return {"name":name, "mimeType":"text/plain", "buffer":text.encode()}
    # Both the text as copied from chat and the underlying TeX document.
    gemini=(root/"tests/gemini.tex").read_text()
    pasted=(root/"tests/gemini-paste.txt").read_text()
    source.fill(pasted)
    page.click("#update")
    assert not page.inner_text("#error"),page.inner_text("#error")
    status=page.inner_text("#status")
    assert "chat escaping" in status and "Solution blocks removed 2" in status
    native=page.locator("iframe").get_attribute("srcdoc")
    assert "Problem Set 1" in native and "Your Name" not in native
    assert all(t not in native for t in ["Pairing", "coprime", "contradicting", "the base case"])
    student_copy=enhanced("gemini-paste.html",5,"en")
    for filename in ("gemini.tex","gemini-paste.txt"):
        page.set_input_files("#file",root/"tests"/filename)
        page.wait_for_function("document.querySelector('#save').disabled===false || document.querySelector('#error').textContent")
        assert not page.inner_text("#error"), page.inner_text("#error")
        assert page.locator("iframe").get_attribute("srcdoc")==native
        assert enhanced("gemini-"+filename+".html",5,"en")==student_copy
    page.select_option("#language","fr")
    enhanced("gemini-fr.html",5,"fr")
    page.select_option("#language","en")
    import re
    changed=re.sub(r"(?s)(\\begin\{solution\}).*?(\\end\{solution\})",r"\1\nSENTINEL\n\2",gemini)
    source.fill(changed)
    page.click("#update")
    assert enhanced("gemini-key.html",5,"en")==student_copy
    page.select_option("#format","native")
    with page.expect_download() as dl:
        save.press("Enter")
    path=Path(tmp)/"gemini-native.html"
    dl.value.save_as(path)
    assert path.read_text()==native
    viewer=browser.new_page(offline=True)
    viewer.goto(path.as_uri())
    assert viewer.locator("h2").all_inner_texts()==["Question 1","Question 2","Question 3"]
    assert viewer.locator("h3").all_inner_texts()==["Part a","Part b"]
    assert viewer.locator("mtr").count()==2
    assert viewer.locator("mtd").all_text_contents()==["3","1","2","4"]
    assert viewer.locator("math").count()==5
    viewer.close()
    page.select_option("#format","explore")
    variant=gemini.replace("problem}", "exercise}").replace(
        r"$\sqrt{2}$",r"$\sqrt{2}$ and $x\in\R$, $\N$, $\Z$, $\Q$, $\C$, $\begin{bmatrix}1&2\\3&4\end{bmatrix}$, $\begin{vmatrix}1&2\\3&4\end{vmatrix}$")
    source.fill(variant)
    page.click("#update")
    assert not page.inner_text("#error"),page.inner_text("#error")
    enhanced("sets.html",12,"en")
    for bad in [
        gemini.replace(r"\end{solution}","",1),
        gemini.replace(r"% \showsolutionstrue",r"\showsolutionstrue"),
        gemini.replace(r"\mathbb{R}",r"\input{key}"),
        gemini.replace(r"\newenvironment{solution}",r"\newenvironment{answer}"),
        gemini.replace("3 & 1","3"),
        gemini.replace(r"3 & 1 \\ 2 & 4",r"3 \\ 2"),
        gemini.replace(r"\end{problem}",r"\end{exercise}",1),
        gemini.replace("hyperref","unknownpackage"),
        pasted.replace(r"\end{solution}",r"\end{solution} key",1),
    ]:
        source.fill(bad)
        page.click("#update")
        assert save.is_disabled() and "Line " in page.inner_text("#error")
        assert not page.locator("iframe").get_attribute("srcdoc")
    main=upload("main.tex",r"\input{quiz}")
    for files in [[main, upload("misc.tex","missing")],
                  [main,upload("quiz.tex",r"\input{main}")],
                  [main,upload("quiz.tex",exam),upload("unused.tex","oops")]]:
        page.set_input_files("#file",files)
        page.get_by_text("Import failed. Previous source retained.",exact=True).wait_for()
        assert save.is_disabled()
    page.set_input_files("#file",[upload("quiz.tex",exam),main])
    page.select_option("#format","native")
    with page.expect_download() as dl:
        save.press("Enter")
    student=Path(tmp)/"student.html"
    dl.value.save_as(student)
    assert student.read_text()==expected
    if os.getenv("EXPORT_SAMPLE"):
        (root/"exam.html").write_bytes(student.read_bytes())
    page.goto(student.as_uri())
    assert page.locator("h2").all_inner_texts()==["Question 1 (7 points)","Question 2"]
    assert page.locator("h3").all_inner_texts()==["Part a (4 points)","Part b (9 points)"]
    assert page.locator('ol[type="A"] > li').all_inner_texts()==["One","Two","Three"]
    assert page.locator("math").count()==3
    assert [page.locator(t).count() for t in ("mfrac","msqrt","msup")]==[1,1,2]
    assert page.locator("nav a").count()==2
    assert page.locator("script,annotation,meta[name=author],style ~ link").count()==0
    page.goto((root/"index.html").as_uri())
    page.click("#sample")
    source.fill("New")
    page.set_input_files("#file", root/"sample.tex")
    page.get_by_text("Preview ready",exact=False).wait_for()
    enhanced("worksheet-explore.html",7,"en")
    page.select_option("#format","native")
    with page.expect_download() as download:
        save.press("Enter")
    path=Path(tmp)/"worksheet.html"
    download.value.save_as(path)
    assert path.read_text()==page.locator("iframe").get_attribute("srcdoc")
    if os.getenv("EXPORT_SAMPLE"):
        (root/"sample.html").write_bytes(path.read_bytes())
    page.goto(path.as_uri())
    assert path.read_text()==(root/"sample.html").read_text()
    assert page.locator("main h1").count()==1
    assert page.locator("nav a").count()==4
    assert page.locator("h3").all_inner_texts()==["Question "+str(i) for i in range(1,5)]
    assert not page.locator("script,annotation,[aria-hidden]").count()
    assert page.locator("math[display=block]").count()==3
    assert "∑" in page.inner_text("body") and "∫" in page.inner_text("body")
    page.keyboard.press("Tab")
    page.keyboard.press("Enter")
    assert page.evaluate("document.activeElement.id")=="q1"
    page.set_viewport_size({"width":320,"height":640})
    assert page.evaluate("document.documentElement.scrollWidth<=320")
    assert not errors and not any(r.startswith("http") for r in requests), (errors,requests)
    browser.close()
    print("Offline browser tests passed")
