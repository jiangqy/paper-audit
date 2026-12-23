# Paper Audit

[中文说明](README_CN.md) · [Sample index](examples/Published_Papers/information.md) · [MIT](LICENSE)

Review published papers in Codex using PDFs and optional GitHub links. No LaTeX source is required. Start with a reproducible local scan, then use Codex to check the evidence behind each candidate.

## Install

Use Git and a Python 3.11 or 3.12 environment accessible to Codex. Activate a virtual environment if needed. The commands assume the default Codex home and a fresh installation. If you use a custom CODEX_HOME, place the repository under its skills directory.

**Windows · PowerShell**
```powershell
$skill = "$HOME/.codex/skills/paper-audit"
git clone https://github.com/jiangqy/paper-audit.git $skill
python -m pip install -r "$skill/requirements.txt"
```

**macOS / Linux**
```bash
skill="$HOME/.codex/skills/paper-audit"
git clone https://github.com/jiangqy/paper-audit.git "$skill"
python -m pip install -r "$skill/requirements.txt"
```

Start a new Codex session. If the skill is missing, restart Codex. For an existing Git checkout, update with `git pull --ff-only` in the checkout and reinstall the requirements.

## Review a collection

Create a separate folder named `Published_Papers`. Place PDFs directly inside. Copy the [sample index](examples/Published_Papers/information.md) there and replace the example rows with your own. PDFs are not bundled. Use exact filenames and repository root URLs. Use N/A for unavailable code. A list also works:

```markdown
- IJCAI15_SGH.pdf, https://github.com/jiangqy/SGH-IJCAI2015
- Example.pdf, N/A
```

With an index, unlisted PDFs are flagged and skipped by the scanner. Without one, it reads every top-level PDF. Open the collection in Codex and try one request at a time:

```text
$paper-audit Review all papers in this folder and write the report in English.
$paper-audit Check IJCAI15_SGH against the code available around publication.
$paper-audit Compare MAP across papers, matching datasets, splits, K and code lengths.
$paper-audit Review new or changed papers and compare them with earlier results.
```

Codex can inspect citations, baseline tables, figures, formulas and repository history when sources and tools are available. Reports default to Chinese. Look for `reports/Summary.md`, per-paper `reports/<stem>/Audit.md` and, for collections, `reports/Cross_Paper_Audit/Audit.md`.

## Local screening only

From the repository root, replace Published_Papers with the path to your collection:

```sh
python scripts/scan.py "Published_Papers"
python scripts/scan.py "Published_Papers" --paper IJCAI15_SGH
python scripts/scan.py "Published_Papers" --incremental
```

The script reads local PDFs with pdfplumber. It groups lines with identical ordered sequences of at least three decimal values. A shared baseline can legitimately produce a match. The script does not fetch repositories, validate citations or create the full Codex review.

Inside the collection, `cache/paper-audit/Screening.md` lists candidates with PDF page and extracted line numbers. `scan.json` includes input warnings, extraction errors and cache paths. Each run replaces these two summaries. Incremental scans reuse extracted pages keyed by PDF content and repository URL. Inspect errors even if the process exits successfully. Check original pages for OCR, column and rounding errors.

## Privacy and interpretation

Keep papers, extracted text and reports private. Local screening runs offline. Codex reviews may process material through your configured model and use online sources. Check institutional policies before reviewing sensitive work. Findings require human verification. Public code alone cannot establish which experiments ran or prove misconduct.

## Development

The tests generate temporary PDFs and require no external papers or GitHub credentials. CI targets Windows and Linux with Python 3.11 and 3.12.

```sh
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
```
