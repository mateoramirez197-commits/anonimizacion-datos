"""
Anonimización de datos: pseudonimización, generalización, k-anonimato,
l-diversidad y privacidad diferencial (mecanismo de Laplace).

Actividad: Ética de datos / Cultura Digital y Sociedad.
Todos los datos son SINTÉTICOS (no hay personas reales).

Ejecución:  python anonimizacion.py
"""
import hashlib
import numpy as np
import pandas as pd

RNG = np.random.default_rng(42)          # semilla fija: resultados reproducibles
SAL = "sal-secreta-del-proyecto"         # en producción va en un gestor de secretos

# Cuasi-identificadores (QI): no identifican solos, pero combinados sí (Sweeney, 2002)
QI = ["edad", "codigo_postal", "genero"]
SENSIBLE = "diagnostico"


# ----------------------------------------------------------------------------
# 1. Datos sintéticos
# ----------------------------------------------------------------------------
def generar_datos(n=1000):
    nombres = [f"Persona{i:04d}" for i in range(n)]
    df = pd.DataFrame({
        "nombre": nombres,
        "cedula": [f"10{RNG.integers(10**7, 10**8)}" for _ in range(n)],
        "edad": RNG.integers(18, 80, n),
        "genero": RNG.choice(["F", "M"], n),
        # códigos postales de Imbabura (zona 10xxxx) simulados
        "codigo_postal": RNG.choice(
            ["100101", "100102", "100103", "100150", "100151", "100201", "100202"], n),
        "diagnostico": RNG.choice(
            ["Diabetes", "Hipertensión", "Asma", "Gastritis", "Ninguno"],
            n, p=[0.15, 0.2, 0.1, 0.15, 0.4]),
        "salario": RNG.normal(650, 180, n).clip(200, 2000).round(2),
    })
    return df


# ----------------------------------------------------------------------------
# 2. Técnicas de anonimización
# ----------------------------------------------------------------------------
def pseudonimizar(valor):
    """Hash SHA-256 con sal. Es PSEUDONIMIZACIÓN: sigue siendo dato personal
    bajo el GDPR (art. 4.5) porque quien tenga la sal puede re-vincular."""
    return hashlib.sha256((SAL + str(valor)).encode()).hexdigest()[:12]


def generalizar(df, ancho_edad=10, digitos_cp=4):
    """Reduce la precisión de los cuasi-identificadores."""
    g = df.copy()
    g["edad"] = (g["edad"] // ancho_edad * ancho_edad).astype(str) + "-" + \
                (g["edad"] // ancho_edad * ancho_edad + ancho_edad - 1).astype(str)
    g["codigo_postal"] = g["codigo_postal"].str[:digitos_cp] + "**"
    return g


def tamano_clases(df, qi=QI):
    """Tamaño de cada clase de equivalencia (filas con los mismos QI)."""
    return df.groupby(qi)[qi[0]].transform("size")


def k_anonimato(df, qi=QI):
    """k = tamaño de la clase de equivalencia más pequeña."""
    return int(df.groupby(qi).size().min())


def suprimir_para_k(df, k, qi=QI):
    """Elimina las filas cuyas clases tienen menos de k registros."""
    return df[tamano_clases(df, qi) >= k].copy()


def l_diversidad(df, qi=QI, sensible=SENSIBLE):
    """l = mínimo de valores sensibles distintos por clase de equivalencia.
    Protege contra el ataque de homogeneidad (todos los de la clase tienen
    el mismo diagnóstico aunque k sea alto)."""
    return int(df.groupby(qi)[sensible].nunique().min())


def riesgo_reidentificacion(df, qi=QI):
    """Riesgo promedio = 1 / tamaño de clase (modelo del atacante prosecutor)."""
    return float((1 / tamano_clases(df, qi)).mean())


# ----------------------------------------------------------------------------
# 3. Privacidad diferencial (Dwork, 2006)
# ----------------------------------------------------------------------------
def laplace(valor_real, sensibilidad, epsilon):
    """Mecanismo de Laplace: ruido con escala = sensibilidad / epsilon."""
    return valor_real + RNG.laplace(0, sensibilidad / epsilon)


def consulta_conteo_dp(df, condicion, epsilon):
    """Conteo con DP. Agregar/quitar una persona cambia el conteo en 1 -> sens = 1."""
    return laplace(int(condicion(df).sum()), 1, epsilon)


def media_dp(df, col, epsilon, lim_inf, lim_sup):
    """Media con DP. Se recortan los valores a [lim_inf, lim_sup];
    sensibilidad de la media = (lim_sup - lim_inf) / n."""
    x = df[col].clip(lim_inf, lim_sup)
    return laplace(x.mean(), (lim_sup - lim_inf) / len(x), epsilon)


# ----------------------------------------------------------------------------
# 4. Demostración
# ----------------------------------------------------------------------------
def main():
    df = generar_datos()
    print("=== 1. DATOS ORIGINALES (primeras filas) ===")
    print(df.head(5).to_string(index=False))
    print(f"\nk-anonimato original: {k_anonimato(df)}")
    print(f"Riesgo de reidentificación promedio: {riesgo_reidentificacion(df):.3f}")

    # Paso A: quitar identificadores directos y pseudonimizar
    anon = df.drop(columns=["nombre", "cedula"]).copy()
    anon.insert(0, "id_seudonimo", df["cedula"].map(pseudonimizar))
    print("\n=== 2. TRAS SEUDONIMIZAR (nombre y cédula eliminados) ===")
    print(anon.head(3).to_string(index=False))
    print(f"k-anonimato: {k_anonimato(anon)}  (los QI aún permiten reidentificar)")

    # Paso B: generalización
    gen = generalizar(anon)
    print("\n=== 3. TRAS GENERALIZAR (edad en rangos, CP truncado) ===")
    print(gen.head(3).to_string(index=False))
    print(f"k-anonimato: {k_anonimato(gen)}")
    print(f"Riesgo promedio: {riesgo_reidentificacion(gen):.3f}")

    # Paso C: supresión para alcanzar k objetivo y l-diversidad
    K = 5
    final = suprimir_para_k(gen, K)
    print(f"\n=== 4. k-ANONIMATO CON k >= {K} (supresión de clases pequeñas) ===")
    print(f"Registros: {len(gen)} -> {len(final)} "
          f"({100 * (1 - len(final) / len(gen)):.1f}% suprimido)")
    print(f"k-anonimato: {k_anonimato(final)} | l-diversidad: {l_diversidad(final)}")
    print(f"Riesgo promedio: {riesgo_reidentificacion(final):.4f}")
    final.to_csv("data/dataset_anonimizado.csv", index=False)

    # Paso D: privacidad diferencial
    print("\n=== 5. PRIVACIDAD DIFERENCIAL (Laplace) ===")
    real = int((df["diagnostico"] == "Diabetes").sum())
    media_real = df["salario"].mean()
    print(f"Conteo real de 'Diabetes': {real} | salario medio real: {media_real:.2f}")
    for eps in [0.01, 0.1, 1.0, 10.0]:
        c = consulta_conteo_dp(df, lambda d: d["diagnostico"] == "Diabetes", eps)
        m = media_dp(df, "salario", eps, 200, 2000)
        print(f"  epsilon={eps:<5} conteo DP={c:8.1f}  media DP={m:8.2f}")

    print("\nCSV guardado en data/dataset_anonimizado.csv (los gráficos se generan con graficos.py)")


if __name__ == "__main__":
    main()
