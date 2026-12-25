"""The four public collections and the element tables: addresses, checksums, readers.

M  Borg et al. 2020, made by people (doi 10.1038/s41597-020-00768-9), CC BY 4.0: development table
A  Liu et al. 2026, read out of papers by a language model (doi 10.18130/V3/ABITMJ), CC BY 4.0
B  Chizhevskiy et al. 2026, read out of papers by another language model (doi 10.17632/j75v9bbbjz.1), CC BY 4.0: its raw answers
C  Machaka 2021, made by people (doi 10.1016/j.dib.2021.107346), CC BY 4.0

Every reader returns entries: dict(reader, paper, alloy, letters, state). One entry is one line of a collection."""
import ast
import csv
import hashlib
import io
import json
import os
import re
import time
import urllib.error
import urllib.request
import zipfile

from . import alloys, phases, states

csv.field_size_limit(10 ** 9)
GITHUB = "https://raw.githubusercontent.com/"
FILES = {
    "M": (GITHUB + "CitrineInformatics/MPEA_dataset/master/MPEA_dataset.csv", 332126, "c5504d93fd324d1be26cf814d0694ee9ee95578d68a0b38aba6813b939fa2c5d"),
    "A": ("https://dataverse.lib.virginia.edu/api/access/datafile/104985?format=original", 1339113, "3c3f3b0457dc3007871337a8986c89192f4b1dcf14652072e308552f284bdc42"),
    "B": (GITHUB + "Vladimirchizh/hea_database/main/database_of_raw_responses.csv", 60983308, "ecdd92734f0ca3f5dee23723ec906cc15e8b87a0e765c0eb45d73dfd60878cbb"),
    "B_table": (GITHUB + "Vladimirchizh/hea_database/main/database_of_HEAs.csv", 3528107, "f310b439aebe7d801a23bda7231d89dd84d98630f06cea8cb60a1bca91bf0a22"),
    "C": ("https://pmc-oa-opendata.s3.amazonaws.com/PMC8477136.1/mmc1.csv", 356536, "e4bafd645cd3b1b58953e350d479f1ad60c63588a883d0ae9d8651d2c96eeb12"),
    "elements": ("https://files.pythonhosted.org/packages/ea/1e/a225264a64f2092a1d02e3c36cebd0a78a7c3940e8cefc951591dbe573a5/matminer-0.10.1-py3-none-any.whl", 5252219,
                 "eb66571c2a961b996855fa2a4cc90a67bdc7a12fa24e254e02681910c3f2e31f"),
}
if os.environ.get("SECOND_PAPER_FILES"):                                                       # tests replace the collections by made-up ones
    with open(os.environ["SECOND_PAPER_FILES"]) as _f:
        FILES.update({k: tuple(v) for k, v in json.load(_f).items()})
AGENT = {"User-Agent": "alloy-phase-study/1.0 (one download per file)", "Accept": "*/*"}


def ask(url, tries=5, timeout=300):
    """One polite request with growing pauses; returns the body or raises."""
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=timeout) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code in (400, 401, 403, 404, 410) or k == tries - 1:
                raise
        except Exception:
            if k == tries - 1:
                raise
        time.sleep(8 * (k + 1))


def fetch(name, folder="data"):
    """Path of a file whose size and checksum are the ones in the list above."""
    url, size, digest = FILES[name]
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, name + (".whl" if name == "elements" else ".csv"))
    if not os.path.exists(path):
        body = ask(url)
        if hashlib.sha256(body).hexdigest() != digest:
            raise ValueError(f"{name}: another file than the one of the study ({len(body)} bytes instead of {size})")
        with open(path, "wb") as f:
            f.write(body)
    with open(path, "rb") as f:
        if hashlib.sha256(f.read()).hexdigest() != digest:
            raise ValueError(f"{name}: the stored file has changed")
    return path


def element_tables(folder="data"):
    """{table: {element: value}} from the wheel of matminer 0.10.1, and the enthalpies of pairs {(a, b): kJ/mol}."""
    with zipfile.ZipFile(fetch("elements", folder)) as z:
        base = "matminer/utils/data_files/"
        read = lambda n: z.read(base + n).decode("latin-1").split("\n")
        out = {}
        for short, n in (("radius", "MiracleRadius"), ("melting", "MeltingT"), ("electronegativity", "Electronegativity"), ("column", "Column")):
            out[short] = {}
            for s, line in zip(alloys.SYMBOLS, read(f"magpie_elementdata/{n}.table")):
                try:
                    out[short][s] = float(line.split()[0])
                except (ValueError, IndexError):
                    pass
        pairs = {}
        for line in read("MiedemaLiquidDeltaHf.tsv"):
            p = line.split()
            if len(p) == 3 and p[0] in alloys.NUMBER and p[1] in alloys.NUMBER:
                pairs[p[0], p[1]] = pairs[p[1], p[0]] = float(p[2])
    out["pairs"] = pairs
    return out


def doi(text):
    """DOI in a text, also from file names such as 10.1016-j.x.2020.1.pdf and from the short names of one publisher, d3xy00001a."""
    t = str(text or "").strip().lower()
    m = re.search(r"10\.\d{4,9}/[^\s\"'<>;,]+", t)
    if m:
        return re.sub(r"\.(?:pdf|md|txt|xml|html?)(?:\.md)?$", "", m.group()).rstrip(".)")
    m = re.search(r"(10\.\d{4,9})[-_](.+?)(?:\.(?:pdf|md|txt|xml|json|html?))*\s*$", t)
    if m:
        return f"{m.group(1)}/{m.group(2)}"
    m = re.search(r"(?<![a-z0-9])([a-d]\d[a-z]{2}\d{5}[a-z])(?![a-z0-9])", t)
    return "10.1039/" + m.group(1) if m else None


def _lines(path, encoding="utf-8"):
    with open(path, encoding=encoding, errors="replace", newline="") as f:
        return list(csv.DictReader(f))


def _entry(reader, paper, alloy, letters, state):
    return dict(reader=reader, paper=paper, alloy=alloy, letters=letters, state=state)


def read_m(path):
    kind = {"CAST": "cast", "ANNEAL": "heat", "WROUGHT": "heat", "POWDER": "powder"}
    out = []
    for r in _lines(path):
        k = alloys.key(alloys.read_formula(r["FORMULA"]))
        out.append(_entry("M", doi(r["REFERENCE: doi"]) or r["REFERENCE: doi"], k, phases.read_phases(r["PROPERTY: Microstructure"], k), kind.get(r["PROPERTY: Processing method"].strip())))
    return out


def read_a(path):
    out = []
    for r in _lines(path):
        r = {str(k).strip('"').strip(): v for k, v in r.items()}
        k = alloys.composition(r["name"], r["nominal_composition"])[0]
        if states.SIMULATED.search(str(r["alloy_condition"] or "").lower()):                  # a few lines are calculations
            continue
        out.append(dict(_entry("A", doi(r["doi"]) or f"a:{r['Paperid']}", k, phases.read_phases(r["phases"], k), states.read_state(r["alloy_condition"])), raw=(r["phases"], r["alloy_condition"], f"{r['name']} | {r['nominal_composition']}")))
    return out


def read_c(path):
    out = []
    for r in _lines(path):
        r = {str(k).strip(): (v or "").strip() for k, v in r.items()}
        k = alloys.key(alloys.read_formula(r["Alloy"]))
        solid, compound = r["Microstructure_"] or r["Phases"] or r["Microstructure"], r["IM_Structure"]
        letters = set()
        for w in re.split(r"[+/,;&]| and |_plus_", solid.lower()):
            w = re.sub(r"[^a-z0-9_]", "", w)
            if re.fullmatch(r"im\d?", w):
                letters |= phases.read_phases(compound, k) or {"x"}
            elif w:
                letters |= phases.read_phases(w.replace("_ss", ""), k) or set()
        treated = any(r.get(c) for c in ("Homogenization_Temp", "Annealing_Temp", "Hot-Cold_Working"))
        state = "powder" if r["Sythesis_Route"].upper() == "PM" else "heat" if treated else "cast"
        ref = r["References"]
        out.append(_entry("C", doi(ref) or ("c:" + ref.lower() if ref else None), k, frozenset(letters) or None, state))
    return out


EXAMPLE = {"AlCoCrFeNi": ("1600", "30 minutes"), "AlCoCrCuFeNi": ("1550", "45 minutes")}       # the worked example inside the question that the makers of B put


def answer(text):
    """The structured answer inside the text of a language model; a cut end costs only the last entry."""
    if not isinstance(text, str):
        return None
    m = re.search(r"```(?:json|python)?\s*(.*?)(?:```|$)", text, re.S)
    body = m.group(1) if m and "{" in m.group(1) else text
    i = min((j for j in (body.find("{"), body.find("[")) if j >= 0), default=-1)
    if i < 0:
        return None
    body = body[i:]
    end = max(body.rfind("}"), body.rfind("]")) + 1
    clean = re.sub(r",(\s*[}\]])", r"\1", re.sub(r"(?m)(?<![:\"'])//[^\"\n]*$", "", body[:end]))
    for f in (json.loads, ast.literal_eval):
        try:
            return f(clean)
        except Exception:
            pass
    out, pos, decoder = {}, 1, json.JSONDecoder()
    while body[:1] == "{":
        m = re.compile(r'[\s,]*"((?:[^"\\]|\\.)*)"\s*:\s*').match(body, pos)
        if not m:
            break
        try:
            out[m.group(1)], pos = decoder.raw_decode(body, m.end())
        except ValueError:
            break
    return out or None


def flat(x):
    """Nested parameters as 'name: value; name: value'."""
    if isinstance(x, dict):
        return "; ".join(f"{k}: {flat(v)}" if not isinstance(v, (dict, list)) else f"{k}; {flat(v)}" for k, v in x.items() if v not in (None, "", [], {}))
    if isinstance(x, list):
        return "; ".join(flat(v) for v in x)
    return "" if x is None else str(x)


def alloy_entries(x, name=""):
    """All dictionaries inside an answer that describe one alloy, with the name under which they stand."""
    if isinstance(x, list):
        for v in x:
            yield from alloy_entries(v, name)
    elif isinstance(x, dict):
        low = {str(k).strip().lower().replace(" ", "_"): v for k, v in x.items()}
        if any(k in low for k in ("crystallographic_phases", "phases")) and not all(isinstance(v, dict) and "phases" in str(v).lower() for v in low.values()):
            yield name, low
        else:
            for k, v in x.items():
                if isinstance(v, (dict, list)):
                    yield from alloy_entries(v, str(k))


def _without_theory(d):
    """The experimental part of a description of how an alloy was made or calculated, and whether a calculation stands beside it."""
    low = {str(k).strip().lower().replace(" ", "_"): v for k, v in d.items()}
    theory = {k for k in low if re.match(r"theor|calcul|simul|comput", k)}
    if not theory:
        return low, False
    out = {k: v for k, v in low.items() if k not in theory and not k.startswith("experiment")}
    for k in sorted(k for k in low if k.startswith("experiment")):
        inner = low[k] if isinstance(low[k], dict) else {"method" if "param" not in k else "parameters": low[k]}
        out.update({str(q).lower(): v for q, v in inner.items() if str(q).lower() not in out})
    return out, True


def read_b_answer(text, count=None, raw=None):
    """(alloy, letters, state) for every experimental alloy of one answer; count collects why entries are left out, raw the wording of what is given back."""
    count = count if count is not None else {}
    def note(what):
        count[what] = count.get(what, 0) + 1
    x = answer(text)
    if x is None:
        note("answer without a readable table")
        return
    note("answers read")
    for name, e in alloy_entries(x):
        note("entries")
        formula, table = e.get("chemical_formula") or e.get("formula") or e.get("alloy"), e.get("composition")
        k, how = alloys.composition(name, formula, table)
        note("composition: " + how)
        if k is None:
            continue
        made = [d for d in (e.get("synthesis_or_calculation"), e.get("synthesis_details"), e.get("experimental_details"), e.get("post_processing"), e.get("post-processing"), e.get("thermo-mechanical_post-processing")) if d]
        first, beside = _without_theory(made[0]) if made and isinstance(made[0], dict) else ({}, False)
        if first:
            made[0] = first
        other = e.get("theoretical_details")
        beside = beside or bool(states.SIMULATED.search(flat(other.get("method") if isinstance(other, dict) else other).lower()))
        if not states.is_experiment(first.get("type"), flat(first.get("method")) or flat(made)) or (not made and other) or (beside and not states.names_a_route(flat(first.get("method")))):
            note("calculated")
            continue
        words = flat(first.get("parameters")) if first else ""
        if isinstance(formula, str) and re.sub(r"\s", "", formula) in EXAMPLE and all(w in words for w in EXAMPLE[re.sub(r"\s", "", formula)]):
            note("repeats the example of the question")
            continue
        if re.search(r"(?i)\b(?:phase|matrix|precipitate|region|dendrite|interdendritic)\b", name) and not alloys.read_formula(re.split(r"[\s(_]", name)[0]):
            note("a single phase, not an alloy")
            continue
        listed = e.get("crystallographic_phases") or e.get("phases")
        listed = list(listed.values()) if isinstance(listed, dict) and all(isinstance(v, dict) for v in listed.values()) else listed if isinstance(listed, list) else [listed]
        letters, named = set(), {}
        label = lambda p: re.sub(r"\s", "", str(p.get("chemical_formula") or "")).lower() if isinstance(p, dict) else ""
        for p in listed:
            got = phases.read_entry(p, k) if p else None
            letters |= got or set()
            if got and label(p):
                named.setdefault(label(p), set()).update(got)
        for more in (e.get(c) for c in ("precipitates", "secondary_phases", "intermetallic_compounds", "intermetallic_phases")):
            for p in more if isinstance(more, list) else [more]:
                got = phases.read_precipitate(p, k) if p else None
                if got and label(p) in named and got <= {"b", "f"}:                           # the same phase once more: its structure was told above
                    got = named[label(p)]
                letters |= got or set()
        if "?" in letters:
            note("a phase without its structure")
            letters = set()
        method = flat(first.get("method")) if first else flat(made[0]) if made else ""
        rest = "; ".join([name] + [flat({q: v for q, v in d.items() if q not in ("type", "method")}) if isinstance(d, dict) else flat(d) for d in made])
        state = states.read_route(method, rest) or (states.read_state(flat(e.get("special_conditions"))) if not method else None)
        note("with phases" if letters else "phases not said or guessed")
        if raw is not None:
            raw.append((json.dumps([listed, e.get("precipitates")], ensure_ascii=False, default=str)[:1500], (method + " | " + rest)[:400], f"{name} | {formula} | {table or ''}"[:200]))
        yield k, frozenset(letters) or None, state


def paper_of_b(r):
    for c in ("URL", "reference", "article", "pdf_url"):
        d = doi(r.get(c))
        if d:
            return d
    return "b:" + str(r.get("article"))


def read_b(path, count=None):
    out = []
    for r in _lines(path):
        p, raw = paper_of_b(r), []
        got = list(read_b_answer(r.get("prompt5"), count, raw))
        out += [dict(_entry("B", p, *x), raw=w) for x, w in zip(got, raw)]
    return out


def read_b_table(path):
    out = []
    for r in _lines(path):
        k = alloys.composition(r["Alloy"], None)[0]
        if not states.is_experiment(r["Experimental or theoretical"], r["Experimental details"]):
            continue
        out.append(_entry("B", doi(r["Paper"]) or doi(r["Name"]) or "b:" + str(r["Paper"]), k, phases.read_phases(r["Phase"], k), states.read_state(r["Experimental details"])))
    return out


READERS = {"M": read_m, "A": read_a, "B": read_b, "C": read_c, "B_table": read_b_table}
