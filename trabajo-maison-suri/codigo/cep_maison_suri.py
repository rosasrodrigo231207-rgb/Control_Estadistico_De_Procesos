"""Maison Suri - Control estadístico de procesos con enfoque Seis Sigma (DMAIC).
Datos SIMULADOS con semilla 231 (numpy), calibrados con referencias reales del mercado.
Genera: datos, límites iniciales y depurados (Fase I), monitoreo (Fase II), capacidad,
Pareto, resumen integral; guarda resultados_sim.json y Base_datos_Maison_Suri.xlsx."""
import json, os, numpy as np, pandas as pd
from scipy import stats

AQUI = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.join(AQUI, "..", "datos")             # los resultados se guardan en datos/
os.makedirs(SALIDA, exist_ok=True)
A2, D3, D4, d2 = 0.577, 0.0, 2.114, 2.326          # constantes n = 5
E2, D4mr, d2mr = 2.66, 3.267, 1.128                 # I-MR (n = 2)
rng = np.random.default_rng(231)
SPEC = dict(V1=(65.0, 67.0), V2=(145.0, 155.0))     # LIE, LSE
TIPOS = ["Costura saltada", "Elástico torcido", "Hilo suelto", "Encaje rasgado", "Mancha", "Otros"]


def runs8(x, cl):
    """Posiciones (1-based) donde hay 8 puntos seguidos del mismo lado de la línea central."""
    s = np.sign(np.asarray(x) - cl); out = set(); k = 0
    for i in range(len(s)):
        k = k + 1 if i and s[i] == s[i-1] and s[i] != 0 else 1
        if k >= 8: out.update(range(i-7, i+1))
    return sorted(i+1 for i in out)


def capacidad(x, sw, L, U):
    m, so = float(np.mean(x)), float(np.std(x, ddof=1))
    cp, cpk = (U-L)/(6*sw), min(U-m, m-L)/(3*sw)
    pp, ppk = (U-L)/(6*so), min(U-m, m-L)/(3*so)
    ppm = (stats.norm.cdf(L, m, sw)+stats.norm.sf(U, m, sw))*1e6
    return dict(media=m, sigma_corto=float(sw), sigma_global=so, Cp=cp, Cpk=cpk, Pp=pp, Ppk=ppk,
                Z_corto=3*cpk, Z_largo=3*ppk, ppm=float(ppm), rend=100-ppm/1e4,
                shapiro_p=float(stats.shapiro(x).pvalue))


# ---------------- simulación ----------------
# V1 contorno de cintura (cm): 25 subgrupos Fase I + 10 Fase II, n = 5
w = rng.normal(66.0, 0.24, (35, 5))
w[11] += 0.75; w[18, 2] += 1.25
w[27:] += np.linspace(0.15, 0.40, 8)[:, None]
w = np.round(w, 2)
# V2 temperatura de la prensa (°C): 30 + 10 lecturas
t = rng.normal(150, 1.05, 40); t[13] -= 6.0; t[16] += 6.0; t = np.round(t, 1)
# V3 prendas defectuosas por lote diario
nn = rng.integers(180, 221, 35); pv = np.full(35, 0.045); pv[13] = 0.12; d = rng.binomial(nn, pv)
# V4 defectos de costura por muestra de 50 prendas
c = rng.poisson(6.5, 35); c[8] = 18; c[27:] = rng.poisson(10.5, 8)
tipos = rng.multinomial(int(c.sum()), [.34, .23, .17, .12, .09, .05])

# ---------------- V1 X-barra/R ----------------
xb, r = w.mean(1), np.ptp(w, axis=1)
def depurar_xr(idx):
    quitados = []; ok = list(idx)
    while True:
        X, R = xb[ok].mean(), r[ok].mean()
        mal = [i for i in ok if abs(xb[i]-X) > A2*R or r[i] > D4*R]
        if not mal: return ok, quitados
        quitados += mal; ok = [i for i in ok if i not in mal]
ini = range(25)
X0, R0 = xb[:25].mean(), r[:25].mean()
ok1, q1 = depurar_xr(ini); X1, R1 = xb[ok1].mean(), r[ok1].mean()
V1 = dict(ini=[X0-A2*R0, X0, X0+A2*R0, 0.0, R0, D4*R0], dep=[X1-A2*R1, X1, X1+A2*R1, 0.0, R1, D4*R1],
          quitados=[i+1 for i in q1], fuera_II=[i+1 for i in range(25, 35) if abs(xb[i]-X1) > A2*R1 or r[i] > D4*R1],
          corrida_II=runs8(xb[25:], X1), media_I=float(w[ok1].mean()), media_II=float(w[25:].mean()))
V1["cap_I"] = capacidad(w[ok1].ravel(), R1/d2, *SPEC["V1"])
V1["cap_II"] = capacidad(w[25:].ravel(), R1/d2, *SPEC["V1"])
V1["fuera_esp_II"] = int(((w[25:] < 65) | (w[25:] > 67)).sum()); V1["max_II"] = float(w[25:].max())

# ---------------- V2 I-MR ----------------
base = t[:30]; mr = np.abs(np.diff(t))
cl0, mr0 = base.mean(), np.abs(np.diff(base)).mean()
def depurar_imr(vals):
    ok = list(range(len(vals))); quitados = []
    while True:
        v = vals[ok]; cl = v.mean()
        mrb = np.mean([abs(vals[ok[i]]-vals[ok[i-1]]) for i in range(1, len(ok)) if ok[i]-ok[i-1] == 1])
        mal = [i for i in ok if abs(vals[i]-cl) > E2*mrb]
        if not mal: return ok, quitados, cl, mrb
        quitados += mal; ok = [i for i in ok if i not in mal]
ok2, q2, T1, MR1 = depurar_imr(base)
V2 = dict(ini=[cl0-E2*mr0, cl0, cl0+E2*mr0, 0.0, mr0, D4mr*mr0], dep=[T1-E2*MR1, T1, T1+E2*MR1, 0.0, MR1, D4mr*MR1],
          quitados=[i+1 for i in q2], fuera_II=[i+1 for i in range(30, 40) if abs(t[i]-T1) > E2*MR1],
          corrida_II=runs8(t[30:], T1), media_I=float(base[ok2].mean()), media_II=float(t[30:].mean()))
V2["cap_I"] = capacidad(base[ok2], MR1/d2mr, *SPEC["V2"])
V2["cap_II"] = capacidad(t[30:], MR1/d2mr, *SPEC["V2"])

# ---------------- V3 p ----------------
def lim_p(pb, n): s = 3*np.sqrt(pb*(1-pb)/n); return np.maximum(0, pb-s), pb+s
p = d/nn; p0 = d[:25].sum()/nn[:25].sum()
ok3 = list(range(25)); q3 = []
while True:
    pb = d[ok3].sum()/nn[ok3].sum(); lo, up = lim_p(pb, nn)
    mal = [i for i in ok3 if p[i] > up[i] or p[i] < lo[i]]
    if not mal: break
    q3 += mal; ok3 = [i for i in ok3 if i not in mal]
P1 = d[ok3].sum()/nn[ok3].sum(); lo3, up3 = lim_p(P1, nn)
V3 = dict(p0=float(p0), pbar=float(P1), quitados=[i+1 for i in q3],
          fuera_II=[i+1 for i in range(25, 35) if p[i] > up3[i] or p[i] < lo3[i]], p_II=float(d[25:].sum()/nn[25:].sum()),
          corrida_II=runs8(p[25:], P1), ppm=float(P1*1e6), rend=float(100*(1-P1)),
          Z=float(stats.norm.ppf(1-P1)+1.5), n_I=int(nn[:25].sum()), n_II=int(nn[25:].sum()), d_total=int(d.sum()), n_total=int(nn.sum()),
          meta=0.05, meta_exigente=0.025)
V3["Z_II"] = float(stats.norm.ppf(1-V3["p_II"])+1.5)

# ---------------- V4 c ----------------
C0 = c[:25].mean(); ok4 = list(range(25)); q4 = []
while True:
    cb = c[ok4].mean(); up = cb+3*np.sqrt(cb)
    mal = [i for i in ok4 if c[i] > up or c[i] < max(0, cb-3*np.sqrt(cb))]
    if not mal: break
    q4 += mal; ok4 = [i for i in ok4 if i not in mal]
C1 = c[ok4].mean(); lo4, up4 = max(0, C1-3*np.sqrt(C1)), C1+3*np.sqrt(C1)
V4 = dict(c0=float(C0), cbar=float(C1), lim=[lo4, C1, up4], quitados=[i+1 for i in q4],
          fuera_II=[i+1 for i in range(25, 35) if c[i] > up4 or c[i] < lo4], c_II=float(c[25:].mean()),
          corrida_II=runs8(c[25:], C1), DHU_I=float(100*C1/50), DHU_II=float(100*c[25:].mean()/50), total=int(c.sum()))
par = pd.Series(dict(zip(TIPOS, tipos))); par = pd.concat([par.drop("Otros").sort_values(ascending=False), par[["Otros"]]])
V4["pareto"] = {k: int(v) for k, v in par.items()}
V4["pareto_acum"] = {k: float(v) for k, v in (par.cumsum()/par.sum()*100).round(1).items()}

res = dict(V1=V1, V2=V2, V3=V3, V4=V4)
res["datos"] = dict(w=w.tolist(), t=t.tolist(), n=nn.tolist(), d=d.tolist(), c=c.tolist(), xb=xb.tolist(), r=r.tolist())
json.dump(res, open(os.path.join(SALIDA, "resultados_sim.json"), "w"), indent=1, default=float)

if __name__ == "__main__":
    for k in ("V1", "V2"):
        print(k, "ini", np.round(res[k]["ini"], 3), "dep", np.round(res[k]["dep"], 3), "quitados", res[k]["quitados"], "fuera II", res[k]["fuera_II"], "corrida", res[k]["corrida_II"])
        for f in ("cap_I", "cap_II"): print("  ", f, {a: round(b, 3) for a, b in res[k][f].items()})
    print("V3", {a: (round(b, 4) if isinstance(b, float) else b) for a, b in V3.items()})
    print("V4", {a: (round(b, 3) if isinstance(b, float) else b) for a, b in V4.items()})
    fase = lambda n: ["I"]*25 + ["II"]*(n-25)
    with pd.ExcelWriter(os.path.join(SALIDA, "Base_datos_simulada.xlsx")) as xw:
        df1 = pd.DataFrame(w, columns=[f"X{i}" for i in range(1, 6)]); df1.insert(0, "subgrupo", range(1, 36))
        df1["media"], df1["rango"], df1["fase"] = xb.round(3), r.round(2), fase(35); df1.to_excel(xw, sheet_name="V1_contorno_cm", index=False)
        pd.DataFrame(dict(lectura=range(1, 41), temperatura_C=t, fase=["I"]*30+["II"]*10)).to_excel(xw, sheet_name="V2_temperatura_C", index=False)
        pd.DataFrame(dict(lote=range(1, 36), inspeccionadas=nn, defectuosas=d, proporcion=(d/nn).round(4), fase=fase(35))).to_excel(xw, sheet_name="V3_defectuosas", index=False)
        pd.DataFrame(dict(muestra=range(1, 36), defectos_en_50_prendas=c, fase=fase(35))).to_excel(xw, sheet_name="V4_defectos_costura", index=False)


# ---------------- Fase III: simulación después de las mejoras (semilla 232)
def simular_fase_III():
    from scipy import stats
    rng3 = np.random.default_rng(232)
    K = 15
    w3 = np.round(rng3.normal(66.0, 0.22, (K, 5)), 2)      # cintura recentrada
    t3 = np.round(rng3.normal(150, 1.0, K), 1)             # temperatura sin cambios
    n3 = rng3.integers(180, 221, K); d3 = rng3.binomial(n3, 0.025)   # elástico inspeccionado
    c3 = rng3.poisson(4.5, K)                              # agujas cambiadas y mantenimiento
    return w3, t3, n3, d3, c3
