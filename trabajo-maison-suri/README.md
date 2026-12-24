# Maison Suri: control del proceso del calzón térmico talla M

Trabajo del curso Control Estadístico de Procesos (Grupo B), UNAP – FINESI.
**Autor:** Rodrigo Claudio Rosas Tuni · **Docente:** Roger Quispe Riquelme

![Dashboard: resumen](imagenes/dashboard_resumen.png)

## Problema
El calzón térmico de baby alpaca, lyocell y elastano debe tener un contorno de cintura de **66 ± 1 cm**. En la Fase II la media sube de 66,00 a 66,32 cm y los defectos de costura aumentan. El trabajo vigila el proceso con gráficos de control y propone mejoras.

## Variables controladas
| Variable | Tipo | Gráfico | Especificación |
|---|---|---|---|
| Contorno de cintura (cm), subgrupos de 5 | Continua | X-barra / R | 65 a 67 cm |
| Temperatura de la prensa (°C) | Continua | I-MR | 145 a 155 °C |
| Prendas defectuosas por lote | Atributo | p | Meta ≤ 5 % |
| Defectos de costura por 50 prendas | Atributo | c | DHU ≤ 12 |

## Resultados principales
| Indicador | Fase I | Fase II | Después de mejorar |
|---|---|---|---|
| Cpk de la cintura | 1,46 | 0,99 | 1,38 |
| Nivel sigma de la cintura | 4,37 | 2,96 | 4,15 |
| Cintura fuera de especificación (ppm) | 12 | 1 562 | 38 |
| Cpk de la temperatura | 1,65 | | |
| Prendas defectuosas | 4,4 % | 5,1 % | 3,0 % |
| Defectos por 100 prendas (DHU) | 13,4 | 17,8 | 8,8 |

La costura saltada, el elástico torcido y el hilo suelto suman el 77,6 % de los defectos (Pareto).

## Contenido
| Carpeta | Qué hay |
|---|---|
| `informe/` | Informe completo en Word (30 páginas) |
| `dashboard/index.html` | Dashboard interactivo: gráficos de control, simulación, modelos de la prenda y mercado |
| `datos/` | Base de datos en Excel y resultados en JSON |
| `codigo/` | Código en Python para repetir todo el análisis |
| `figuras/` | Gráficos del informe |
| `imagenes/` | Capturas del dashboard |

## Cómo ver el dashboard
Descarga `dashboard/index.html` y ábrelo con doble clic en el navegador. No necesita internet.
Pestañas: Resumen, Modelos de la prenda, Ficha técnica, Gráficos de control (con "Cómo interpretarlo y qué decir"), Fallas, Capacidad, Simulación, Argumentos, Estudios, Mercado, Mercado de lencería, Después de mejorar y Probar.

| Gráficos de control | Simulación |
|---|---|
| ![Gráficos](imagenes/dashboard_graficos.png) | ![Simulación](imagenes/dashboard_simulacion.png) |
| **Pareto de fallas** | **Capacidad del proceso** |
| ![Pareto](imagenes/dashboard_pareto.png) | ![Capacidad](imagenes/dashboard_capacidad.png) |

También tiene botones para pasar a la pestaña anterior o siguiente, descarga de datos en CSV y un botón para imprimir o guardar en PDF.

## Cómo repetir el análisis
```bash
pip install -r ../requirements.txt
cd codigo
python cep_maison_suri.py     # simula los datos (semilla 231), calcula límites y capacidad
python generar_figuras.py     # gráficos del informe en figuras/
python fase_iii.py            # simulación después de las mejoras (semilla 232)
```
Los resultados se guardan en `datos/` y las figuras en `figuras/`. Con las mismas semillas se obtienen los mismos números del informe.

## Nota sobre los datos
Las variables de planta (cintura, temperatura, defectuosas y defectos de costura) están modeladas con simulación en Python, con semillas 231 (Fase I y II) y 232 (Fase III). El contexto de mercado usa cifras reales publicadas de la lencería peruana (ADEX, Infobae, Perú21, Gestión, América Retail).
Las medidas de los modelos de la prenda (tiro, largo, tela) son valores de diseño.
