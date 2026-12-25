"""Year and kind of papers, and which papers have an author in common.

Authors are compared inside the memory of the machine: by the ids of OpenAlex, and by family name and first initial where that register does not
know the authors of one of the two papers. Neither names nor ids leave these functions; what comes back is a list of pairs of papers."""
import itertools
import json
import re
import time
import unicodedata
import urllib.parse

from .sources import ask

REVIEW = re.compile(r"(?i)\breviews?\b|overview|progress in|perspective|advances in|state of the art")


def _json(url):
    try:
        return json.loads(ask(url))
    except Exception:
        return {}


def _plain(x):
    return re.sub(r"[^a-z]", "", unicodedata.normalize("NFKD", str(x or "")).encode("ascii", "ignore").decode().lower())


def look_up(dois, pause=0.6, registers=("openalex", "crossref")):
    """{doi: (year, author ids, author names, is it a review)}; ids and names stay in memory."""
    want, out = [d for d in sorted(set(dois)) if d.startswith("10.") and not re.search(r"[|,\s]", d)], {}
    for i in range(0, len(want) if "openalex" in registers else 0, 40):
        q = _json("https://api.openalex.org/works?per-page=100&select=doi,authorships,publication_year,type,title&filter=doi:" + urllib.parse.quote("|".join(want[i:i + 40]), safe=":/|()"))
        for w in q.get("results", []):
            who = [a["author"] for a in w.get("authorships", []) if (a.get("author") or {}).get("id")]
            names = {_plain(n[-1]) + "|" + _plain(n[0])[:1] for n in ((a.get("display_name") or "").split() for a in who) if n}
            out[w["doi"].replace("https://doi.org/", "").lower()] = (w.get("publication_year"), {a["id"] for a in who}, names, w.get("type") == "review" or bool(REVIEW.search(w.get("title") or "")))
        time.sleep(pause)
    rest = [d for d in want if d not in out or not out[d][2]]
    for i in range(0, len(rest), 40):
        q = _json("https://api.crossref.org/works?rows=100&select=DOI,author,title,issued&filter=" + urllib.parse.quote(",".join("doi:" + d for d in rest[i:i + 40]), safe=":,/()"))
        for w in (q.get("message") or {}).get("items", []):
            names = {_plain(a.get("family")) + "|" + _plain(a.get("given"))[:1] for a in w.get("author", []) if a.get("family")}
            out[w["DOI"].lower()] = (((w.get("issued") or {}).get("date-parts") or [[None]])[0][0], set(), names, bool(REVIEW.search(" ".join(w.get("title") or []))))
        time.sleep(1.1)
    return out


def pairs_of(members):
    """All pairs of papers that stand on one alloy; members: lists or sets of papers, one for each alloy."""
    return {c for m in members for c in itertools.combinations(sorted(m), 2)}


def compare(pairs, facts):
    """Pairs with an author in common; a pair whose authors are not known counts as one, so that it is not used."""
    return {(p, q) for p, q in pairs if p not in facts or q not in facts or not facts[p][2] or not facts[q][2] or share_an_author(facts[p], facts[q])}


def share_an_author(a, b):
    return bool(a[1] & b[1]) if a[1] and b[1] else bool(a[2] & b[2])


def summary(facts, papers, by_alloy):
    """What may be stored: {paper: (year, review, authors known)} and the pairs of papers on one alloy that have an author in common."""
    table = {p: (facts[p][0], facts[p][3], bool(facts[p][2])) if p in facts else (None, False, False) for p in papers}
    common = set()
    for members in by_alloy.values():
        members = sorted(p for p in members if table[p][2])
        for i, p in enumerate(members):
            common.update((p, q) for q in members[i + 1:] if share_an_author(facts[p], facts[q]))
    return table, common
