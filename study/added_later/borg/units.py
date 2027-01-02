"""Units of the MPEA table (Borg and others): one alloy in one paper. As used when the method was tried, before the tests."""
import re
import numpy as np, pandas as pd
import alloys as A
def mpea_units(path):
    d = pd.read_csv(path); d.columns = [re.sub(r"\s*\(.*", "", c.split(": ")[-1]) for c in d.columns]
    d = d[d["Microstructure"].notna()].copy(); d["k"] = d.FORMULA.map(A.parse); d["c"] = d.Microstructure.map(A.phase_class); d["cast"] = d["Processing method"].eq("CAST")
    U = []
    for (k, o), x in d.drop_duplicates(["k", "doi", "c", "cast"]).groupby(["k", "doi"], sort=True):
        q = np.array([(x.c == c).mean() for c in A.C4]); y = x[x.cast]; qc = np.array([(y.c == c).mean() for c in A.C4]) if len(y) else np.full(4, np.nan)
        U.append(dict(k=k, paper=o, year=int(x.year.min()), q=q, qcast=qc))
    keys = sorted({u["k"] for u in U}); ix = {k: i for i, k in enumerate(keys)}
    return dict(U=U, a=np.array([ix[u["k"]] for u in U]), pid=pd.factorize(pd.Series([u["paper"] for u in U]))[0], sets=pd.factorize(pd.Series([" ".join(e for e, _ in u["k"]) for u in U]))[0], Q=np.stack([u["q"] for u in U]), Qc=np.stack([u["qcast"] for u in U]), X=A.matrix([u["k"] for u in U]), year=np.array([u["year"] for u in U]))
