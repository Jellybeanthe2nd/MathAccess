"""Run installed reference converters on the fixed synthetic exam only."""
from pathlib import Path
from shutil import which, copyfile
from subprocess import run, TimeoutExpired
from tempfile import TemporaryDirectory
from html.parser import HTMLParser
from collections import Counter
import sys

ROOT = Path(__file__).resolve().parent


class Document(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = Counter()
        self.body = False
        self.text = []

    def handle_starttag(self, tag, attrs):
        if tag == "body":
            self.body = True
        self.tags[tag] += 1

    def handle_data(self, text):
        if self.body:
            self.text.append(text)


def inspect(label, path):
    data = path.read_text()
    doc = Document()
    doc.feed(data)
    visible = " ".join(" ".join(doc.text).split())
    secret = "SECRETORCHID" in data
    tags = [doc.tags[key] for key in ("math","mfrac","msqrt","msup","li","dt")]
    print(label, "hidden text found:",secret, "math/fraction/root/power/li/dt:",tags)
    print(visible[:500])
    if label == "MathAccess":
        assert not secret and "CorrectChoice" not in data
        assert tags == [3,1,1,2,3,0]
        for phrase in ["Question 1 (7 points)", "Part a (4 points)", "Part b (9 points)"]:
            assert phrase in visible


inspect("MathAccess", ROOT/"exam.html")
commands = {
    "pandoc": ["pandoc","-f","latex","-t","html5","--standalone","--mathml","exam.tex","-o","exam.html"],
    "latexmlc": ["latexmlc","--format=html5","--dest=exam.html","exam.tex"],
    "make4ht": ["make4ht","-f","html5","exam.tex","mathml"],
}
for label in sys.argv[1:] or commands:
    cmd=commands[label]
    if not which(cmd[0]):
        print(label,"skipped, not installed")
        continue
    with TemporaryDirectory() as folder:
        copyfile(ROOT/"exam.tex", Path(folder)/"exam.tex")
        try:
            result=run(cmd,cwd=folder,capture_output=True,timeout=90)
        except TimeoutExpired:
            print(label,"timed out")
            continue
        print(label,"exit",result.returncode)
        log = result.stderr.decode(errors="replace")
        for line in log.splitlines():
            if "Conversion complete:" in line:
                print(line[:180])
        output=Path(folder)/"exam.html"
        if output.exists():
            inspect(label,output)
        else:
            print("No HTML produced",log[-250:])
