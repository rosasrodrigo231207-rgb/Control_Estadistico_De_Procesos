import os, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats
try:
    exec(open(os.environ["CS_PLUGINS"] + "/claude-science/skills/sci-core-figure-style/kernel.py", "rb").read())
    apply_figure_style()
except (KeyError, OSError):
    check_figure = lambda *a, **k: None
AQUI = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(AQUI, "cep_maison_suri.py"), encoding="utf-8").read().split('if __name__')[0])
FIG = os.path.join(AQUI, "..", "figuras"); os.makedirs(FIG, exist_ok=True)
AZ = "#1B2A41"; RJ = "#c00000"
def carta(ax, x, y, cl, u, l, ylabel, out, fmt="{:.2f}", vl=None):
    x = np.asarray(x); y = np.asarray(y)
    ax.plot(x, y, "-o", color=AZ, ms=3.5, lw=1)
    if len(out): ax.plot(x[out], y[out], "s", color=RJ, ms=6)
    end = x[-1] + 0.7
    for v, ls, nm in ((u, "--", "LCS"), (cl, "-", "LC"), (l, "--", "LCI")):
        ax.plot([x[0], x[-1]], [v, v], ls=ls, color="#666", lw=.9)
        ax.text(end, v, f"{nm} {fmt.format(v)}", va="center", fontsize=7, clip_on=False)
    if vl: ax.axvline(vl, color="#999", ls=":")
    ax.set_xlim(x[0]-1, x[-1]+1); ax.set_ylabel(ylabel); ax.margins(y=.1)
def save(fig, n, wd=7.0):
    fig.subplots_adjust(right=.86); fig.savefig(os.path.join(FIG, f"{n}.png")); check_figure(fig, os.path.join(FIG, f"{n}.png"), final_width_in=wd, min_pt=7, pictures=False); plt.close(fig)
i35 = np.arange(1, 36)
ux, lx, ur = X1+A2*R1, X1-A2*R1, D4*R1
u2, l2, um = T1+E2*MR1, T1-E2*MR1, D4mr*MR1
# Methods: media y rango de cada subgrupo de 5 prendas; límites de la Fase I depurada (subgrupos 1-25 sin 12 y 19); la línea punteada separa Fase I y II
fig, ax = plt.subplots(2, 1, figsize=(7.0, 4.6), sharex=True)
carta(ax[0], i35, xb, X1, ux, lx, "Media (cm)", [i for i in range(35) if xb[i] > ux or xb[i] < lx], vl=25.5)
carta(ax[1], i35, r, R1, ur, 0, "Rango (cm)", [i for i in range(35) if r[i] > ur], vl=25.5); ax[1].set_xlabel("Subgrupo"); save(fig, "xr")
t_i = np.arange(1, 41); mr_all = np.r_[np.nan, np.abs(np.diff(t))]
fig, ax = plt.subplots(2, 1, figsize=(7.0, 4.4), sharex=True)
carta(ax[0], t_i, t, T1, u2, l2, "Temperatura (°C)", [i for i in range(40) if t[i] > u2 or t[i] < l2], vl=30.5)
carta(ax[1], t_i[1:], mr_all[1:], MR1, um, 0, "Rango móvil (°C)", [i for i in range(39) if mr_all[1:][i] > um], vl=30.5); ax[1].set_xlabel("Lectura"); save(fig, "imr")
fig, ax = plt.subplots(figsize=(7.0, 2.8))
ax.plot(i35, p, "-o", color=AZ, ms=3.5, lw=1); ax.step(i35, up3, where="mid", ls="--", color="#666", lw=.9); ax.step(i35, lo3, where="mid", ls="--", color="#666", lw=.9); ax.axhline(P1, color="#666", lw=.9)
ax.axhline(.05, color="#9a6b1f", ls=":", lw=1); ax.text(35.6, .05, "Meta 5 %", fontsize=7, va="center", color="#7f3b0a", clip_on=False)
o = [i for i in range(35) if p[i] > up3[i] or p[i] < lo3[i]]; ax.plot(i35[o], p[o], "s", color=RJ, ms=6)
ax.axvline(25.5, color="#999", ls=":"); ax.set_xlabel("Lote (día)"); ax.set_ylabel("Proporción defectuosa"); ax.set_xlim(0, 35.5); save(fig, "p")
fig, ax = plt.subplots(figsize=(7.0, 2.8)); carta(ax, i35, c, C1, up4, lo4, "Defectos por muestra", [i for i in range(35) if c[i] > up4], vl=25.5, fmt="{:.2f}"); ax.set_xlabel("Muestra de 50 prendas"); save(fig, "c")
par_ = pd.Series(V4["pareto"]) if "pd" in globals() else None
vals = np.array(list(V4["pareto"].values())); nm = list(V4["pareto"].keys()); cum = vals.cumsum()/vals.sum()*100
fig, ax = plt.subplots(figsize=(7.0, 3.2)); ax.bar(range(6), vals, color=AZ); ax.set_xticks(range(6)); ax.set_xticklabels(nm, fontsize=7); ax.set_ylabel("Frecuencia")
a2 = ax.twinx(); a2.plot(range(6), cum, "-o", color="#9a6b1f", ms=3.5); a2.set_ylim(0, 105); a2.set_ylabel("% acumulado"); a2.spines["right"].set_visible(True)
for i, v in enumerate(vals): ax.text(i, v+1.5, str(v), ha="center", fontsize=7)
ax.set_ylim(0, vals.max()*1.15); save(fig, "pareto")
for key, arr, spec, nm_, xl, fn in (("V1", w[ok1].ravel(), SPEC["V1"], "cap_I", "Contorno de cintura (cm)", "hist_v1"), ("V2", base[ok2], SPEC["V2"], "cap_I", "Temperatura de fijado (°C)", "hist_v2")):
    cp_ = res[key][nm_]; fig, ax = plt.subplots(figsize=(5.2, 3.1)); ax.hist(arr, bins=13 if key == "V1" else 9, density=True, color="#e3d3b0", edgecolor=AZ)
    lo_, hi_ = spec[0]-.1*(spec[1]-spec[0]), spec[1]+.1*(spec[1]-spec[0]); xs = np.linspace(lo_, hi_, 300)
    ax.plot(xs, stats.norm.pdf(xs, cp_["media"], cp_["sigma_global"]), color="black", lw=1)
    for v, n in ((spec[0], "LIE"), (spec[1], "LSE")): ax.axvline(v, color=RJ, ls="--", lw=1); ax.text(v, ax.get_ylim()[1]*.93, n, ha="center", fontsize=7, backgroundcolor="white")
    ax.set_xlim(lo_, hi_); ax.set_xlabel(xl); ax.set_ylabel("Densidad"); fig.tight_layout(); fig.savefig(os.path.join(FIG, f"{fn}.png")); check_figure(fig, os.path.join(FIG, f"{fn}.png"), final_width_in=5.2, min_pt=7, pictures=False); plt.close(fig)
print(sorted(os.listdir(FIG)))
