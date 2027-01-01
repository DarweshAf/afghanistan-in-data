#!/usr/bin/env python3
"""Regenerate README.md and the catalogue section of index.html from catalogue.json.
Monthly refresh: verify Kaggle profile counts/slugs, edit catalogue.json
(move strength titles to a series with verified slugs once published),
run: python3 update.py  then commit and push. Never add unverified links."""
import json, html, pathlib
root = pathlib.Path(__file__).parent
d = json.loads((root / "catalogue.json").read_text())
user = d["kaggle_user"]
total = sum(len(v) for v in d["series"].values())
nb = d.get("public_notebooks", len(d["notebooks"])); pending = d["strength_series_publishing_in_progress"]
def title(slug): return slug.replace("-", " ").title()
lines = ["# Afghanistan in Data", "",
 f"Clean, documented datasets and analysis on Afghanistan — **{total} public Kaggle datasets** and **{nb} analysis notebooks** (verified {d['updated']})." + (f" Plus {len(pending)} datasets publishing in progress." if pending else ""),
 "", "Prices, trade, mega projects, investment evidence, Pashto and Dari language and speech data, directories, relations evidence, self-reliance, evidence indexes and viral topics — showing Afghanistan's development, especially since August 2021. Updated monthly.", "",
 "Curated by Abdul Basit Darwesh with AI assistance for data cleaning, validation and documentation. Every figure traces to the original sources cited in each dataset; licences are verified before republication.", "",
 f"- Datasets: https://www.kaggle.com/{user}/datasets",
 f"- Notebooks: https://www.kaggle.com/{user}/code",
 "- Dashboard: https://darweshaf.github.io/afghanistan-in-data/", ""]
for series, slugs in d["series"].items():
    lines += [f"## {series} ({len(slugs)})", ""]
    lines += [f"- [{title(s)}](https://www.kaggle.com/datasets/{user}/{s})" for s in slugs] + [""]
if pending:
    lines += [f"## Publishing in progress ({len(pending)})", "", "Links are added only after each Kaggle page is verified live.", ""]
    lines += [f"- {t} *(publishing in progress)*" for t in pending] + [""]
lines += [f"## Notebooks ({nb} public; {len(d['notebooks'])} linked below)", ""]
lines += [f"- [{title(s)}](https://www.kaggle.com/code/{user}/{s})" for s in d["notebooks"]] + [""]
lines += ["## Monthly update", "",
 "1. Check the Kaggle profile for new/renamed datasets and notebooks.",
 "2. Edit `catalogue.json` (verified slugs only).",
 "3. Run `python3 update.py`, review the diff, commit and push.",
 "4. Verify https://darweshaf.github.io/afghanistan-in-data/ shows the new counts.", ""]
(root / "README.md").write_text("\n".join(lines))
# index.html: refresh counts and inject/replace catalogue section
idx = root / "index.html"; page = idx.read_text()
import re as _re
page = _re.sub(r"\b\d+ clean, documented Kaggle datasets", f"{total} clean, documented Kaggle datasets", page)
page = _re.sub(r"\b\d+ clean, documented datasets and \d+ analysis notebooks", f"{total} clean, documented datasets and {nb} analysis notebooks", page)
page = _re.sub(r"\b\d+ clean, documented Kaggle datasets and \d+ analysis notebooks", f"{total} clean, documented Kaggle datasets and {nb} analysis notebooks", page)
page = _re.sub(r"\b\d+ datasets, one evidence standard", f"{total} datasets, one evidence standard", page)
page = _re.sub(r"\b\d+ datasets and \d+ notebooks", f"{total} datasets and {nb} notebooks", page)
page = _re.sub(r"\b\d+ datasets, \d+ notebooks", f"{total} datasets, {nb} notebooks", page)
page = _re.sub(r"Notebooks · \d+", f"Notebooks · {nb}", page)
from datetime import date as _date
_long = _date.fromisoformat(d["updated"]).strftime("%-d %B %Y")
page = _re.sub(r"Catalogue updated \d{1,2} [A-Za-z]+ \d{4}", f"Catalogue updated {_long}", page)
page = _re.sub(r"Catalogue counts verified on the Kaggle profile, \d{1,2} [A-Za-z]+ \d{4}",
               f"Catalogue counts verified on the Kaggle profile, {_long}", page)
sec = ['<section id="catalogue" style="max-width:1100px;margin:0 auto;padding:2rem 1rem;font-family:Georgia,serif">',
 f"<h2>Full catalogue — {total} datasets, {nb} notebooks</h2>",
 f"<p>Updated {d['updated']}.</p>" + (f"<p>{len(pending)} datasets are publishing in progress; links appear after verification.</p>" if pending else "")]
for series, slugs in d["series"].items():
    sec.append(f"<h3>{html.escape(series)} ({len(slugs)})</h3><ul>")
    sec += [f'<li><a href="https://www.kaggle.com/datasets/{user}/{s}">{html.escape(title(s))}</a></li>' for s in slugs]
    sec.append("</ul>")
if pending:
    sec.append(f"<h3>Publishing in progress ({len(pending)})</h3><ul>")
    sec += [f"<li>{html.escape(t)} <em>(publishing in progress)</em></li>" for t in pending]
    sec.append("</ul>")
sec.append(f"<h3>Notebooks ({nb} public; {len(d['notebooks'])} linked below)</h3><ul>")
sec += [f'<li><a href="https://www.kaggle.com/code/{user}/{s}">{html.escape(title(s))}</a></li>' for s in d["notebooks"]]
sec.append("</ul></section>")
section = "\n".join(sec)
import re
if 'id="catalogue"' in page:
    page = re.sub(r'<section id="catalogue".*?</section>', section, page, flags=re.S)
else:
    page = page.replace("</body>", section + "\n</body>")
idx.write_text(page)
print(f"datasets={total} notebooks={nb} pending={len(pending)}")
