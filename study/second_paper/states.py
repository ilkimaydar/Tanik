"""Words for processing -> kind of processing.

cast    melted and cast, nothing after it
heat    cast, then annealed, homogenized, aged or worked
powder  powder metallurgy, additive manufacturing, spraying or cladding
film    sputtered, evaporated or plated layers
None    not said"""
import re

NO = r"(?:none|no|n/?a|not \w+(?: \w+)?|nil|null|unknown|unspecified|-|0|false)"
EMPTY_PAIR = re.compile(rf"\b[\w ]+\s*[:=]\s*{NO}\s*(?=[;,|]|$)")
MIXING = re.compile(r"melt\w*(?: and| &|,)? homogeni\w*|homogeni\w* (?:was |is )?(?:ensured|achieved|improved|obtained|guaranteed)? ?(?:by|through|via) [^.;,|]*(?:melt|flip|turn)\w*|(?:re-?melt|flip|turn|melted|repeat|repetition|times)[^.;,|]*?homogen\w*|(?:to|for)\s+(?:\w+\s+){0,3}(?:chemical|compositional|better|good|ensure|improv\w*|achiev\w*|promot\w*|guarantee|obtain)?\s*(?:\w+\s+){0,2}homogene\w*|homogene(?:ity|ous)")
FILM = re.compile(r"sputter|magnetron|thin[- ]film|\bfilms?\b|\bpvd\b|\bcvd\b|evaporat|electro-?(?:deposit|plat)|pulsed laser deposit|\bpld\b|atomic layer|molecular beam|cathodic arc|ion plating")
POWDER = re.compile(r"powder|sinter|\bsps\b|\bfast\b|spark[- ]plasma|mechanical(?:ly)?[- ]alloy|ball[- ]?mill|\bmill(?:ed|ing)\b|\bma\b|\bas-ma\b|\bslm\b|selective laser|selective electron|l-?pbf|\bpbf\b|laser[- ]?(?:beam )?(?:powder|melt|metal dep|engineered|clad|direct|additive|solid)|"
                    r"\blaser|\bld?ed\b|\blam\b|\blpd\b|\bldmd\b|\bdmd\b|\bslmed\b|\bspsed\b|\bas-sps|\bas-slm|\bas-?built\b|\bas-?printed\b|\bas-?clad|\bpaam\b|\bdip\w*\b|\bsebm\b|\bspray|as-?atomi|additive|3d[- ]?print|\bam(?:ed)?\b|am-ded|\bded\b|directed energy|\blmd\b|\blens\b|\blaam\b|electron beam (?:melting|powder)|\be-?pbf\b|\bebm\b|\bwaam\b|wire[- ]arc|binder jet|clad|coating|hvof|thermal spray|plasma spray|cold spray|hot[- ]?press|\bhp\b|self-propagating|\bshs\b|gas[- ]atomi|cryomill")
HEAT = re.compile(r"anneal|homogeni[sz]|\bag(?:ed|ing|eing)\b|age[- ]harden|solution|solutioni|\bst\b|heat[- ]?treat|\bht\b|temper(?:ed|ing)\b|recrystalli|\broll|cold[- ]?work|hot[- ]?work|\bcr\d*\b|\bhr\b|forg|extru|swag|drawn|drawing|\bhpt\b|high[- ]pressure torsion|\becap\b|deform|"
                  r"\bhip(?:p?ed|d)?\b|\d+hip\b|\bhomo\b|\bsta\b|\b\d{3,4}a\b|\ba\d{3,4}\b|\bage\d+|\bht\d+|\bt[4-8]\b|\bpda\b|\bfc\b|\ban\b(?= *$)|\bcra\b|\bcrsa\b|\b(?:na|da|oa|ua)\b|\d%?\s*(?:thickness |rolling )?reduction|hot isostatic|thermo-?mechanic|normali[sz]|\bwq\b|water[- ]quench|\bpost[- ]|friction stir|\bfsp\b|wrought|\d\s*°?\s*c\s*(?:/|for|x|×|-|,)?\s*\d+\s*(?:h|min|d)\b|\d\s*k\s*(?:/|for|x|×|-|,)?\s*\d+\s*(?:h|min|d)\b|\b\d+\s*(?:h|min|days?)\b.*\b\d{3,4}\s*°?\s*[ck]\b")
TREATED = re.compile(r"anneal|homogeni[sz]|\bag(?:ed|ing|eing)\b|age[- ]harden|solution(?:i[sz]| heat| treat| anneal|ing)|heat[- ]?treat|temper(?:ed|ing)\b|recrystalli|\broll(?:ed|ing)\b|cold[- ]?work|hot[- ]?work|\bforg(?:ed|ing)\b|extru|swag|(?:wire|hot|cold)[- ]draw|\bhpt\b|high[- ]pressure torsion|post[- ](?:synthesis |weld )?treat|\d{3,4}\s*°?\s*[ck]\s*(?:/|for|x|×|,)\s*\d+(?:\.\d+)?\s*(?:h\b|hrs?\b|hours?|days?)|\b\d+(?:\.\d+)?\s*(?:h|hrs?|hours?|days?) (?:at|@) \d{3,4}|\becap\b|"
                     r"severe plastic|(?:hot|cold|cryogenic|warm|compression) deformation|hot compress|\bhip(?:p?ed|d)?\b|hot isostatic|thermo-?mechanic|normali[sz]|friction stir|\bfsp\b|wrought")      # words that say it in full, for running text
SPUN = re.compile(r"(?:(?:single|twin|double|one|copper|cooled)[- ]?roll(?:er|s)?|\broll(?:er)?)[- ]?(?:melt[- ]?)?(?:spin\w*|spun|quench\w*|cast\w*|solidif\w*)?(?=\W)|melt[- ]?(?:spin\w*|spun)")
CHEMICAL = re.compile(r"solution[- ](?:phase|based|combust|process|synth|precip)|aqueous|sol-?gel|solvothermal|hydrothermal|wet[- ]chem|one-pot|polyol|co-?reduction|co-?precipit|colloid|electro-?chemic|electroly|molten salt|thermal shock|carbothermal|impregnat|gas condens|arc[- ]discharge|pyroly")
CAST = re.compile(r"cast|arc[- ]?furnace|suspension furnace|melt|levitation|suction|bridgman|directional|ingot|solidif|copper mou?ld|\bbutton|float[- ]zone|\bac\b|quench|induction|crystal growth|czochralski")


def read_state(text, bare=True):
    """Free text on processing -> kind. A powder route stays a powder route when a heat treatment follows.
    With bare, short forms such as 'CR' and a lone temperature such as '1000 °C' count as a treatment, as in a column that names the state."""
    if text is None or not str(text).strip():
        return None
    s = " " + re.sub(r"\s+", " ", re.sub(r"\bCr\b", " ", str(text)).lower().replace("–", "-").replace("º", "°").replace("_", " ")) + " "      # Cr is an element, CR cold rolled
    s = EMPTY_PAIR.sub(" ", s)
    s = re.sub(rf"\b(?:no|without|not)\s+(?:\w+\s+){{0,3}}?(?:anneal|heat|homogeni|post|treat|roll|ag(?:ed|ing)|further)\w*(?:\s+treat\w*)?", " ", s)
    s = SPUN.sub(" melt ", MIXING.sub(" ", s))
    if re.fullmatch(rf"\s*{NO}\.?\s*", s):
        return None
    if FILM.search(s):
        return "film"
    if POWDER.search(s):
        return "powder"
    if CHEMICAL.search(s):
        return None
    if (HEAT if bare else TREATED).search(s):
        return "heat"
    if CAST.search(s):
        return "cast"
    return "heat" if bare and re.search(r"\b\d{3,4}\s*(?:°\s*c|k)\b", s) else None


def _treated_by_time(rest):
    """True if the parameters of a melting route hold a time and a temperature that belong to a treatment and not to the melt."""
    t = str(rest).lower().replace("–", "-").replace("_", " ").replace("several hours", "3 hours")
    hours = [float(a) * {"d": 24, "h": 1, "m": 1 / 60, "k": 1 / 3.6}[u[0]] for a, u in re.findall(r"(?:time|duration)\w*\s*[:;]\s*[^\d;]{0,20}?(\d+(?:\.\d+)?)(?:\s*(?:-|to|,|and|or)\s*\d+(?:\.\d+)?)*\s*(h\b|hrs?\b|hours?|days?|min\b|mins\b|minutes?|ks\b)", t)]
    heat = []
    for v, u in re.findall(r"temperature\w*\s*[:;]\s*[^\d;]{0,20}?(\d{3,4})\s*(k\b)?", t):
        heat.append(int(v) - (273 if u or (int(v) % 100 in (73, 23) and int(v) >= 573) else 0))
    longest, lowest = max(hours, default=0), min(heat, default=None)
    if lowest is None:
        return longest >= 2
    return longest >= 5 or longest >= .5 and lowest <= 1350 or longest >= 1 / 6 and lowest <= 1250


def read_route(method, rest=""):
    """Method and parameters apart: the method decides on films and powder, a later heat treatment may stand among the parameters.
    A guessed method says nothing."""
    m = str(method or "")
    if GUESSED.search(m) or CHEMICAL.search(m.lower()) and not POWDER.search(m.lower()):
        return None
    kind = read_state(m, False)
    if len({read_state(x, False) for x in re.split(r"(?i)\bor\b", m)} - {None}) > 1:                 # "arc melting or powder metallurgy" is a guess
        return None
    if kind in ("film", "powder", "heat"):
        return kind
    more = read_state(rest, False)                                                            # here a temperature may be the one of the melt
    if kind == "cast":
        return "heat" if more == "heat" or _treated_by_time(rest) else "cast"
    return more or ("heat" if not names_a_route(m) and _treated_by_time(rest) else None)


GUESSED = re.compile(r"(?i)\b(?:likely|assum\w+|probabl[ey]|presumabl[ey]|inferred|typical\w*|similar)\b")
SIMULATED = re.compile(r"as[- ]modell?ed|^modell?ed|phase formation rules|embedded[- ]atom|potentials?\b|cahn-hilliard|cluster expansion|percolation|analytical|\bmd\b|\bmc\b|theor|calculat|simulat|\bdft\b|density functional|first[- ]principles|ab[- ]?initio|calphad|thermo-?calc|molecular dynamics|monte carlo|machine learning|phase[- ]field|predict|comput|\bsqs\b|\bcpa\b|emto|modeling|modelling|\bvasp\b")
MADE = re.compile(r"experim|synthes|fabricat|\bboth\b|combin|process|prepared|produc")


def is_experiment(kind, method):
    """True unless an answer speaks of a calculation only."""
    k, m = str(kind or "").lower(), str(method or "").lower()
    if MADE.search(k):
        return not (SIMULATED.search(m) and "theor" not in k and read_state(m) is None)
    if SIMULATED.search(k):
        return False
    return not SIMULATED.search(m) if m.strip() else True


def names_a_route(method):
    """True if the text names a way of making the alloy: neither silence nor a guess nor a calculation."""
    m = str(method or "").lower()
    silent = re.search(r"\bnot\b.{0,20}\b(?:stated|specified|mentioned|given|provided|detailed|described|available|applicable|clear)|\bn/?a\b|\bnone\b|\bunknown\b|unspecified", m)
    return bool(re.search(r"[a-z]", m)) and not silent and not GUESSED.search(m) and not (SIMULATED.search(m) and read_state(m, False) is None)
