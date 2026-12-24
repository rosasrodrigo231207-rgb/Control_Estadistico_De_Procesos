# Auditoría del proyecto original
Repositorio: https://github.com/rosasrodrigo231207-rgb/Control_Estadistico_De_Procesos
Árbol main consultado: 90b0ea29c75c06df5715d207600f3e5082df6e6f.
Se descargó una copia de archivos mediante la conexión GitHub, no se hizo push.

## Validación realizada
- Ejecutados cep_maison_suri.py, generar_figuras.py y fase_iii.py sin errores. Se regeneraron 7 PNG.
- Fases I y II: el JSON regenerado coincide en datos, límites, señales y métricas,
  salvo cuatro p-valores Shapiro-Wilk con diferencia absoluta inferior a 4e-9.
- Fase III: JSON coincidente con tolerancia numérica 1e-10.
- Excel original abierto: 6 hojas (V1 35 filas, V2 40, V3 35, V4 35, Limites 45, Fuentes 5).
  Comparación de columnas fuente de las cuatro variables con JSON: coincidencia completa.
  Celdas de fórmulas sin caché en el XLSX: requieren recalcular en Excel.
  El programa genera Base_datos_simulada.xlsx, diferente en nombre y estructura
  (4 hojas, sin hojas de límites ni fuentes) del XLSX almacenado.
- Word abierto con python-docx: 306 párrafos, 37 tablas y 7 imágenes; estructura,
  metodología, resultados y conclusiones inspeccionados. El propio documento señala
  que los datos son simulados y las causas de fallas supuestas.
- El código HTML del original se descargó y se conservó en static/dashboard-original.html.
  No se pudo realizar la prueba visual en Chromium porque falta su ejecutable.
  No se comprobó la exactitud de las referencias de mercado ni el aspecto paginado de Word.

## Resultados originales
| Indicador | I depurada | II | III |
| --- | ---: | ---: | ---: |
| Cintura media cm | 66.00113 | 66.3244 | 66.0092 |
| Cpk original cintura | 1.45646 | 0.98510 | 1.38498 |
| Defectuosas | 4.4167% | 5.14597% | 2.95082% |
| DHU | 13.4167 | 17.8 | 8.8 |
| Cpk temperatura original | 1.64643 | 1.60667 | 1.68948 |

Cintura: Fase I excluye subgrupos 12 y 19; Fase II subgrupos 30–35 exceden el límite
de control de medias. Las 50 mediciones de Fase II están dentro de 65–67 cm.
Defectuosas: lote 14 excluido. Fase II supera meta 5%, aunque no presenta puntos fuera de control.
Costura: muestra 9 excluida; racha 27–34. Pareto simulado: 268 defectos, tres categorías
principales 208 (77.6%). DHU no equivale al porcentaje de prendas defectuosas.
Temperatura: lecturas 14 y 17 excluidas.

## Observaciones metodológicas
- Cpk Fase II original utiliza sigma de referencia, no variabilidad de la fase;
  interpretar como escenario prospectivo, no capacidad demostrada de proceso inestable.
- PPM Fases I–II original usa sigma corta; Fase III usa global. V2 separa ambas.
- I-MR original comprueba los puntos I en el resumen, pero no informa todas
  las señales MR. V2 muestra ambas cartas.
- En práctica no retirar puntos sin identificar y documentar causas asignables.
- La Fase III cambia parámetros de simulación: no prueba un efecto causal ni
  una mejora observada. No confundir cifras de mercado con datos de fábrica.
- Fase III original usa desviación global de temperatura para su Cpk;
  V2 estima sigma corta con MR y global por separado.
