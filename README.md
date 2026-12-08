# Trayectoria laboral SINAVID–RUSP

Aplicación de escritorio en Python/Tkinter. Procesa archivos localmente, no requiere
una API externa ni carga expedientes a GitHub. Conserva los módulos de lectura PDF,
OCR, parser y tablas del proyecto isaibv38-ui/anonimizador (commit
366f61817fe939db6d4c9949d1e3921e22937716). Los módulos de análisis anteriores quedan
disponibles como legado, pero la interfaz usa el nuevo motor.

## Instalación en Windows

    py -3.12 -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -e .
    .\.venv\Scripts\python.exe app.py

Tkinter se incluye normalmente en el instalador oficial de Python para Windows.
Para PDF escaneado, instalar Tesseract OCR y el idioma español (spa); si no está
en PATH, configurar TESSERACT_CMD con la ruta al ejecutable. Sin Tesseract, los
PDF digitales siguen siendo compatibles. Revisar las advertencias de OCR.

## Interfaz

- Cargar SINAVID: PDF. Tabla de institución, pagaduría, inicio, término y sueldo
  básico. Botón de exportación independiente.
- Cargar RUSP: CSV, XLSX o XLS (primera hoja). Vista de quincenas originales con
  columnas laborales, número de fila fuente y remuneraciones. Botón independiente.
  Las columnas de identidad personal no se muestran ni se exportan en esta vista.
- Al disponer de ambas fuentes, se calcula automáticamente la trayectoria y
  aparecen las tablas de trayectoria, eventos, discrepancias y evidencia, cada una
  con su botón de exportación. No hay una tercera entrada ni un botón para conciliar.

### Presentación y ortografía

Las etiquetas descriptivas (institución, pagaduría, puesto, UR y tipos de
plaza, personal, función y contratación) se muestran con mayúsculas y
minúsculas; los conectores se mantienen en minúscula y las siglas conocidas
en mayúscula. Un diccionario local en presentation/text_format.py corrige
tildes y errores frecuentes del vocabulario administrativo. No es un corrector
general: no reemplaza por similitud nombres desconocidos; las siglas no
reconocidas de más de tres letras pueden requerir incorporar una excepción.
No cambia el texto usado para conciliar, calcular ISR ni los valores de
fechas, salarios, códigos, referencias, evidencia u observaciones.
El CSV de Trayectoria contiene las etiquetas formateadas. En las vistas de
extracción, el botón Exportar datos originales CSV conserva los valores
extraídos sin corrección de presentación. Las tablas de Eventos,
Discrepancias y Evidencia permanecen intactas.

CSV con UTF-8 BOM y fechas ISO. No se reemplazan archivos existentes.
Los datos se mantienen en memoria; no subir expedientes ni exportaciones al repo.

## Reglas principales

| Reporte RUSP | Inicio ajustado | Término ajustado |
|---|---|---|
| Q1 | 16 del mes anterior | Último día del mes anterior |
| Q2 | 01 del mismo mes | 15 del mismo mes |

Se consideran meses de diferente duración y años bisiestos. No se rellena una
quincena ausente ni se fusionan reingresos solo por similitud salarial.
Las fechas nominales, ajustadas y propuestas permanecen en la evidencia.

Se agrupan estados RUSP continuos según institución, puesto normalizado, nivel,
tipo de plaza, personal y contratación. Cambios aislados de alta, código, UR,
función o remuneración se conservan como eventos, no como nuevos nombramientos.
Se mantienen cambios de una sola quincena para revisión y superposiciones.

Si una fecha de alta nueva coincide con un corte SINAVID en un episodio
institucional inequívoco, se propone ajustar el límite, sin cruzar otro estado,
una quincena faltante ni resolver a la fuerza reportes simultáneos. Sin corte
coincidente se conserva la fecha ajustada y se reporta el alta como candidata.
Cuando un corte SINAVID no se acompaña de información RUSP, se registra como
evento, nunca se inventa un nombre de puesto.

El sueldo de cada bloque es sueldo_base_tab + compensacion_garantizada de una
misma fila de su última quincena original, no el máximo ni el promedio.
Si falta un componente, el resultado queda vacío. Si hay filas de cierre
incompatibles, se conserva la discrepancia y no se elige arbitrariamente.
Si solo existe SINAVID, se usa el último sueldo básico cotizable del tramo.
Los dos conceptos de sueldo están etiquetados por separado.

### Sueldo neto de RUSP

La tabla de Trayectoria y su CSV conservan todas las columnas originales y
agregan únicamente Sueldo neto, inmediatamente después de Sueldo.
Solo se calcula cuando Concepto sueldo indica RUSP: sueldo base + compensación,
incluso si el tramo también tiene evidencia SINAVID. Se usa el importe de
Sueldo como ingreso gravable mensual y F-Fin como fecha para seleccionar el
año fiscal (2014–2026) y la vigencia del subsidio. Sin fecha válida (incluido
A LA FECHA), tarifa disponible o sueldo válido, el neto queda vacío. Para
sueldos SINAVID también queda vacío. El cálculo se realiza en la presentación
con el módulo calculadora_isr, sin alterar el motor ni el sueldo bruto.
El neto es una estimación que solo considera ISR y subsidio, no otras
deducciones ni el ISR acumulado del tramo.

Las cotizaciones simultáneas se preservan; un período sin registros no demuestra
desempleo. El puesto no se extiende indefinidamente más allá del reporte RUSP.
Para SINAVID abierto se usa la fecha del sistema como corte de cálculo, no como
fecha de emisión; A LA FECHA indica únicamente la vigencia documental de SINAVID.

La comparación institucional es exacta tras normalizar texto; SFP/SABG con
ramo 27 se trata como una correspondencia de trabajo marcada para verificación.
Se puede configurar config/equivalencias.json a partir de la plantilla revisada;
las equivalencias explícitas tienen prioridad y no se añade una tercera entrada.

## Alcance y limitaciones

Esta es una primera implementación conservadora, no una certificación de
nombramientos. A/B/C/D/E son categorías cualitativas de evidencia, no porcentajes
de precisión. La interfaz no verifica identidad: cargar archivos de una sola
persona. La coincidencia de fechas no acredita por sí sola el puesto. Las
variantes de nombres se normalizan de forma limitada; equivalencias nuevas
requieren revisión. Los estados incompletos y las discrepancias ambiguas pueden
producir tramos candidatos separados, no necesariamente empleos distintos.
El análisis salarial por porcentaje solo produce indicios para revisión, no
es un umbral de ascenso. No compara directamente sueldo SINAVID con total RUSP.

## Pruebas

    .\.venv\Scripts\python.exe -m unittest discover -s tests -v

Las pruebas usan datos ficticios. No se incorporan expedientes reales al repositorio.
La exactitud estadística requiere trayectorias validadas de manera independiente.
