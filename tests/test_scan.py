import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parents[1]


class AuditTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name) / "论文 sample"
        self.folder.mkdir()
        self.index = self.folder / "information.md"
        self.out = self.folder / "cache" / "paper-audit"

    def pdf(self, name, line="MAP 0.123 0.456 0.789"):
        doc = Canvas(str(self.folder / name))
        doc.drawString(30, 700, line)
        doc.save()

    def scan(self, *flags):
        subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "scripts/scan.py"),
                        str(self.folder), *flags], check=True)
        data = json.loads((self.out / "scan.json").read_text(encoding="utf8"))
        for paper in data["papers"]:
            self.assertNotIn("error", paper)
        return data

    def test_metadata(self):
        text = (ROOT / "SKILL.md").read_text(encoding="utf8")
        meta = yaml.safe_load(text.split("---", 2)[1])
        self.assertEqual(meta["name"], "paper-audit")
        self.assertTrue(meta["description"])
        ui = yaml.safe_load((ROOT / "agents/openai.yaml").read_text(encoding="utf8"))
        self.assertIn("$paper-audit", ui["interface"]["default_prompt"])

    def test_index_and_repeated_values(self):
        self.pdf("A_B.pdf")
        self.pdf("C.pdf")
        self.index.write_text("- A-B.pdf, https://github.com/example/demo\n"
                              "| C.pdf | N/A |\n- missing.pdf, N/A", encoding="utf8")
        data = self.scan()
        self.assertEqual(len(data["issues"]), 2)
        self.assertEqual(data["papers"][0]["github"], "https://github.com/example/demo")
        self.assertEqual(data["papers"][1]["github"], "")
        self.assertEqual({(h[0], h[1]) for h in data["repeated"][0]},
                         {("A_B.pdf", 1), ("C.pdf", 1)})
        self.assertIn("C.pdf p.1", (self.out / "Screening.md").read_text(encoding="utf8"))
        single = self.scan("--paper", "C")
        self.assertEqual([p["pdf"] for p in single["papers"]], ["C.pdf"])
        self.assertFalse(single["repeated"])

    def test_cache_and_changed_input(self):
        self.pdf("A.pdf")
        first = self.scan()["papers"][0]
        pages = Path(first["cache"]) / "pages.json"
        stamp = pages.stat().st_mtime_ns
        self.scan("--incremental")
        self.assertEqual(stamp, pages.stat().st_mtime_ns)
        self.pdf("A.pdf", "MAP 0.555 0.222 0.111")
        self.assertNotEqual(first["key"], self.scan("--incremental")["papers"][0]["key"])

    def test_short_sequences_and_untrusted_link(self):
        self.pdf("A.pdf", "0.11 0.22")
        self.pdf("B.pdf", "0.11 0.22")
        self.index.write_text("- A.pdf, https://github.com.invalid/u/r\n- B.pdf, N/A",
                              encoding="utf8")
        data = self.scan()
        self.assertFalse(data["repeated"])
        self.assertFalse(data["papers"][0]["github"])
        self.assertTrue(data["issues"])
