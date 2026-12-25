"""Readers of formulas, phases, processing and structured answers against cases with a known answer."""
import itertools
import json
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from second_paper import alloys, papers, phases, reports, sources, states

HEA = (("Al", 111), ("Co", 222), ("Cr", 222), ("Fe", 222), ("Ni", 222))
TITANIUM = (("Al", 60), ("Ti", 900), ("V", 40))
s = lambda g: "".join(sorted(g)) if g else None


def test_formulas():
    same = [("Al0.3CoCrFeNi", "Al7.0Co23.3Cr23.3Fe23.3Ni23.3"), ("CoCrFeMnNi", "Co20.0Cr20.0Fe20.0Mn20.0Ni20.0"), ("Co20Cr20Fe20Mn20Ni20", "Co20.0Cr20.0Fe20.0Mn20.0Ni20.0"),
            ("(CoCrNi)94Al3Ti3", "Al3.0Co31.3Cr31.3Ni31.3Ti3.0"), ("(TiZrNbHf)2Al", "Al11.1Hf22.2Nb22.2Ti22.2Zr22.2"), ("Al₀.₃CoCrFeNi", "Al7.0Co23.3Cr23.3Fe23.3Ni23.3"),
            ("AlxCoCrFeNi (x = 0.3)", "Al7.0Co23.3Cr23.3Fe23.3Ni23.3"), ("Fe-30Mn-10Co-10Cr", "Co10.0Cr10.0Fe50.0Mn30.0"), ("(CoCrFeNi)0.95Al0.05", "Al5.0Co23.8Cr23.8Fe23.8Ni23.8"),
            ("[(Fe0.5Co0.5)0.75B0.2Si0.05]96Nb4", "B19.2Co36.0Fe36.0Nb4.0Si4.8"), ("Al$_{0.5}$CoCrFeNi", "Al11.1Co22.2Cr22.2Fe22.2Ni22.2"), ("Nb25-Mo25-Ta25-W25", "Mo25.0Nb25.0Ta25.0W25.0"),
            ("Al0.25 Co1 Fe1 Ni1", "Al7.7Co30.8Fe30.8Ni30.8")]
    for f, n in same:
        assert alloys.name(alloys.key(alloys.read_formula(f))) == n, f
    for f in ("Al-Co-Cr-Fe-Ni", "Ti-6Al-4V (wt%)", "", "x", None, "AlXyz"):
        assert alloys.read_formula(f) is None, f
    for f in ("(TiZrHfNbTa)C", "(CoCrFeMnNi)3O4", "(TiZrHf)B2", "NiAl"):
        assert not alloys.is_alloy(alloys.key(alloys.read_formula(f))), f
    assert alloys.key({"A": 1}) and alloys.key(alloys.read_amounts({"Al": 20, "Co": "20", "Cr": "20 at.%", "Fe": 20, "Ni": 20})) == alloys.key(alloys.read_formula("AlCoCrFeNi"))
    a, b = (alloys.key(alloys.read_formula(f)) for f in ("HfMoNbTiZr", "MoNbTiVZr"))
    assert abs(alloys.exchanged(a, b) - 20) < 1e-9 and alloys.exchanged(a, a) == 0


def test_composition():
    """Name, formula and amounts of an entry -> composition, or None where it is not told."""
    n = lambda *x: (lambda k: alloys.name(k) if k else None)(alloys.composition(*x)[0])
    for x, w in [(("Fe47Mn28Co10Cr15", "CoCrFeMn"), "Co10.0Cr15.0Fe47.0Mn28.0"), (("Fe–27Mn–10Cr–10Co", "CoCrFeMn"), "Co10.0Cr10.0Fe53.0Mn27.0"), (("CoCrFeNi", "CoCrFeNi"), "Co25.0Cr25.0Fe25.0Ni25.0"), (("Random NiCoCr MEA", "NiCoCr"), "Co33.3Cr33.3Ni33.3"),
                 (("High-entropy Al2.5CoCrFeMnNi", "AlCoCrFeMnNi"), "Al33.3Co13.3Cr13.3Fe13.3Mn13.3Ni13.3"), (("AlCoCrFeNi2.1 (with Y doping)", "AlCoCrFeNi2.1"), "Al16.4Co16.4Cr16.4Fe16.4Ni34.4"), (("CrCoNi Medium-Entropy Alloy", "CrCoNi"), "Co33.3Cr33.3Ni33.3"), (("CoCrFeNi (CCFN)", "CoCrFeNi"), "Co25.0Cr25.0Fe25.0Ni25.0"),
                 (("TixVNbMoTa", "TiVNbMoTa"), None), (("(NbMoTaW)100-xVx", "NbMoTaWV", {e: 20 for e in ("Nb", "Mo", "Ta", "W", "V")}), None), (("Ti-Zr-Hf-Nb-Fe (x = 0.75)", "TiZrHfNbFe"), None), (("AlxCoCrFeNi (x = 0.3)", "AlCoCrFeNi"), "Al7.0Co23.3Cr23.3Fe23.3Ni23.3"), (("Alloy A1", "NbHfTiV"), None), (("Co-Mn-Fe", "CoMnFe"), None),
                 (("Alloy A1", "Nb40Hf20Ti20V20"), "Hf20.0Nb40.0Ti20.0V20.0"), (("TRIP-DP-HEA", "CoCrFeMn", {"Fe": 50, "Mn": 30, "Cr": 10, "Co": 10}), "Co10.0Cr10.0Fe50.0Mn30.0"), (("CoCrFeNiTiAl", "(CoCrFeNi)94Ti2Al4"), "Al4.0Co23.5Cr23.5Fe23.5Ni23.5Ti2.0"), (("CoCrFeMnNi_2", "CoCrFeMnNi"), "Co20.0Cr20.0Fe20.0Mn20.0Ni20.0"),
                 (("FeCoNiCrMnCu", "CoCrFeNiCrMnCu"), "Co16.7Cr16.7Cu16.7Fe16.7Mn16.7Ni16.7"), (("CoCrFeNiMo0.0", "CoCrFeNiMo"), "Co25.0Cr25.0Fe25.0Ni25.0"), (("Equiatomic Cr-Co-Ni alloy", "CrCoNi"), "Co33.3Cr33.3Ni33.3"), (("Nonequiatomic Ti-Zr-Hf-Nb-Ta", "TiZrHfNbTa"), None), (("CoCrNi-based alloy", "CoCrNi"), None),
                 (("Al1.0CoCrFeNi", "AlCoCrFeNi", {"Al": 1.0, "Co": 25, "Cr": 25, "Fe": 25, "Ni": 25}), "Al20.0Co20.0Cr20.0Fe20.0Ni20.0"), (("DyErGdHoTb", "DyErGdHoTb"), "Dy20.0Er20.0Gd20.0Ho20.0Tb20.0"), (("(FeCrNiCo)Al0.7Cu0.5+5vol%TiC", "AlCoCrFeNiTiC"), None), (("40Cr-25Co-35Ni", ""), "Co25.0Cr40.0Ni35.0"),
                 (("Ta-Mo-Cr-Ti-20Al", "TaMoCrTiAl"), None), (("", "CoCrFeNi"), None), (("CoCrFeNiAlX", "CoCrFeNiAl"), None), (("FeCrAlW_0.75", "FeCrAlW_0.75"), "Al26.7Cr26.7Fe26.7W20.0"), (("Al₀.₉CrCuFeMnNi_0.07", "Al₀.₉CrCuFeMnNi"), "Al15.3Cr16.9Cu16.9Fe16.9Mn16.9Ni16.9"),
                 (("(AlCoCrFeNi)84Co16", "Al0.84Co1.16Cr0.84Fe0.84Ni0.84"), "Al16.8Co32.8Cr16.8Fe16.8Ni16.8"), (("Ti-8Nb-2Fe-0.2O", "Ti8.0Nb2.0Fe0.2O"), "Fe2.0Nb8.0O0.2Ti89.8"), (("CoCrFeNi(TiNb)0.325", "CoCrFeNiTi0.1625Nb0.1625"), "Co23.1Cr23.1Fe23.1Nb3.8Ni23.1Ti3.8"),
                 (("NiAl-20V10Cr5Fe", "Ni1.0Al1.0V0.2Cr0.1Fe0.05"), "Al42.6Cr4.3Fe2.1Ni42.6V8.5"), (("Alloy_B", "Co0.74Cr1.26Fe0.19Ni0.73Hf0.37"), "Co22.5Cr38.3Fe5.8Hf11.2Ni22.2"), (("AlCoCrFeNi", "Al0.3Co1.0Cr1.0Fe1.0Ni1.0"), "Al7.0Co23.3Cr23.3Fe23.3Ni23.3")]:
        assert n(*x) == w, (x, alloys.composition(*x))


def test_twins():
    r = random.Random(1)
    keys = sorted({alloys.key({e: r.randint(1, 60) for e in ("Al", "Co", "Cr")}) for _ in range(300)} | {alloys.key({"Al": 1, "Co": 1, "Cr": 1}), alloys.key(alloys.read_formula("Al33.3Co33.3Cr33.4"))})
    near = alloys.near_twins(keys)
    for a in keys:
        assert near.get(a, set()) == {b for b in keys if b != a and alloys.exchanged(a, b) <= 1 + 1e-9}
    assert len(near[alloys.key({"Al": 1, "Co": 1, "Cr": 1})]) >= 1


NAMES = {"f": ["FCC", "fcc", "face-centered cubic", "FCC1", "A1", "L12", "L1_2", "γ", "γ'", "FCC matrix", "Cu-rich FCC", "Ni3Al", "fcc_a1", "disordered FCC"],
         "b": ["BCC", "bcc", "body-centered cubic", "B2", "A2", "ordered BCC", "BCC2", "β", "NiAl", "B2 (NiAl)", "bcc_b2", "Cr-rich BCC", "body centred cubic"],
         "x": ["HCP", "σ", "sigma phase", "Laves", "C14 Laves", "C15", "Cr23C6", "M23C6", "carbides", "amorphous", "μ phase", "Fe2Nb", "TiC", "martensite", "Al2O3", "hexagonal", "tetragonal", "χ", "M7C3", "L21", "η-Ni3Ti", "Heusler", "secondary phase", "Cr-rich precipitates", "D0_19"]}


def test_phrases():
    """200 made-up phrases of one to three phases."""
    r = random.Random(2)
    for _ in range(200):
        want = [r.choice("ffbbx") for _ in range(r.randint(1, 3))]
        text = want and r.choice([" + ", ", ", "+", "; ", " and ", " with ", " / "]).join(r.choice(NAMES[w]) for w in want)
        assert s(phases.read_phases(text, HEA)) == "".join(sorted(set(want))), (text, want, phases.read_phases(text, HEA))
    for text in ("Not found", "single phase", "", None, "likely FCC", "FCC or BCC", "solid solution", "not specified", "nanocrystalline"):
        assert phases.read_phases(text, HEA) is None, text
    for text, w in (("FCC without secondary phases", "f"), ("single-phase FCC; no precipitates", "f"), ("FCC (Cr-rich)", "f"), ("BCC + B2 + σ + L12", "bfx"), ("fcc-hcp dual phase", "fx"), ("C14 or C15 Laves", "x"), ("eutectic FCC/B2", "bf")):
        assert s(phases.read_phases(text, HEA)) == w, text
    for text, w in (("α+β", "bx"), ("austenite", "b"), ("α'", "x")):
        assert s(phases.read_phases(text, TITANIUM)) == w, text


def test_classes():
    assert [phases.four(frozenset(v)) for v in ("f", "b", "fb", "x", "fx", "bfx")] == list("FBDOOO")
    assert [phases.lattice(frozenset(v)) for v in ("f", "b", "fb", "x", "fx", "bfx")] == ["f", "b", "fb", "none", "f", "fb"]
    assert [phases.further(frozenset(v)) for v in ("f", "bx")] == ["no", "yes"]


def test_states():
    for t, w in {"As-cast": "cast", "arc melting, Purity: 99.9%, Repetition: at least 5 times to ensure homogeneity": "cast", "annealed at 1000°C for 24h": "heat", "cold rolled 50%": "heat", "as-cast + HIP": "heat",
                 "SPS at 900°C": "powder", "selective laser melting": "powder", "magnetron sputtering": "film", "arc melting, Annealing: none, Quenching: none": "cast", "Not found": None, "": None,
                 "arc melting, homogenization: 1100°C for 24 h, cooling: water quenched": "heat", "powder metallurgy, annealing: 1000 C": "powder", "melt spinning": "cast", "as-cast; no heat treatment": "cast"}.items():
        assert states.read_state(t) == w, t
    assert states.is_experiment("experimental", "arc melting") and not states.is_experiment("theoretical", "DFT") and states.is_experiment("both", "") and not states.is_experiment("", "CALPHAD")


def answer(entries, cut=None):
    t = "Here it is:\n```json\n" + json.dumps(entries, indent=1) + "\n```"
    return t[:cut] if cut else t


def test_answers():
    phase = lambda **k: dict(dict(phase_type="solid solution", structure="", space_group="", details=""), **k)
    made = lambda method="arc melting", kind="experimental", **p: dict(type=kind, method=method, parameters=p)
    e = {"Al0.3CoCrFeNi": dict(chemical_formula="Al0.3CoCrFeNi", crystallographic_phases=[phase(structure="face-centered cubic", space_group="Fm-3m")], precipitates=[dict(chemical_formula="NiAl", details="B2 precipitates")], synthesis_or_calculation=made(annealing="700 C, 50 h")),
         "CoCrFeNi": dict(chemical_formula="CoCrFeNi", crystallographic_phases=[phase(structure="FCC")], precipitates=[], synthesis_or_calculation=made("DFT", "theoretical")),
         "NbMoTaW": dict(chemical_formula="NbMoTaW", phases=["BCC"], synthesis_or_calculation=made()),
         "CoCrFeNiMo alloy": dict(chemical_formula="CoCrFeNiMo", crystallographic_phases=[phase(structure="FCC"), phase(phase_type="intermetallic compound", structure="tetragonal", details="sigma phase", space_group="P42/mnm")], precipitates=[], synthesis_or_calculation=made("spark plasma sintering")),
         "CoCrNi (medium-entropy alloy)": dict(chemical_formula="CoCrNi", crystallographic_phases=[phase(structure="likely FCC")], synthesis_or_calculation=made())}
    count = {}
    got = [(alloys.name(k), s(l), st) for k, l, st in sources.read_b_answer(answer(e), count)]
    assert got == [("Al7.0Co23.3Cr23.3Fe23.3Ni23.3", "bf", "heat"), ("Mo25.0Nb25.0Ta25.0W25.0", "b", "cast"), ("Co20.0Cr20.0Fe20.0Mo20.0Ni20.0", "fx", "powder"), ("Co33.3Cr33.3Ni33.3", None, "cast")], got
    assert count["calculated"] == 1
    twice = {"FeCoNiCr0.8Al0.2": dict(chemical_formula="FeCoNiCrAl", crystallographic_phases=[phase(structure="FCC"), phase(phase_type="intermetallic compound", structure="L12", chemical_formula="NiAl", details="Secondary γ' phase")], precipitates=[dict(chemical_formula="NiAl", details="Precipitates rich in Ni and Al")], synthesis_or_calculation=made())}
    assert [(alloys.name(k), s(l)) for k, l, st in sources.read_b_answer(answer(twice))] == [("Al5.0Co25.0Cr20.0Fe25.0Ni25.0", "f")]
    both = lambda method: {"CoCrFeNiPd": dict(chemical_formula="CoCrFeNiPd", crystallographic_phases=[phase(structure="FCC")], synthesis_or_calculation=dict(type="combination", theoretical_details=dict(method="Density Functional Theory", parameters=dict(cutoff="powder")), experimental_details=dict(method=method, parameters=dict(time="5 minutes"))))}
    assert [(s(l), st) for _, l, st in sources.read_b_answer(answer(both("arc melting")))] == [("f", "cast")] and not list(sources.read_b_answer(answer(both("Not explicitly stated, typically arc melting"))))
    whole = answer(e)
    cut = [x[0] for x in sources.read_b_answer(whole[:whole.index('"CoCrNi (medium') + 90])]
    assert len(cut) == 3                                                                      # a cut end costs the last entry only
    example = {"AlCoCrFeNi": dict(chemical_formula="AlCoCrFeNi", crystallographic_phases=[phase(structure="body-centered cubic", details="Single BCC phase observed")], synthesis_or_calculation=made(temperature=1600, time="30 minutes"))}
    assert not list(sources.read_b_answer(answer(example)))
    for t, w in (("https://doi.org/10.1016/j.x.2020.01.001", "10.1016/j.x.2020.01.001"), ("parsed_output-10.1016-j.jmrt.2023.05.201.pdf.md", "10.1016/j.jmrt.2023.05.201"), ("parsed_output-d3dt00223c.pdf.md", "10.1039/d3dt00223c"), ("", None)):
        assert sources.doi(t) == w


def test_entries():
    """One phase of a structured answer."""
    P = lambda structure="", kind="solid solution", **k: dict(dict(phase_type=kind, structure=structure, space_group="", details=""), **k)
    imc = "intermetallic compound"
    for e, w in [(P("body-centered cubic", space_group="Im-3m"), "b"), (P("face-centered cubic", details="FCC matrix with Cr-rich sigma precipitates"), "f"), (P("face-centered cubic", imc, chemical_formula="Cr23C6", space_group="Fm-3m"), "x"),
                 (P("B2 (ordered BCC)", imc, chemical_formula="NiAl"), "b"), (P("L12 (Cu3Al-prototype; cP4; Pm-3m)", imc), "f"), (P("hexagonal", imc, details="C14 Laves phase"), "x"), (P("not specified", "amorphous"), "x"), (P("not specified", details="not detailed"), "?"),
                 (P("cubic", space_group="Fm-3m"), "f"), (P("likely FCC or BCC"), "?"), (P("face-centered cubic (likely)"), "?"), (P("M5Si3 structure (likely P63/mcm)", imc), "x"), (P("body-centered cubic", space_group="Likely Im-3m"), "b"),
                 (P("face-centered cubic or body-centered cubic"), "?"), (P("BCC and FCC"), "bf"), (P("BCC + Laves", "mixture"), "bx"), (P("body-centered cubic (BCC) and σ phase"), "bx"), (P("C15 (cubic), C36 (HCP)", imc), "x"), (P("NaCl-type face-centered cubic", "carbide"), "x"),
                 (P("face-centered cubic", "deformation twins"), None), (P("hexagonal close-packed", details="strain-induced martensite after deformation"), None), (P("Varies (e.g., B2, Laves phase)", imc), "?"), (P("Sigma structure", imc, space_group="Likely P42/mnm"), "x"),
                 (P("", space_group="Fm-3m or Im-3m"), "?"), (P("body-centered cubic", imc, chemical_formula="AlNi", space_group="Pm-3m"), "b"), (P("cubic", imc, chemical_formula="Ni3Ti", details="L12 ordered precipitates"), "f"), (P("", details="BCC phase identified by XRD"), "b"),
                 (P("body-centered cubic", imc, chemical_formula="Al2CoNi", space_group="Pm-3m"), "b"), (P("face-centered cubic", imc, chemical_formula="NbC", space_group="Fm-3m"), "x"), (P("face-centered cubic", details="single FCC phase stable after compression"), "f"),
                 (P("not specified", imc), "x"), (P("L12Ⅱ", imc), "f"),
                 (P("complex tetragonal", imc, space_group="P4/mbm", details="Cr-rich σ phases precipitated in B2 matrix"), "x"), (P("face-centered cubic", details="Single FCC phase observed in as-quenched state, deformation-induced HCP domains"), "f"),
                 (P("face-centered cubic", details="Single fcc phase observed before and after irradiation"), "f"), (P("face-centered cubic", details="Single-phase structure with deformation-induced twinning"), "f"),
                 (P("not specified", details="Initial state before oxidation"), "?"), (P("hexagonal close-packed", details="Epsilon (ε) phase, forms under deformation"), None),
                 (P("face-centered cubic with nano-scale twins", details="Nano-scale deformation twins observed in FCC phase after plastic deformation"), "f"), (P("not specified", details="hcp phase"), "x"),
                 (P("amorphous", "amorphous", details="Formed after cyclic nanoindentation"), None), (P("disordered", "amorphous", details="Amorphous phase formed locally at surface due to severe deformation"), None), (P("not specified", imc, details="Lomer-Cottrell locks (LCs) observed"), None),
                 (P("hexagonal close-packed", "martensite", details="ε-martensite at fracture"), None), (P("face-centered cubic", space_group="F-43m", details="Primary HH phase"), "x"), (P("body-centered cubic", details="BCC phase observed under applied load conditions"), None),
                 (P("hexagonal", "intermetallic", details="L11-type CSRO"), None), (P("face-centered cubic", chemical_formula="TiC", details="Ti-rich FCC phase observed within dendritic regions"), "x"), (P("corundum (trigonal)", "oxide", chemical_formula="Cr2O3", details="Oxide phase formed post-oxidation"), None), (P("face-centered cubic", chemical_formula="FCC", details="Single FCC phase"), "f"), (P("body-centered cubic", imc, chemical_formula="Cu-rich BCC", space_group="Im-3m"), "b")]:
        assert s(phases.read_entry(e, HEA)) == w, (e, phases.read_entry(e, HEA))
    for e, w in [(dict(chemical_formula="Ni3Al", detection_method="TEM", details="Nano-sized Ni3Al precipitates observed"), "f"), ("Cr23C6", "x"), ("None", None), (dict(chemical_formula="None", details="No precipitates observed"), None), (dict(chemical_formula="NiAl", details="B2 precipitates in BCC matrix"), "b"),
                 (dict(details="Cr-rich precipitates"), "x"), (dict(chemical_formula="Not specified", details="Not specified"), None), ("L12 nanoprecipitates", "f"), (dict(details="Cu-rich FCC precipitates"), "f"), ("no precipitates", None), (dict(details="deformation twins"), None),
                 (dict(chemical_formula="Cr23C6", details="M23C6 carbides precipitated along grain boundaries"), "x"), (dict(chemical_formula="(Al, Ti)-rich", details="Ordered BCC precipitates observed within FCC matrix"), "b"),
                 (dict(chemical_formula="Al0.3CoCrFeNi", details="B2 and sigma phases precipitated within FCC matrix"), "bx"), (dict(chemical_formula="Cu", details="Cu-rich phase precipitated"), "f"), (dict(chemical_formula="Cr-rich phase", details="Cr-rich precipitates at grain boundaries"), "x"),
                 (dict(chemical_formula="Al2O3", details="formed during oxidation"), None), (dict(chemical_formula="Oxides", details="Possible oxide precipitates"), None),
                 (dict(chemical_formula="Fe-Cr rich dendritic regions", details="Dendritic regions enriched with Fe and Cr"), None), (dict(chemical_formula="Cu-rich regions", details="Cu-rich regions observed"), "f"), (dict(chemical_formula="CoMo", details="Segregation of Co and Mo atoms at stacking faults"), None),
                 (dict(chemical_formula="Cr-rich regions", details="Cr-rich lamellar precipitates observed"), "x"), (dict(chemical_formula="Lamellar eutectic structure of FCC and BCC phases", details="Lamellar eutectic structure observed"), "bf"), (dict(chemical_formula="TiNbTa enriched phases", details="Precipitates formed during creep at 980°C"), None),
                 ("nano domain structure", None), (dict(chemical_formula="AlCoCrFeNiTi0.5", details="Eutectic area consisting of both IR2 and DR phases"), None)]:
        assert s(phases.read_precipitate(e, HEA)) == w, (e, phases.read_precipitate(e, HEA))
    for m, rest, w in [("arc melting", "purity: 99.9%", "cast"), ("arc melting", "annealing: 1000 C for 24 h", "heat"), ("arc melting", "remelted five times to ensure homogeneity; thin film analysis", "cast"), ("Not specified (likely arc melting)", "", None), ("Laser Metal Deposition (LMD)", "", "powder"), ("DC magnetron sputtering", "", "film"), ("", "annealing: 900 C, 1 h", "heat"), ("arc melting", "temperature: 1150; time: 10 hours", "heat"), ("arc melting", "temperature: 1600; time: 30 minutes", "cast"), ("arc melting", "temperature: above 1500°C; atmosphere: argon", "cast"), ("not specified", "temperature: 1000 °C", None),
                       ("arc melting", "temperature: around 1900°C for Cr, 1495°C for Co; time: several minutes", "cast"), ("arc melting", "elements: Fe (99.9%), Cr (99%)", "cast"), ("arc melting", "temperature: 1600; time: 1 hour", "cast"), ("arc melting", "temperature: 1473; time: 2 days", "heat"),
                       ("arc melting, copper mold casting, single roll spinning", "", "cast"), ("one-pot solution-phase synthesis", "temperature: 95; time: 30 minutes", None), ("arc melting or powder metallurgy", "", None), ("arc melting", "post-synthesis treatment: 2 hours at 1100 °C", "heat"),
                       ("not explicitly stated", "temperature: 1200 °C; duration: 8 hours", "heat"), ("vacuum induction melting", "temperature: 1323; time: 30 minutes; cooling: water quenching", "heat"), ("arc melting", "temperature: 1500; duration: until complete melting and homogenization", "cast"), ("arc furnace melting", "time: homogenization ensured by remelting at least five times", "cast"),
                       ("arc melting", "temperature: 1373; time: 7.2 ks", "heat"), ("vacuum induction melting", "temperature: varied (600°C, 700°C, 1200°C); time: varied (1 h, 2 h, 50 h)", "heat")]:
        assert states.read_route(m, rest) == w, (m, rest)
    for t, w in [("As-SPSed", "powder"), ("SLMed", "powder"), ("As-Cast,A700,A900", "heat"), ("As-built", "powder"), ("As-HIPed", "heat"), ("HOMO", "heat"), ("As-Cast (Laser DMD)", "powder"), ("Rapidly Solidified", "cast"), ("Single Crystal", None)]:
        assert states.read_state(t) == w, t


def test_papers():
    """Pairs of papers that a change of the table makes new, and authors in common."""
    old, new = {"X": {"a", "b", "c"}, "Y": {"c", "d"}}, {"X": {"a", "b", "c"}, "Z": {"b", "d"}, "Y": {"c", "d", "e"}}
    pairs = papers.pairs_of(new.values()) - papers.pairs_of(old.values())
    assert pairs == {("b", "d"), ("c", "e"), ("d", "e")}
    f = {"b": (2020, set(), {"li|w", "xu|y"}, False), "d": (2021, set(), {"li|w"}, False), "c": (2020, {"1"}, {"li|w"}, False), "e": (2019, {"2"}, {"li|w"}, False)}
    assert papers.compare(pairs, f) == {("b", "d"), ("d", "e")}                              # c and e: other ids decide against the same name
    del f["d"]
    assert papers.compare({("b", "d"), ("c", "e")}, f) == {("b", "d")}                        # not known: not used
    assert papers.summary({**f, "d": (2021, set(), {"li|w"}, True)}, ["b", "d"], {"Z": {"b", "d"}}) == ({"b": (2020, False, True), "d": (2021, True, True)}, {("b", "d")})


def test_table():
    k = alloys.key(alloys.read_formula("CoCrFeNi"))
    e = [dict(reader="A", paper="p1", alloy=k, letters=frozenset("f"), state="cast"), dict(reader="A", paper="p1", alloy=k, letters=frozenset("f"), state="cast"), dict(reader="A", paper="p1", alloy=k, letters=frozenset("fx"), state="heat"),
         dict(reader="B", paper="p1", alloy=k, letters=frozenset("f"), state="cast"), dict(reader="B", paper="p2", alloy=k, letters=None, state=None)]
    count = {}
    lines = reports.table(reports.clean(e, count))
    assert len(lines) == 3 and count["B", "no phases"] == 1
    r = reports.Reports(lines)
    q = r.share("four")
    assert q["A"][0].tolist() == [.5, 0, 0, .5] and q["B"][0].tolist() == [1, 0, 0, 0]
    assert r.share("four", "cast")["A"][0].tolist() == [1, 0, 0, 0]
    assert reports.scramble(reports.scramble("abc,ü", "key"), "key").decode() == "abc,ü" and reports.scramble("abc", "key") != b"abc"


if __name__ == "__main__":
    for n, f in sorted(globals().items()):
        if n.startswith("test_"):
            f()
            print("passed", n)
