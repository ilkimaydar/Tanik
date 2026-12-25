"""Alloys as rounded compositions.

An alloy is its nominal composition in tenths of an atomic percent: (("Al", 70), ("Co", 233), ...).
All arithmetic is done with fractions, so that every machine rounds in the same way."""
import collections
import hashlib
import re
from fractions import Fraction

SYMBOLS = ("H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh Pd "
           "Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn Fr Ra Ac Th Pa U").split()
NUMBER = {s: i + 1 for i, s in enumerate(SYMBOLS)}
NONMETALS = set("H He B C N O F Ne P S Cl Ar Se Br Kr Te I Xe".split())
LOW = str.maketrans("₀₁₂₃₄₅₆₇₈₉．–—−‐‑·•", "0123456789.-----" + "  ")
PART = re.compile(r"([A-Z][a-z]?)([0-9]*\.?[0-9]*)")


def _amount(text):
    return Fraction(text) if text not in ("", ".") else Fraction(1)


def _terms(s):
    """Top level of a formula: list of (content, amount), content is an element or a list of terms. None if something cannot be read."""
    out, i = [], 0
    while i < len(s):
        if s[i] in "([{":
            depth, j = 1, i + 1
            while j < len(s) and depth:
                depth += (s[j] in "([{") - (s[j] in ")]}")
                j += 1
            if depth:
                return None
            inner = _terms(s[i + 1:j - 1])
            m = re.match(r"[0-9]*\.?[0-9]*", s[j:])
            if not inner:
                return None
            out.append((inner, _amount(m.group())))
            i = j + m.end()
        else:
            m = PART.match(s, i)
            if not m or m.group(1) not in NUMBER:
                return None
            out.append((m.group(1), _amount(m.group(2))))
            i = m.end()
    return out


def _resolve(terms):
    """Amounts of the elements. A bracket holds its amount in all when the amounts of the level add up to 1 or 100, as in (CoCrNi)94Al3Ti3,
    or when it is the metal of a compound, as in (TiZrHf)C; otherwise it multiplies, as in (TiZrNbHf)2Al."""
    total, x = sum(a for _, a in terms), collections.defaultdict(Fraction)
    shares = len(terms) > 1 and any(isinstance(c, list) for c, _ in terms) and (
        abs(total - 100) <= 2 or abs(total - 1) <= Fraction(2, 100) or any(c in NONMETALS and a >= 1 for c, a in terms if isinstance(c, str)))
    for content, amount in terms:
        if isinstance(content, str):
            x[content] += amount
        else:
            inner = _resolve(content)
            size = sum(inner.values())
            for e, v in inner.items():
                x[e] += v * amount / (size if shares and size else 1)
    return x


def read_formula(text):
    """Formula -> {element: amount} or None. Percent by weight and names of systems without amounts are not read."""
    if not isinstance(text, str) or re.search(r"(?i)wt|mass|weight", text):
        return None
    s = text.translate(LOW)
    s = re.sub(r"</?su[bp]>|\\mathrm|\\text|[$_{}\\]" if re.search(r"[$\\_]|<su", s) else r"</?su[bp]>", "", s)
    m = re.search(r"[\s,;(\[]*\bx\s*=\s*([0-9]*\.?[0-9]+)\s*(?:at\.?\s*%?)?[)\]]?\s*$", s)
    if m:
        s = re.sub(r"(?<=[A-Za-z)])x(?![a-z])", m.group(1), s[:m.start()])
    s = re.sub(r"(?i)\(?\s*(?:in\s+)?at\.?\s*(?:%|percent|pct)\s*\)?|\(?\s*%\s*\)?|\batomic\b|\balloys?\b|\bheas?\b", "", s).strip()
    lead = re.fullmatch(r"([A-Z][a-z]?)((?:\s*-\s*[0-9]+\.?[0-9]*\s*[A-Z][a-z]?)+)", s)        # Fe-30Mn-10Co-10Cr
    if lead and lead.group(1) in NUMBER:
        x = collections.defaultdict(Fraction)
        for n, e in re.findall(r"([0-9]+\.?[0-9]*)\s*([A-Z][a-z]?)", lead.group(2)):
            if e not in NUMBER:
                return None
            x[e] += Fraction(n)
        rest = 100 - sum(x.values())
        if rest <= 0:
            return None
        x[lead.group(1)] += rest
        return dict(x)
    if re.fullmatch(r"[0-9]+\.?[0-9]*\s*[A-Z][a-z]?(?:\s*-\s*[0-9]+\.?[0-9]*\s*[A-Z][a-z]?)+", s):      # 40Cr-25Co-35Ni
        x = {e: Fraction(n) for n, e in re.findall(r"([0-9]+\.?[0-9]*)\s*([A-Z][a-z]?)", s)}
        return x if set(x) <= set(NUMBER) and sum(x.values()) > 0 else None
    if re.search(r"[-/]", s) and not re.search(r"\d", s) or re.search(r"(?<=[A-Za-z])-\s*[0-9]+\.?[0-9]*\s*[A-Z]", s) and not re.search(r"[A-Za-z)][0-9]", s):
        return None                                                                           # Al-Co-Cr and Ta-Mo-Cr-Ti-20Al name systems, not alloys
    s = re.sub(r"[\s\-,;/]", "", s)
    if not s:
        return None
    terms = _terms(s)
    x = _resolve(terms) if terms else None
    return {e: v for e, v in x.items() if v > 0} if x and sum(x.values()) > 0 else None


def read_amounts(table):
    """The same for a table {"Al": 20, ...} that a language model wrote beside the formula."""
    if not isinstance(table, dict) or not table:
        return None
    x = {}
    for e, v in table.items():
        m = re.fullmatch(r"\s*([0-9]+\.?[0-9]*)\s*(?:at\.?\s*)?%?\s*", str(v))
        if str(e).strip() not in NUMBER or not m:
            return None
        x[str(e).strip()] = Fraction(m.group(1))
    return {e: v for e, v in x.items() if v > 0} if sum(x.values()) > 0 else None


FORMULA_LIKE = re.compile(r"(?:[(\[]?(?:[A-Z][a-z]?[0-9.]*)+[)\]]?[0-9.]*)+")
ANY = "(?:" + "|".join(sorted(SYMBOLS, key=lambda e: (-len(e), e))) + ")"
OPEN = re.compile(rf"(?:{ANY}|[)\]]|(?<=[A-Za-z)\]])\d+(?:\.\d+)?)\(?\s*-?\s*[xyzXδ](?![a-z])|(?i:\bx\s*=)")          # an amount that is only a letter, as in Alx, (CoNi)90-x
VALUE = re.compile(r"(?i)\bx\s*=\s*\d+(?:\.\d+)?\s*(?:at\.?\s*%?|%)?\s*[)\]]?\s*$")
EQUAL = re.compile(r"(?i)(?<!non)(?<!non-)(?:equi-?\s?(?:atomic|molar)|equal|random|cantor|senkov)")


def _plain(text):
    """A name without the signs of subscripts and without a running number at the end."""
    t = str(text).translate(LOW)
    if re.search(r"[${\\]|<su", t):
        return re.sub(r"[$_{}\\]|</?su[bp]>", "", t)
    return re.sub(r"_", " ", t)


def _twice(text):
    """An element named twice outside of brackets, as in CoCrFeNiCrMnCu: the formula was put together wrongly."""
    e = re.findall(ANY, re.sub(r"\([^)]*\)", "", _plain(text)))
    return len(e) > len(set(e))


def _in_name(text):
    """Composition told by a name: the whole name, the name without a label in brackets, or a formula of three elements or more among its words."""
    if VALUE.search(text) and OPEN.search(re.sub(r"\s*\(?\bx\s*=.*$", "", text)):
        return read_formula(text)
    t = re.sub(r"\b(?:FCC|BCC|HCP|HEA|MEA|EHEA|RHEA|HESA|MPEA|CCA|SLM|SPS|TRIP|TWIP|DP|B2|L12|D03|HEI)\w*\b", " ", text)
    for x in (t, re.sub(r"\s+[(\[][^()\[\]]*[)\]]\s*$", "", t)):
        whole = read_formula(x) if re.fullmatch(r"[\s\w.()\[\]\-]+", x) and not re.search(r"\s[A-Z(\d]|[a-z]{3}", x.strip()) else None
        if whole and len(whole) >= 3:
            return whole
    found = [m.group() for m in FORMULA_LIKE.finditer(t) if len(set(re.findall(ANY, m.group()))) >= 3]
    return read_formula(max(found, key=len)) if found else None


def composition(name, formula, amounts=None):
    """What an entry of a structured answer says about its composition: (key or None, how it was settled).

    Language models often write only the elements into the field of the formula (CoCrFeMn) while the name of the entry holds the composition
    (Fe47Mn28Co10Cr15). So the name goes first if it can be read. A formula in equal parts beside a name that does not tell the composition, or
    that leaves an amount open (AlxCoCrFeNi), is not believed."""
    name, formula = (x if isinstance(x, str) else "" for x in (name, formula))
    name, formula = _plain(name), _plain(formula.replace("_", ""))                            # in a formula the sign is a subscript, in a name it may be a running number
    far = lambda a, b: a != b and exchanged(a, b) > 1
    level = lambda k: max(v for _, v in k) - min(v for _, v in k) <= 1
    parts = lambda k: {e for e, _ in k}
    def exact(x):
        """A name in percent, (AlCoCrFeNi)84Co16 or Ti-8Nb-2Fe: nothing is left to arithmetic."""
        x = x.strip()
        if re.fullmatch(r"[A-Z][a-z]?(?:\s*-\s*[0-9]+\.?[0-9]*\s*[A-Z][a-z]?)+", x):
            return True
        terms = _terms(re.sub(r"\s", "", x)) if "(" in x else None
        return bool(terms) and abs(sum(a for _, a in terms) - 100) <= 2
    unresolved = lambda x: bool(OPEN.search(x)) and not (VALUE.search(x) and OPEN.search(re.sub(r"\s*\(?\bx\s*=.*$", "", x)))
    letter = unresolved(name)
    n = None if letter else key(_in_name(name))
    f = None if _twice(formula) or unresolved(formula) else key(read_formula(formula))
    t = key(read_amounts(amounts))
    if t is not None and not 94 <= sum(read_amounts(amounts).values()) <= 106:
        t = None                                                                               # amounts that do not add up
    if n is not None and f is not None and not far(n, f):
        if level(f) and t is not None and far(t, f) and parts(t) == parts(f) and not re.search(r"\d", name):
            return t, "amounts beside the formula"
        if level(f) and re.search(r"(?i)\bbased\b", name):
            return None, "the composition is not told"
        return f, "formula and name agree"
    if n is not None:
        told = lambda x: len(re.findall(r"(?<=[A-Za-z)\]])\d", x))                            # how many amounts a text holds
        if f is not None and parts(n) == parts(f) and exact(name):
            return n, "name in percent"
        if f is not None and parts(n) == parts(f) and not level(f) and told(formula) > told(name):
            return f, "formula with more amounts than the name"
        if f is not None and parts(n) < parts(f) and not level(f):
            return f, "formula"
        if f is not None and parts(f) - parts(n) and re.search(r"\+|%|\bwith\b|dop(?:ed|ing)", name):
            return None, "an addition that the name does not count"
        if f is None or parts(n) == parts(f) or not re.search(r"[\s(]", name.strip()):
            return n, "name"
        if t is not None and not (far(t, n) and far(t, f)):
            return (n if not far(t, n) else f), "amounts decide between name and formula"
        same = len(parts(n) & parts(f)) >= 3 and len(parts(f) - parts(n)) <= 2 and not level(n)
        return (n if same else None), "name, other elements in the formula" if same else "name and formula differ"
    if f is None:
        return t, "amounts" if t is not None else "no formula"
    if not level(f):
        return f, "formula"
    if t is not None and far(t, f) and parts(t) == parts(f):
        return t, "amounts beside the formula"
    if letter:
        return None, "an amount is only a letter"
    if EQUAL.search(name) and not re.search(r"\d|%|based", name):
        return f, "formula, the name says equal parts"
    return None, "the composition is not told"


def key(x):
    """Rounded composition in tenths of a percent, half up, sorted by element."""
    if not x:
        return None
    t = sum(x.values())
    k = tuple(sorted((e, int((1000 * v / t * 2 + 1) // 2)) for e, v in x.items()))
    k = tuple((e, n) for e, n in k if n > 0)
    return k or None


def is_alloy(k, least=3, most_nonmetal=333):
    """At least three elements, at most a third of the atoms are nonmetals (carbides, oxides and hydrides are no alloys)."""
    return k is not None and len(k) >= least and sum(n for e, n in k if e in NONMETALS) <= most_nonmetal


def name(k):
    return "".join(f"{e}{n / 10}" for e, n in k)


def lot(k, what, n):
    """Number from 0 to n-1 that depends on nothing but the alloy and the purpose."""
    return int(hashlib.sha256((what + name(k)).encode()).hexdigest(), 16) % n


def first_half(k):
    return lot(k, "", 2) == 0


def exchanged(a, b):
    """Percent of the atoms that must be exchanged to turn one alloy into the other."""
    a, b = dict(a), dict(b)
    sa, sb = sum(a.values()), sum(b.values())
    return float(50 * sum(abs(Fraction(a.get(e, 0), sa) - Fraction(b.get(e, 0), sb)) for e in set(a) | set(b)))


def near_twins(keys, most=1.0):
    """For every alloy the others of the same elements with at most one percent of the atoms exchanged."""
    family, near = collections.defaultdict(list), collections.defaultdict(set)
    for k in sorted(keys):
        family[tuple(e for e, _ in k)].append(k)
    for members in family.values():
        for i, a in enumerate(members):
            for b in members[i + 1:]:
                if exchanged(a, b) <= most + 1e-9:
                    near[a].add(b)
                    near[b].add(a)
    return near
