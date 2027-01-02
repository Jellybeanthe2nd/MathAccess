"""Run with Playwright installed and PDF_PYTHON pointing to the pdfmath venv."""
import os
import subprocess
import tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
source = (root/'tests/gemini.tex').read_text()
import re
student = re.sub(r'\\begin\{solution\}.*?\\end\{solution\}', '', source, flags=re.S)
cli = [os.environ.get('PDF_PYTHON','python3'), str(root/'pdf/import_pdf.py'), '--student-only']

with tempfile.TemporaryDirectory() as folder, sync_playwright() as pw:
    tmp = Path(folder)
    browser = pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
    page = browser.new_page(offline=True)
    page.set_default_timeout(6000)

    def export(file, name):
        page.goto((root/'index.html').as_uri())
        page.set_input_files('#file',file)
        page.locator("#status").filter(has_text="Expressions 5").wait_for()
        print(page.inner_text('#status'),page.inner_text('#error'),flush=True)
        frame = page.frame_locator('iframe')
        frame.locator('math').first.wait_for(state="attached")
        assert frame.locator('math').count()==5
        assert frame.locator('nav a').count()==3
        assert frame.locator('msqrt').count()==1
        assert frame.locator('mtable').count()==1
        if name!='reference':
            assert page.is_disabled('#save')
            page.check('#checkedPdf')
            page.click('#update')
            assert page.is_disabled('#save')
            page.check('#checkedPdf')
        with page.expect_download() as download:
            page.click('#save')
        target = tmp/(name+'.html')
        download.value.save_as(target)
        assert 'MathAccess PDF draft' not in target.read_text()
        page.goto(target.as_uri())
        labels = page.locator('mjx-container[data-semantic-speech-none]')
        labels.nth(4).wait_for()
        return labels.evaluate_all("nodes=>nodes.map(n=>n.getAttribute('data-semantic-speech-none'))")

    expected = export(root/'tests/gemini.tex','reference')
    for name, content in [('key',source),('student',student),('variant',student.replace('11pt','12pt').replace('1in','1.2in'))]:
        tex = tmp/(name+'.tex')
        tex.write_text(content)
        subprocess.run(['pdflatex','-no-shell-escape','-halt-on-error','-interaction=nonstopmode',
                        '-output-directory',folder,str(tex)],check=True,stdout=subprocess.DEVNULL)
        result = subprocess.run(cli+[str(tex.with_suffix('.pdf'))],capture_output=True,text=True)
        draft = tex.with_suffix('.review.txt')
        if name=='key':
            assert result.returncode and 'solutions' in result.stderr and not draft.exists()
            continue
        assert result.returncode==0,result.stderr
        print(draft.read_text(),flush=True)
        assert draft.read_text().count(r'\part')==2
        assert subprocess.run(cli+[str(tex.with_suffix('.pdf'))],capture_output=True).returncode
        actual = export(draft,name)
        assert actual==expected,(actual,expected)
        print(name,actual)
    browser.close()
