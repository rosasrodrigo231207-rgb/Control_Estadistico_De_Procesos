# Maison Suri V2
Sistema local de control estadístico de calidad aplicado al calzón térmico talla M.
Desarrollo independiente del repositorio académico original de Rodrigo Claudio Rosas Tuni.
El original no se modificó. El sistema incluye una copia de su dashboard HTML y datos JSON simulados.

## Instalación (Windows, Linux y macOS)
Desde la carpeta descomprimida Maison_Suri_V2, en una terminal:
```
python -m venv .venv
```
Windows CMD: `.venv\Scripts\activate`. Linux/macOS: `source .venv/bin/activate`.
```
python -m pip install -r requirements.txt
python app.py
```
Abre http://127.0.0.1:8000. En el primer inicio la terminal muestra el usuario
`admin` y una contraseña aleatoria. Consérvala en un gestor de contraseñas.
Opcionalmente define MAISON_ADMIN_PASSWORD **antes del primer arranque**.
El archivo maison.sqlite3 se crea automáticamente, conserva registros y cuentas.
No contiene credenciales predeterminadas en este ZIP.
Usa el botón Usuarios para crear cuentas de supervisor y operario.
No borrar la base de datos si quieres conservar la información.

## Uso
- Dashboard: filtros por origen (simulado/real), fase y variable. Cartas X̄-R, I-MR, p y c.
- La simulación incluye las tres fases originales; los límites son los de la Fase I depurada.
- Registra lotes reales por separado. Cinco lecturas para cintura, una para temperatura,
  un conteo y denominador para carta p, un conteo por 50 prendas para carta c.
- El supervisor o administrador aprueba límites fijos de Fase I real con al menos
  20 registros, tras revisar estabilidad y causas especiales. Sin referencia no hay alertas.
- Los índices se estiman dentro de cada fase usando R̄/d2 o MR̄/1.128, y la desviación
  global para Pp/Ppk. Esta decisión es distinta del Cpk prospectivo de Fase II original
  (que conservaba la sigma de Fase I). No son cifras directamente intercambiables.
- PPM teórico se calcula con la distribución normal, separado en corto/global; se
  diferencia del número observado fuera de especificación.
- Las alertas de racha señalan los puntos integrantes de una racha de 8, no la fecha
  en la que queda confirmada. La señal final requiere investigación humana.
- CSV de origen seleccionado, impresión del dashboard, historial y Pareto simulado.
  Los registros reales no almacenan categorías desagregadas de fallas aún.
- Administrador: alta de cuentas, mediciones, referencias y auditoría.
  Supervisor: mediciones, referencias y auditoría. Operario: mediciones y dashboard.
- Dashboard original accesible vía menú; es una copia HTML independiente de la base V2.

## Pruebas
```
python -m unittest -v test_app
```
La prueba integral crea una base temporal, comprueba autenticación, permisos,
CSRF, validación, referencias, alertas, cálculos, persistencia y exportación.

## Alcance
Prototipo académico local: sin pagos ni tienda electrónica. Para producción real
agregar HTTPS, límites de intentos de autenticación, gestión de contraseñas,
respaldo automático, auditoría de seguridad, validación de sistema de medición
y control formal de cambios de referencia. No exponer el puerto a Internet.
Las mejoras de Fase III son simuladas, no resultados medidos de una planta.

## Entrega académica actualizada
- [Informe completo en PDF](informe/Informe_Maison_Suri_V2_Actualizado.pdf)
- [Informe editable en Word](informe/Informe_Maison_Suri_V2_Actualizado.docx)
- [Laboratorio y guía de exposición (código fuente)](laboratorio/index.html)
- [Auditoría y validación](AUDITORIA.md)
- [Versión académica original](../trabajo-maison-suri)

El laboratorio web está separado del prototipo local. Para probarlo, desde
esta carpeta ejecuta `python -m http.server 8080` y visita
`http://localhost:8080/laboratorio/`. Es una demostración: sus roles son
simulados y no son autenticación real. La aplicación FastAPI local incluye
autenticación y persistencia en SQLite.

Para comprobar las 16 combinaciones reproducibles del laboratorio, con Node.js
instalado, ejecuta `node laboratorio/test-laboratorio.js`.
