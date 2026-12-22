"""Fase III: simulación después de las mejoras (semilla 232). Guarda datos/mejora_sim.json."""
import os, json, numpy as np
from scipy import stats
AQUI = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(AQUI, "cep_maison_suri.py"), encoding="utf-8").read().split("if __name__")[0])
rng3 = np.random.default_rng(232)
K = 15
w3 = np.round(rng3.normal(66.0, 0.22, (K, 5)), 2)      # cintura recentrada
t3 = np.round(rng3.normal(150, 1.0, K), 1)             # temperatura sin cambios
n3 = rng3.integers(180, 221, K); d3 = rng3.binomial(n3, 0.025)   # elástico inspeccionado
c3 = rng3.poisson(4.5, K)                              # agujas cambiadas y mantenimiento
xb3, r3 = w3.mean(1), w3.max(1) - w3.min(1)
sw = r3.mean() / d2
cap1 = capacidad(w3.ravel(), sw, *SPEC["V1"])
cap2 = capacidad(t3, t3.std(ddof=1), *SPEC["V2"])
p = d3.sum() / n3.sum()
out = dict(w=w3.tolist(), t=t3.tolist(), n=n3.tolist(), d=d3.tolist(), c=c3.tolist(),
           V1=dict(media=cap1["media"], sigma_corto=cap1["sigma_corto"], Cpk=cap1["Cpk"], Ppk=cap1["Ppk"], Z=cap1["Z_corto"], ppm=float((stats.norm.cdf(SPEC['V1'][0], cap1['media'], cap1['sigma_global']) + stats.norm.sf(SPEC['V1'][1], cap1['media'], cap1['sigma_global'])) * 1e6)),
           V2=dict(media=float(t3.mean()), sd=float(t3.std(ddof=1)), Cpk=cap2["Cpk"]),
           V3=dict(p=float(p), n=int(n3.sum()), d=int(d3.sum()), Z=float(stats.norm.ppf(1 - p) + 1.5)),
           V4=dict(cbar=float(c3.mean()), DHU=float(100 * c3.mean() / 50), total=int(c3.sum())))
json.dump(out, open(os.path.join(SALIDA, "mejora_sim.json"), "w"), indent=1, default=float)
print(json.dumps({k: out[k] for k in ("V1", "V2", "V3", "V4")}, indent=1, default=float))
