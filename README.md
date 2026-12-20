# Anonimización de datos: k-anonimato, l-diversidad y privacidad diferencial

Actividad de Cultura Digital y Sociedad (Ingeniería en Ciencia de Datos e IA, UNACH).
Implementación en Python de técnicas de anonimización con un conjunto de datos **sintético** (no contiene personas reales).

## Contenido

| Archivo | Descripción |
|---|---|
| `anonimizacion.py` | Código completo y comentado |
| `graficos.py` | Genera los gráficos de `img/` |
| `requirements.txt` | Dependencias |
| `salida_consola.txt` | Salida de la ejecución |
| `data/dataset_anonimizado.csv` | Resultado con k >= 5 |
| `img/` | Gráficos generados |

## Técnicas implementadas

1. **Seudonimización**: SHA-256 con sal sobre la cédula. Sigue siendo dato personal bajo el GDPR (art. 4.5), porque quien conserve la sal puede re-vincular.
2. **Supresión de identificadores directos**: se eliminan `nombre` y `cedula`.
3. **Generalización**: edad en rangos de 10 años; código postal truncado a 4 dígitos.
4. **k-anonimato** (Sweeney, 2002): cada combinación de cuasi-identificadores (`edad`, `codigo_postal`, `genero`) aparece en al menos k registros; se suprimen las clases con menos de k.
5. **l-diversidad**: mínimo de valores sensibles distintos (`diagnostico`) por clase de equivalencia.
6. **Privacidad diferencial** (Dwork, 2006): mecanismo de Laplace para conteos y medias, con sensibilidad explícita.

## Ejecución

```bash
pip install -r requirements.txt
python anonimizacion.py
python graficos.py
```

## Resultados (semilla 42)

| Etapa | k | Riesgo promedio de reidentificación |
|---|---|---|
| Original | 1 | 0.596 |
| Generalizado | 3 | 0.028 |
| k >= 5 (supresión) | 7 | 0.027 |

Con k >= 5 se suprime 0.3 % de los registros y la l-diversidad mínima es 4.

## Limitaciones

- El k-anonimato no protege frente a atacantes con información auxiliar amplia ni contra ataques de composición entre publicaciones.
- La privacidad diferencial aplicada es por consulta; no hay contabilidad del presupuesto total de epsilon.
- La sal está en el código solo con fines didácticos; en producción debe estar en un gestor de secretos.

## Marco normativo y bibliografía

- Dwork, C. (2006). Differential privacy. *ICALP 2006*.
- Sweeney, L. (2002). k-Anonymity: A model for protecting privacy. *Int. J. Uncertainty, Fuzziness and Knowledge-Based Systems, 10*(5).
- Mehrabi, N. et al. A Survey on Bias and Fairness in Machine Learning. *ACM Computing Surveys, 54*(6).
- GDPR: https://gdpr-info.eu/
- CCPA: https://oag.ca.gov/privacy/ccpa
