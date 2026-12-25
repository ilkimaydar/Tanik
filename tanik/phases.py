"""Words for phases -> what a report says.

f  fcc family: face-centred cubic solid solution (A1) and its ordered form L1_2
b  bcc family: body-centred cubic solid solution (A2) and its ordered form B2
x  a further phase: hexagonal, Laves, sigma, carbides, other compounds, martensite, amorphous
A report is the set of these letters. None means that the text names no phase, or that it only guesses one."""
import re

GREEK = dict(zip("αβγδεϵζηθκλμµπστφχψω", "alpha beta gamma delta epsilon epsilon zeta eta theta kappa lambda mu mu pi sigma tau phi chi psi omega".split()))
GUESS = re.compile(r"\b(?:likely|probabl[ey]|presumabl[ey]|assum\w+|inferred|expected|possibl[ey]|potential(?:ly)?|typical(?:ly)?|may|might|could|hypothe\w+|speculat\w+|var(?:y|ies|ious|iable)|e\.g|depend(?:s|ing)?)\b")
SILENT = re.compile(r"\bno(?:t|n)?[- ](?:found|specified|mentioned|given|stated|provided|detailed|determined|detected|reported|available|applicable|identified|explicit\w*|clear\w*|fully|known)\b[^.;,+/]*|\bn/?a\b|\bnone\b|\bnull\b|\bunspecified\b")
DENIED = re.compile(r"\b(?:no|without|absence of|free (?:of|from)|neither|nor|not|rather than|instead of|lack of|disappearance of|suppress\w*|eliminat\w*|avoid\w*)\b[^.;,()]*")
SPLIT = re.compile(r"\s*(?:\+|/(?!mmc|mnm|mmm|mcm|ncm|nmm|m\b)|,|;|&|\||\n|\band\b|\bplus\b|\bwith\b|\bwithin\b|\bin\b|\bcontaining\b|\bon\b|\binside\b|\balong\b|\bfrom\b|\bto\b)\s*")
COMPOUND = re.compile(r"laves|\bc1[45]\b|\bc36\b|mgzn2|mgcu2|mgni2|\bsigma\b|\bmu\b|\bchi\b|carbid|nitrid|borid|silicid|oxid|hydrid|phosphid|sul(?:f|ph)id|carbonitrid|\bm(?:23)?c6?\b|\bm\d+(?:c|b|n|si)\d*\b|nacl|rock ?-?salt|halite|spinel|perovskite|fluorite|garnet|"
                      r"rutile|corundum|pyrochlore|bixbyite|wurtzite|zinc ?blende|heusler|\bl21\b|\bd0\w+|\bd8\w*|amorph|glass|non-?crystalline|martensit|quasi-?crystal|icosahedral|decagonal|approximant|alpha-?mn|beta-?mn|gamma-?brass|\ba1[235]\b|\bl10\b|\bc11b\b|"
                      r"\bb(?:1|19|33|32|20|27|35|82|8|11|42|52)\b|\be21\b|\be93\b|\bc(?:1|16|22|32|40|49|54)\b|\b(?:ti|zr|hf|mg|cu|nb)2ni\b|\b9r\b|\b18r\b|lpso|long[- ]period|topologically (?:close|dense)|\btcp\b|\b[rgtozhpqi][- ]phase\b|\b(?:hp|hr|op|oc|oi|tp)\d+\b|gamma[- ]?tial|graphite|diamond|gammadoubleprime|gamma ?double ?prime|\bfd-?3m\b|\bim\b(?!-?3m)|\bimc\b")
OTHER = re.compile(r"\bd?hcp|hexagonal|\ba3\b|\bepsilon\b|\beta\b|\btheta\b|\bkappa\b|\btau\b|\bomega\b|\bzeta\b|\blambda\b|\bphi\b|\bpsi\b|orthorhombic|orthogonal|tetragonal|\bbct\b|\bfct\b|monoclinic|triclinic|rhombohedral|trigonal|"
                   r"\b(?:p6_?3|p-?6|p4_?2|p4/|p-?3|r-?3|i4/|i-?43m|f-?43m|p-?43|pnma|pbnm|cmcm|cmc|c2/m|p2_?1|fddd|immm|pm-?3n|ia-?3|i4_?1|p4_?1|p4_?3)|alpha ?2\b|\bother\b")
FCC = re.compile(r"fcc|face[- ]?cent(?:ere|re)d[- ]?cubic|cubic close[- ]?packed|\bccp\b|\ba1\b|\bl12\b|gammaprime|gamma ?prime|austenit|cu3au|\bfm-?3m\b")
BCC = re.compile(r"bcc|body[- ]?cent(?:ere|re)d[- ]?cubic|\ba2\b|\bb2\b|ferrit|cscl|\bim-?3m\b")
VAGUE = re.compile(r"intermetallic|precipitat|\bsec\b|second(?:ary)? phase|third phase|(?:minor|impurity|additional|extra|unknown|unidentified|other) (?:\w+ )?(?:phase|compound|peak)|\bunknown compound|\bcompounds?\b|inclusion")
WORDS_L12 = re.compile(r"\(?(?:Ni|Co)(?:\s*,\s*(?:Ni|Co|Fe|Cr|Cu|Mn))*\)?_?3\s*\(?(?:Al|Ga|Ge)\b(?:\s*,\s*(?:Al|Ti|Ta|Nb|Ga|Cr|V|W|Mo|Si))*\)?|\(?(?:Ni|Co)(?:\s*,\s*(?:Ni|Co|Fe|Cr|Cu|Mn))*\)?_?3\s*\(\s*Ti\s*,\s*Al\s*\)|Al3Sc|Cu3Au|Co3Ti\b")
WORDS_B2 = re.compile(r"\(\s*(?:Ni|Co|Fe|Cu|Mn|Al)(?:\s*,\s*(?:Ni|Co|Fe|Cu|Mn|Al|Cr))*\s*\)\s*\(?Al(?:\s*,\s*(?:Ti|Cr|Mn|Fe))*\)?(?![\dA-Za-z])|AlFe0?\.23Ni0?\.77|(?<![A-Za-z\d])(?:NiAl|AlNi|CoAl|AlCo|FeAl|AlFe|RuAl|NiTi|TiNi|CoTi|TiCo|FeTi|TiFe|CuZn|AuCd)(?![\dA-Za-z,)])")
NO_PHASE = re.compile(r"twin|dislocation|stacking fault|\bdefect|shear|grain bound|\bkink|micro-?band|\bcrack|short-range|cluster(?:s|ing)\b|substructure|\bsro\b|\bcsro\b|\bpores?\b|texture")
TEST = r"(?:deformation|compression|tension|tensile|strain(?:ing)?|stress(?:ing)?|load(?:ing)?|irradiation|oxidation|corrosion|hydrogen\w*|test(?:s|ing)?|(?:nano-?)?indentation|fatigue|cyclic|cycling|wear|sliding|friction|shock|impact|shear(?:ing)?|immersion|creep)\b"
LATER = re.compile(r"(?:deformation|strain|stress|pressure|irradiation|tensile|compression|hydrogen|fatigue|shock|indentation|wear|friction)[- ](?:induced|driven|assisted)(?! (?:\w+ )?twin)|"
                   r"(?:formed|forms|forming|appear\w*|generated|transform\w*|precipitated|nucleated|observed|produced|found|detected|developed) (?:[\w-]+ ){0,5}?(?:after|during|upon|under|by|due to|via|through|because of) (?:[\w-]+ ){0,3}?" + TEST + r"|\bpost-(?:oxidation|deformation|test|irradiation|mortem)|"
                   r"(?:at|near|in) (?:the )?fractured?\b|oxid(?:e|ation) (?:scale|film|layer)|surface oxide|passive film|corrosion product|wear surface|worn surface")          # what a test or a surface reaction produced
MADE = re.compile(r"\b(?:single|primary|main|matrix|parent|initial\w*|original\w*|stable|retained|before|as-\w+|twin\w*)\b")            # the phase was there before the test
DEFECT = re.compile(r"\blocks?\b|lomer|stacking fault|dislocation|\btwin|shear band|planar defect|antiphase|\bcracks?\b|\bpores?\b|short-range|\bc?sro\b")
REGION = re.compile(r"\b(?:regions?|areas?|zones?|(?:inter-?)?dendrit\w*|segregat\w*|layers?|domains?|structures?|nano-?structures?|spinodal\w*)\b")
THING = re.compile(r"precipitat|particle|\bphases?\b|inclusion|intermetallic|compound|eutectic|needle|plate|\brods?\b|\blath|cuboid|spher")
AREA = re.compile(r"\beutectic (?:area|region|zone|structure|microstructure)")
UNSAID = frozenset("?")                                                                       # a phase of the alloy whose structure is not told
PLACE = re.compile(r"\b(?:within|in|inside|from|at|along|throughout|on|between|around|near|(?:co-?exist\w*|co-?precipitat\w*|interfaces?|relation(?:ship)?s?|\w*coheren\w*|together|associated|mixed|alternat\w*|surrounded) (?:with|by|to))\b")
TOKEN = re.compile(r"(?<![A-Za-z\d])((?:M|[A-Z][a-z]?)[\d.]*(?:[A-Z][a-z]?[\d.]*)+)(?![A-Za-z\d])")
ELEMENT = re.compile(r"([A-Z][a-z]?)([\d.]*)")
METALLOID = set("C N O B Si P S H F Cl Se Te".split())
ELEMENTAL = dict({e: "f" for e in "Al Cu Ni Ag Au Pt Pd Pb".split()}, **{e: "b" for e in "Cr Mo W V Nb Ta".split()}, **{e: "x" for e in "Ti Zr Hf Mg Zn Co Bi Sn Si C O Mn Y Sc Gd Nd La B Re Ru".split()})
KNOWN = set("H He Li Be B C N O F Na Mg Al Si P S Cl K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te Ba La Ce Pr Nd Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Pb Bi M".split())


def _formulas(text):
    """Letters for formulas of compounds in the text: Cr23C6 -> x, Ni3Al -> f, NiAl -> b. Formulas of alloys say nothing about the lattice."""
    out, t = set(), re.sub(r"(?i)\b(?:fcc|bcc|hcp|bct|fct|dhcp|sps|xrd|tem|sem|hea|mea|edm)[\w#']*", " ", text)
    if WORDS_L12.search(t):
        out.add("f")
        t = WORDS_L12.sub(" ", t)
    if WORDS_B2.search(t):
        out.add("b")
        t = WORDS_B2.sub(" ", t)
    t = re.sub(r"\(\s*([A-Z][a-z]?)(?:\s*,\s*[A-Z][a-z]?)+\s*\)", r"\1", t)                 # (Cr,Fe)23C6 -> Cr23C6
    t = re.sub(r"(?<=[A-Za-z])[xyz](?=[A-Z]|\b)(?<![A-Z][xyz]x)", "2", t)                      # AlxZry, VCx
    for token in TOKEN.findall(t):
        parts = ELEMENT.findall(token)
        if any(e not in KNOWN for e, _ in parts) or len(parts) > 3 or (token.isupper() and token.isalpha() and token not in ("WC", "VC", "VN", "BN", "WB", "VB")):
            continue
        n = [float(v) if v.strip(".") else 1.0 for _, v in parts]
        light = sum(v for (e, _), v in zip(parts, n) if e in METALLOID) / sum(n)
        if light >= .2 or parts[0][0] == "M":
            out.add("x")
        elif all(v == int(v) and v < 30 for v in n) and max(n) >= 2 and sum(n) <= 40:
            out.add("x")
    return out


def _light(formula, most=4, least=.2):
    """Carbides, nitrides, oxides, borides and silicides by their formula."""
    text = re.sub(r"(?i)\b(?:fcc|bcc|hcp|bct|fct|dhcp)[\w'’#]*|\s*ss\b", " ", re.sub(r"(?<=[)\]a-z])SS\b", " ", str(formula)))      # FCC is no compound of fluorine and carbon, SS a solid solution
    for token in TOKEN.findall(re.sub(r"\(\s*([A-Z][a-z]?)(?:\s*,\s*[A-Z][a-z]?)+\s*\)", r"\1", text)):
        parts = ELEMENT.findall(token)
        n = [float(v) if v.strip(".") else 1.0 for _, v in parts]
        if len(parts) <= most and sum(v for (e, _), v in zip(parts, n) if e in METALLOID) / sum(n) >= least:
            return True
    return False


def normal(text):
    """Lower case, Greek letters as words, one spelling for the usual symbols."""
    s = str(text).replace("−", "-").replace("–", "-").replace("’", "'").replace("′", "'").replace("″", "''").replace("̅", "").replace("̄", "").replace("²", "2").replace("³", "3")
    s = re.sub(r"\$|\\mathrm|\\text|[{}]|</?su[bp]>", "", s)
    s = re.sub(r"\\(alpha|beta|gamma|delta|epsilon|eta|theta|kappa|mu|sigma|chi|omega|tau)", r"\1", s)
    s = "".join(f" {GREEK[c]}" if c in GREEK else c for c in s)
    s = s.translate(str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")).lower()
    s = re.sub(r"\b([abcdel])\s?(\d)\s?_\s?(\d+)\b", r"\1\2\3", s)                          # L1_2 -> l12, D0_19 -> d019
    s = re.sub(r"\bl1\s2\b", "l12", s)
    s = re.sub(r"\b(l12|b2)(?:ⅱ|ⅰ|ⅲ|ii|i|iii)\b", r"\1", s)
    s = re.sub(r"\b([abcdel]\d+)_(?=\w)|(?<=[a-z\d])_(?=[abcdl]\d)", lambda m: (m.group(1) or "") + " ", s)
    s = re.sub(r"\bgamma\s*(?:''|\"|-double-?prime|_double_?prime| double prime)", " gammadoubleprime ", s)
    s = re.sub(r"\bgamma\s*(?:'|[-_ ]prime)", " gammaprime ", s)
    return re.sub(r"[ \t]+", " ", s).strip()


def _lattice_family(alloy):
    """What a lone Greek letter means depends on the alloy: alpha and gamma are other lattices in titanium than in iron."""
    x = dict(alloy or {})
    t = sum(x.values()) or 1
    return {"early": sum(x.get(e, 0) for e in ("Ti", "Zr", "Hf", "Sc", "Mg", "Y")) / t, "light": (x.get("Al", 0) + x.get("Cu", 0)) / t, "tial": min(x.get("Ti", 0), x.get("Al", 0)) / t}


def _one(phrase, alloy):
    """One phase, described by one phrase in normal spelling."""
    p = " " + phrase + " "
    if COMPOUND.search(p):
        return {"x"}
    out = set()
    fam = _lattice_family(alloy)
    if OTHER.search(p):
        out.add("x")
    if FCC.search(p):
        out.add("b" if "austenit" in p and fam["early"] > .3 else "f")
    if BCC.search(p):
        out.add("b")
    if not out:
        g = re.search(r"\b(alpha|beta|gamma|delta)\b[- ']*([a-z]{0,2}(?![a-z]))?(\d?)", p)
        if g:
            letter, el, digit = g.groups()
            if digit or (el in ("mg", "ti", "zr", "hf", "co", "mn", "si") and letter == "alpha") or "'" in p:
                out.add("x")
            elif letter == "alpha":
                out.add("f" if el in ("al", "cu", "ni", "ag") else "b" if el in ("fe", "cr", "w", "mo") else "x" if fam["early"] > .4 else "f" if fam["light"] > .5 else "b")
            elif letter == "beta":
                out.add("x" if el in ("mn", "sn") else "b")
            elif letter == "gamma":
                out.add("x" if fam["tial"] > .3 else "f")
            else:
                out.add("x")
    return out


def _items(text):
    """Items of a list, separated outside of brackets."""
    out, depth, part = [], 0, ""
    for piece in re.split(r"([()\[\]]|\+|,|;|/(?!mmc|mnm|mmm|mcm|m\b)|&|\band\b)", text):
        depth += (piece in ("(", "[")) - (piece in (")", "]"))
        if depth <= 0 and re.fullmatch(r"\+|,|;|/|&|and", piece or ""):
            out.append(part)
            part = ""
        else:
            part += piece or ""
    return [x.strip() for x in out + [part] if x.strip()]


def _named_by_element(raw):
    """Items of a list that are the symbol of an element, such as Ag in 'FCC, BCC, Ag', or a phase known only by what it is rich in."""
    out, items = set(), _items(raw)
    if len(items) < 2:
        return out
    for x in items:
        x = re.sub(r"\((?:s|matrix|eutectic|primary|precipitates?|spherical particles)\)", "", x).strip()
        if re.search(r"(?i)fcc|bcc|hcp|\bb2|l12|\ba[12]\b", x):
            continue
        m = re.fullmatch(r"\(?([A-Z][a-z]?)\)?", x)
        if m and m.group(1) in ELEMENTAL:
            out.add(ELEMENTAL[m.group(1)])
        m = re.fullmatch(r"(?:minor |fine )?\(?([A-Z][a-z]?)(?:[-/, ]*[A-Z][a-z]?)*\)?[- ]?(?:rich|enriched)(?: (?:phases?|precipitates?|particles?))?", x)
        if m and m.group(1) in KNOWN:
            out.add("f" if m.group(1) == "Cu" else "x")
        if re.fullmatch(r"(?i)unknown|unidentified|others?", x):
            out.add("x")
        parts = ELEMENT.findall(x) if re.fullmatch(r"(?:[A-Z][a-z]?\d*\.?\d*)+", x) else []        # the composition of a further phase, such as Co14.2Cr2.7Y2
        if len(parts) > 1 and any(n for _, n in parts) and not WORDS_L12.search(x) and not WORDS_B2.search(x) or x in ("TiAl", "AlTi"):
            out.add("x")
    return out


def read_phases(text, alloy=None):
    """Free text of a table, such as 'FCC + B2 + Cr-rich sigma' -> frozenset of letters or None."""
    if text is None or str(text).strip().lower() in ("", "nan", "none", "null", "-", "n/a"):
        return None
    raw = str(text)
    low = normal(raw)
    if GUESS.search(low):
        return None
    low = DENIED.sub(" ", SILENT.sub(" ", low))
    out = _formulas(re.sub(r"</?su[bp]>|[$_{}]", "", raw.translate(str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")))) if low.strip() else set()
    low = re.sub(r"\b(fcc|bcc|hcp)\d?\s*-\s*(?=(?:l12|b2|a2|hcp|bcc|fcc|mc|m\d|martensit|mu|sigma|laves|carbid|oxid|amorph)\b)", r"\1 + ", low)
    vague = False
    for phrase in SPLIT.split(re.sub(r"[()\[\]'\"]", lambda m: " " if m.group() in "()[]\"" else m.group(), low)):
        if not phrase.strip():
            continue
        choice = {frozenset(_one(c, alloy)) for c in re.split(r"\bor\b", phrase) if c.strip()}
        if len(choice - {frozenset()}) > 1:                                                  # "fcc or bcc" is a guess
            return None
        got = _one(phrase, alloy)
        vague |= not got and bool(VAGUE.search(phrase))
        out |= got
    out |= _named_by_element(raw)
    if vague and not (re.search(r"intermetallic|precipitat", low) and out & {"x"}) and not _formulas(raw):
        out.add("x")
    return frozenset(out) or None


def _outside(text):
    """A guess in brackets does not touch what stands before them: 'M5Si3 (likely P63/mcm)' is M5Si3, but 'FCC (likely)' is a guess."""
    inside = " ".join(re.findall(r"\(([^)]*)\)", text))
    if GUESS.search(inside) and re.sub(GUESS, "", inside).strip():
        return re.sub(r"\([^)]*\)", " ", text)
    return text


def _listed(text):
    """Parts of a list, separated outside of brackets."""
    out, depth, part = [], 0, ""
    for piece in re.split(r"(\(|\)|\+|,|;|&|\band\b|\bwith\b|\bin\b|/(?!mmc|mnm|mmm|mcm|m\b))", text):
        depth += (piece == "(") - (piece == ")")
        if depth <= 0 and re.fullmatch(r"\+|,|;|&|and|with|in|/", piece or ""):
            out.append(part)
            part = ""
        else:
            part += piece or ""
    return [x for x in out + [part] if x.strip()]


def _choices(text, alloy):
    """Different readings joined by 'or'."""
    return {frozenset(_one(c, alloy)) for c in re.split(r"\bor\b", text) if c.strip()} - {frozenset()}


def read_entry(phase, alloy=None):
    """One phase of a structured answer: {'structure': ..., 'space_group': ..., 'phase_type': ..., 'chemical_formula': ..., 'details': ...}.
    None if the entry is no phase of the alloy as made (twins, defects, what a test produced); UNSAID if its structure is not told or only guessed."""
    if not isinstance(phase, dict):
        return read_phases(phase, alloy)
    low = {str(k).lower().replace(" ", "_"): v for k, v in phase.items()}
    get = lambda *names: " ".join(str(low[n]) for n in names if low.get(n) not in (None, "", [], {}))
    structure, group, kind, state, formula, details = get("structure", "crystal_structure", "phase", "name", "phase_name"), get("space_group"), get("phase_type", "type", "nature"), get("crystallographic_state", "state"), get("chemical_formula", "formula"), get("details", "description", "notes")
    s, k, d = _outside(normal(structure)), normal(kind + " " + state), DENIED.sub(" ", SILENT.sub(" ", normal(details)))
    first = re.split(r"[.;]", d)[0]
    head = PLACE.split(first)[0]                                                               # the phase itself, not the matrix in which it lies
    if NO_PHASE.search(k) and not k.startswith("solid solution") or LATER.search(k + " " + s) or LATER.search(first) and not MADE.search(first):
        return None
    if not re.sub(r"[^a-z]", "", s + k + normal(formula) + d):
        return None
    if GUESS.search(s):
        return UNSAID
    s = DENIED.sub(" ", SILENT.sub(" ", s))
    if re.search(r"amorph|glass|non-?crystalline", s + " " + k) and not re.search(r"\bin (?:an )?amorph", s):
        return frozenset("x")
    if re.search(r"\bc?sro\b|short-range order", s + " " + first) and not THING.search(first):
        return None
    if re.search(r"heusler|\bhh\b", s + " " + first) or _light(formula, 2, .2) or _light(formula, 3, .4):       # a carbide stays one, also where it is called a solid solution
        return frozenset("x")
    solid = "solid solution" in k and "intermetallic" not in k
    parts = _listed(s)
    if len(parts) > 1 and sum(bool(_one(x, alloy)) for x in parts) > 1:                        # several phases under one name
        if any(len(_choices(x, alloy)) > 1 for x in parts):
            return UNSAID
        return frozenset().union(*[_one(x, alloy) for x in parts])
    own = set() if solid else _formulas(formula) | _formulas(structure)
    if not solid and re.search(r"\bl12\b|gammaprime|cu3au", s + " " + head):
        return frozenset("f")
    if not solid and re.search(r"\bb2\b|cscl", s + " " + head):
        return frozenset("b")
    if not solid and _one(s, alloy) in ({"f"}, {"b"}) and re.match(r"pm-?3m|221", re.sub(r"[\s_]", "", normal(group))) and not COMPOUND.search(" " + s + " " + k + " " + first + " ") and not _light(formula):
        return frozenset(_one(s, alloy))                                                      # an ordered lattice: L1_2 or B2 by other words
    if "x" in own or COMPOUND.search(" " + s + " ") or COMPOUND.search(" " + k + " ") or (not solid and COMPOUND.search(" " + first + " ")):
        return frozenset("x")
    if len(_choices(s, alloy)) > 1:
        return UNSAID
    got = _one(s, alloy) if s.strip() else set()
    if got == {"b", "f"} and re.search(r"\bb2\b", s):
        got = {"b"}
    if got:
        return frozenset(got)
    g = _outside(normal(group))
    g = "" if GUESS.search(g) or SILENT.search(g) or re.search(r"\bor\b|,|\band\b", g) else re.sub(r"[\s_]", "", g)
    if re.search(r"pm-?3m|^221", g):
        return frozenset("f") if re.search(r"\bl12\b|gammaprime|cu3au|fcc", d + " " + s) or own == {"f"} else frozenset("b")
    if re.search(r"fm-?3m|^225", g):
        return frozenset("f") if solid or own != {"b"} else frozenset("b")
    if re.search(r"im-?3m|^229", g):
        return frozenset("b")
    if re.search(r"[a-z]", g) and re.search(r"\d|/", g):
        return frozenset("x")
    if own:
        return frozenset(own)
    got = _one(first, alloy) if first.strip() and not GUESS.search(first) and len(_choices(first, alloy)) < 2 else set()
    if got and not (solid and got == {"x"} and not OTHER.search(" " + first + " ")):
        return frozenset(got)
    if DEFECT.search(s + " " + first) and not THING.search(first):
        return None
    if re.search(r"intermetallic|precipitat|second(?:ary)? phase|impurity|compound", s + " " + k) and not GUESS.search(first):
        return frozenset("x")
    return UNSAID if "solid solution" in k or not kind.strip() else None                      # a word for a shape, such as 'lamellar', is no phase


def read_precipitate(entry, alloy=None):
    """A precipitate is a further phase unless its description names one of the two families; an empty or denied entry is none."""
    if isinstance(entry, dict):
        low = {str(k).lower(): v for k, v in entry.items() if v not in (None, "", [], {}) and "method" not in str(k).lower()}
        name = " ".join(str(low.pop(k)) for k in ("chemical_formula", "formula", "type", "name", "phase_type", "nature") if k in low)
        rest = "; ".join(str(v) for v in low.values())
    else:
        name, rest = str(entry or ""), ""
    n, d = DENIED.sub(" ", SILENT.sub(" ", normal(name))), DENIED.sub(" ", SILENT.sub(" ", normal(rest)))
    if not re.sub(r"[^a-z]", "", n + d) or LATER.search(n + " " + d) or re.match(r"\W*(?:possibl[ey]|potential\w*|may\b|could\b)", d or n):
        return None
    t = n + " ; " + " ".join(PLACE.split(x)[0] for x in re.split(r"[;,.]", d))
    out = set()
    if re.search(r"\bl12\b|gammaprime", t):
        out.add("f")
    if re.search(r"\bb2\b|cscl", t):
        out.add("b")
    if COMPOUND.search(" " + t + " "):
        out.add("x")
    if out:
        return frozenset(out)
    if DEFECT.search(t) and not re.search(r"precipitat|particle", t):
        return None
    got = _formulas(name)
    if got:
        return frozenset("x" if "x" in got else got)
    got = _one(t, alloy)
    if len(got) == 1 or got == {"b", "f"}:
        return frozenset(got)
    if re.match(r"\W*cu\b(?!-?[a-z]*-?(?:ti|zr|al|mg))", n):
        return frozenset("f")
    return None if REGION.search(n + " " + d) and not THING.search(n + " " + d) or AREA.search(d) else frozenset("x")          # a region rich in some element is no phase


FOUR = ("F", "B", "D", "O")          # only fcc family, only bcc family, both, anything with a further phase
LATTICE = ("f", "b", "fb", "none")   # the same without a look at further phases
FURTHER = ("no", "yes")


def four(letters):
    return "O" if "x" in letters else {"f": "F", "b": "B", "bf": "D"}["".join(sorted(letters))]


def lattice(letters):
    return {"": "none", "f": "f", "b": "b", "bf": "fb"}["".join(sorted(set(letters) - {"x"}))]


def further(letters):
    return "yes" if "x" in letters else "no"


SCHEMES = {"four": (FOUR, four), "lattice": (LATTICE, lattice), "further": (FURTHER, further)}
