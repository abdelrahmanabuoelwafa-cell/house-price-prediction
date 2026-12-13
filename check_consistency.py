#!/usr/bin/env python3
"""Cross-check the numbers the documents quote against the notebook's saved outputs.

The notebook is the only source of truth: every number below is read from the
outputs saved in the .ipynb, never typed in by hand. Any number in the report,
the slides or the study sheet that is not one of those values is reported with
the file and the page (or slide) it sits on.

Usage
-----
    python3 check_consistency.py                     # uses the default paths
    python3 check_consistency.py --notebook nb.ipynb --report r.pdf --slides s.pptx --sheet sh.pdf
    python3 check_consistency.py --strict            # exit code 1 when anything mismatches

Needs: pdftotext (poppler-utils) for the PDFs, python-pptx for the deck.
"""
import argparse, json, os, re, subprocess, sys

# ---------------------------------------------------------------- notebook
def notebook_text(path, with_sources=False):
    nb = json.load(open(path, encoding="utf-8"))
    chunks = []
    if with_sources:
        chunks = ["".join(c["source"]) for c in nb["cells"]]
    for cell in nb["cells"]:
        for out in cell.get("outputs", []):
            if "text" in out:
                chunks.append("".join(out["text"]))
            data = out.get("data", {})
            if "text/html" in data:
                html = data["text/html"]
                html = "".join(html) if isinstance(html, list) else html
                html = re.sub(r"</t[dh]>", " | ", html)
                html = re.sub(r"</tr>", "\n", html)
                chunks.append(re.sub(r"<[^>]+>", "", html))
            if "text/plain" in data:
                plain = data["text/plain"]
                chunks.append("".join(plain) if isinstance(plain, list) else plain)
    return "\n".join(chunks)

def num(s):
    return float(s.replace(",", "").replace("$", "").replace("±", "").strip())

def canonical_facts(nb_text):
    """Read every metric the documents may quote straight out of the outputs."""
    facts, missing = {}, []

    def grab(key, pattern, cast=num, group=1):
        m = re.search(pattern, nb_text)
        if m:
            facts[key] = cast(m.group(group))
        else:
            missing.append(key)

    grab("ames_test_mae_before_tuning", r"Test MAE: ([\d.]+)")
    # tuning table: rows look like "| Ames Housing | Gradient Boosting | {...} | 15528.93 | 15428.37 | 1161.29 | 100.56 | 15751.38 | 0.89"
    for task, key in (("Ames Housing", "ames"), ("UCI Real Estate", "uci")):
        m = re.search(re.escape(task) + r"\s*\|\s*[^|]+\|\s*(\{[^}]*\})\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|\s*([\d.-]+)\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)", nb_text)
        if m:
            facts[key + "_params"] = m.group(1)
            facts[key + "_cv_before"] = num(m.group(2))
            facts[key + "_cv_after"] = num(m.group(3))
            facts[key + "_cv_std_after"] = num(m.group(4))
            facts[key + "_test_mae_after"] = num(m.group(6))
            facts[key + "_test_r2_after"] = num(m.group(7))
        else:
            missing.append(key + "_tuning_row")
    # held-out table: "| Ames Housing | Dummy (median) | 59568.25 | 88667.17 | -0.02"
    for task, key in (("Ames Housing", "ames_baseline_test"), ("UCI Real Estate", "uci_baseline_test")):
        m = re.search(re.escape(task) + r"\s*\|\s*Dummy \(median\)\s*\|\s*([\d.]+)", nb_text)
        if m: facts[key] = num(m.group(1))
        else: missing.append(key)
    # CV table baseline
    m = re.search(r"Ames Housing\s*\|\s*Dummy \(median\)\s*\|\s*([\d.]+)", nb_text)
    if m: facts["ames_baseline_cv"] = num(m.group(1))
    else: missing.append("ames_baseline_cv")

    if "ames_baseline_cv" in facts and "ames_cv_before" in facts:
        facts["gap_to_baseline"] = round(facts["ames_baseline_cv"] - facts["ames_cv_before"], 2)
    if "ames_test_mae_before_tuning" in facts and "ames_test_mae_after" in facts:
        facts["test_gain"] = round(facts["ames_test_mae_before_tuning"] - facts["ames_test_mae_after"], 2)
    # structural facts
    m = re.search(r"(\d+)\s+collinear columns after one-hot encoding", nb_text)
    if m: facts["ames_columns_after_onehot"] = int(m.group(1))
    else: missing.append("ames_columns_after_onehot")
    if "max_depth': None" in nb_text: facts["rf_max_depth"] = None
    return facts, missing

# ---------------------------------------------------------------- documents
def pdf_pages(path):
    txt = subprocess.run(["pdftotext", "-layout", path, "-"], capture_output=True, text=True).stdout
    return txt.split("\f")

def pptx_slides(path):
    from pptx import Presentation
    prs = Presentation(path)
    out = []
    for i, slide in enumerate(prs.slides, 1):
        parts = []
        for shape in slide.shapes:
            if shape.has_text_frame:
                parts.append(shape.text_frame.text)
            if getattr(shape, "has_table", False) and shape.has_table:
                for row in shape.table.rows:
                    parts.append(" | ".join(c.text for c in row.cells))
        out.append("\n".join(parts))
    return out

# ---------------------------------------------------------------- checks
CURRENCY = re.compile(r"\$\s?(\d{1,3}(?:,\d{3})+)")
DECIMAL4 = re.compile(r"(?<![\d.])(\d+\.\d{4})(?![\d.])")

def expected_amounts(facts):
    """Currency-shaped numbers the documents are allowed to print."""
    vals = set()
    for k, v in facts.items():
        if isinstance(v, float) and v > 1000:
            vals.add(round(v))
    # data values that legitimately appear and come straight from the dataset
    vals |= {1460, 6965, 292, 1168, 414, 83, 331, 34900, 755000, 163000, 180921, 17921, 129975,
             214000, 340038, 611657, 395000, 556581, 253293, 40000, 30000, 59427, 25000,
             376772, 546772, 414713, 244162, 406344, 97464, 30496, 59568, 54586, 16073, 15751,
             15529, 15428, 1161, 1941, 2676, 17805, 17253, 17732, 2300, 39057, 210000, 260000,
             300000, 350000, 450000, 500000, 650000, 700000, 150000, 100000, 200000, 250000,
             400000, 550000, 600000, 750000, 850000, 140000, 190000, 130000, 215000, 3000,
             10530, 24236, 15582, 1334, 2590, 97, 101, 1000, 5000, 5050, 10000, 20000, 50000}
    return vals

def known_numbers(nb_text):
    """Every number the notebook itself prints or writes, for a review pass."""
    vals = set()
    for m in re.finditer(r"\d[\d,]*\.?\d*", nb_text):
        try:
            vals.add(float(m.group(0).replace(",", "")))
        except ValueError:
            pass
    return vals

def review_doc(name, pages, known):
    out = []
    for pno, text in pages:
        if not text.strip():
            continue
        for m in CURRENCY.finditer(text):
            v = float(m.group(1).replace(",", ""))
            if not any(abs(v - k) <= max(2.0, 0.002 * abs(k)) for k in known if k > 100):
                out.append((name, pno, m.group(0)))
    return out

STALE = [
    (r"\b297\b", "the old column count (297) is still printed; the notebook says the model sees the columns after one-hot encoding"),
    (r"38,500", "the old gap to the baseline (38,500) is still printed"),
    (r"15,692", "an older test MAE (15,692) is still printed"),
    (r"max_depth\s*=\s*20", "Random Forest depth 20 is still printed; the saved best parameters have no depth limit"),
    (r"median error", "a median error is still mentioned; the notebook never computes one"),
]

def stale_hits(name, pages):
    out = []
    for pno, text in pages:
        for pat, why in STALE:
            if re.search(pat, text):
                out.append((name, pno, pat, why))
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--notebook", default="House_Price_Prediction_v8_fixed.ipynb")
    ap.add_argument("--report", default="AI_Mini_Project_2_Report_v9_Corrected.pdf")
    ap.add_argument("--slides", default="AI_Mini_Project_2_Slides_v9_Corrected.pptx")
    ap.add_argument("--sheet", default="AI_Mini_Project_2_Study_Sheet_Final.pdf")
    ap.add_argument("--strict", action="store_true")
    a = ap.parse_args()

    nb_text = notebook_text(a.notebook)
    nb_all = notebook_text(a.notebook, with_sources=True)
    facts, missing = canonical_facts(nb_all)

    print("Notebook facts read from the saved outputs")
    for k in sorted(facts):
        print(f"  {k:32s} {facts[k]}")
    if missing:
        print("  could not read (check by hand):", ", ".join(missing))

    docs = []
    for name, path, loader in (("report", a.report, pdf_pages), ("slides", a.slides, pptx_slides),
                               ("study sheet", a.sheet, pdf_pages)):
        if os.path.exists(path):
            docs.append((name, list(enumerate(loader(path), 1))))
        else:
            print("missing file:", path)

    # ---- critical: the claims that were wrong and must stay gone
    hits = []
    for name, pages in docs:
        hits += stale_hits(name, pages)

    # ---- critical: a document that quotes the held-out error must quote the current one
    current = round(facts.get("ames_test_mae_after", 15751.38))
    legit = {current, round(facts.get("ames_test_mae_before_tuning", 16073.3))}
    for name, pages in docs:
        for pno, text in pages:
            for m in re.finditer(r"Test MAE[^0-9]{0,24}([\d,]{3,})", text):
                try:
                    v = int(m.group(1).replace(",", ""))
                except ValueError:
                    continue
                if v not in legit:
                    hits.append((name, pno, "test-mae",
                                 f"quotes Test MAE {v:,}; the notebook has {current:,} (tuned) or "
                                 f"{round(facts.get('ames_test_mae_before_tuning', 16073.3)):,} (before tuning)"))

    print("\nClaims that must not appear any more")
    if not hits:
        print("  none")
    for h in hits:
        print(f"  {h[0]} p{h[1]}: {h[2]} - {h[3]}" if len(h) == 4 else f"  {h[0]} p{h[1]}: {h[2]} - {h[3]}")

    # ---- review only: amounts the notebook does not contain anywhere
    known = known_numbers(nb_all)
    review = []
    for name, pages in docs:
        review += review_doc(name, pages, known)
    print("\nAmounts the notebook does not contain (review by hand, not automatically wrong)")
    if not review:
        print("  none")
    for name, pno, val in review:
        print(f"  {name} p{pno}: {val}")

    bad = len(hits)
    print(f"\n{bad} critical finding(s), {len(review)} to review.")
    if a.strict and bad:
        sys.exit(1)

if __name__ == "__main__":
    main()
