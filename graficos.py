"""Gráficos de la práctica (paleta sobria: grafito y verde pino)."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import anonimizacion as A

INK, PINO, GRIS = "#1c1c1b", "#1e4d40", "#8a8985"
plt.rcParams.update({"font.family": "Inter", "font.size": 9, "axes.edgecolor": GRIS,
                     "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
                     "axes.spines.top": False, "axes.spines.right": False})

df = A.generar_datos()
gen = A.generalizar(df.drop(columns=["nombre", "cedula"]))

ks = [1, 2, 3, 5, 8, 10, 15, 20]
perdida = [100 * (1 - len(A.suprimir_para_k(gen, k)) / len(gen)) for k in ks]
fig, ax = plt.subplots(figsize=(5.2, 3.0))
ax.plot(ks, perdida, color=PINO, lw=2, marker="o", ms=5)
ax.set_xlabel("k exigido"); ax.set_ylabel("Registros suprimidos (%)")
ax.grid(axis="y", color="#e4e3df"); ax.set_axisbelow(True)
fig.tight_layout(); fig.savefig("img/k_vs_perdida.png", dpi=200); plt.close(fig)

real = int((df["diagnostico"] == "Diabetes").sum())
epss = [0.01, 0.05, 0.1, 0.5, 1, 5, 10]
err = [np.mean([abs(A.consulta_conteo_dp(df, lambda d: d["diagnostico"] == "Diabetes", e) - real)
                for _ in range(100)]) for e in epss]
fig, ax = plt.subplots(figsize=(5.2, 3.0))
ax.loglog(epss, err, color=INK, lw=2, marker="o", ms=5)
ax.set_xlabel("epsilon (más pequeño = más privacidad)"); ax.set_ylabel("Error medio del conteo")
ax.grid(color="#e4e3df", which="both"); ax.set_axisbelow(True)
fig.tight_layout(); fig.savefig("img/dp_error_vs_epsilon.png", dpi=200); plt.close(fig)
