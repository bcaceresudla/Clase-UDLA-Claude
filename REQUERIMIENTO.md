# REQUERIMIENTO · Radar de Ocupación UDLA
Curso Claude · Universidad de las Américas (UDLA) · Sesión 4
Versión 1.0 · diciembre 2026 · Datos ficticios de capacitación

---

## 0. Instrucciones para Claude Code (léelas primero)

Contexto: el alumno te usa desde la pestaña **Code** de la app de escritorio de Claude, en un entorno Local, con la carpeta `radar-ocupacion` abierta. El entorno ya fue preparado con el requerimiento de instalación del curso (Git, Python 3.14, uv y la carpeta `udla-claude` con su entorno `.venv`).

Tu rol: eres el desarrollador que construye junto al alumno una app de análisis **paso a paso**. El alumno es analista de datos, no programador. Lo importante es que vea resultados parciales y entienda cada cambio.

### Modo de trabajo (obligatorio)
1. Trabaja **un paso a la vez**. Haz solo el paso que el alumno te pida ("haz el paso 3"). No adelantes pasos ni "mejores" partes que no se pidieron.
2. Cada paso es un cambio **pequeño** (debe tomarte menos de 5 minutos).
3. Al terminar un paso:
   - ejecuta `app.py` para regenerar `index.html`;
   - dile al alumno: "Refresca index.html en el navegador (F5)";
   - resume en **máximo 3 líneas** qué cambió en la página y cuáles son las cifras principales;
   - **DETENTE** y espera. No sigas al siguiente paso.
4. **No hagas commits por tu cuenta.** Solo cuando el alumno lo pida ("guarda esta versión"). Usa el mensaje de commit indicado en cada paso.
5. Si algo del Excel no calza con este documento (nombres de columnas, formatos), **pregunta antes de asumir**. Muestra lo que encontraste.
6. Si el alumno dice que una cifra no le cuadra, **no ajustes el código para que cuadre**: explica cómo la calculaste, muestra 3 filas de ejemplo y busquen juntos la diferencia.
7. Explica en español simple. Sin jerga innecesaria.

### Cómo ejecutar
- Desde la carpeta `radar-ocupacion`: `uv run python app.py`
- Si `uv` no encuentra el entorno, usa el `.venv` de la carpeta `udla-claude` (carpeta padre) o, como último recurso, `python app.py` / `py app.py`.
- Si falta alguna librería (pandas, openpyxl, scikit-learn), avísale al alumno e instálala con `uv pip install <librería>`.

---

## 1. Objetivo

Construir **Radar de Ocupación**: una página web (`index.html`) que muestra la calidad, el análisis y un clúster de los salones a partir del Excel de horarios. La app crece en 8 pasos y cada paso queda guardado como una versión en Git.

## 2. Estructura de la carpeta

```
radar-ocupacion/
├── REQUERIMIENTO.md     ← este documento
├── datos/
│   └── Horarios_salones_PRUEBA_datos_ficticios.xlsx
├── CLAUDE.md            ← apunta a este documento
├── PROMPTS.md           ← prompts del alumno
├── rescate/             ← app.py de referencia por paso (no lo leas salvo que te lo pidan)
├── app.py               ← lo creas en el paso 1 y crece en cada paso
└── index.html           ← lo genera app.py (doble clic para abrir)
```

Arquitectura: **un solo script** (`app.py`) que lee el Excel y escribe **un solo archivo** (`index.html`). Nada más. Sin servidor, sin otros scripts, sin skills.

## 3. Reglas técnicas

- Python 3 con **pandas, openpyxl y scikit-learn**. Ninguna otra librería sin preguntar.
- **Nunca modifiques el Excel** de `datos/`.
- `app.py` corto, ordenado en funciones (una por sección de la página), comentado en español, con variables en español.
- `index.html`: un solo archivo, **sin librerías ni fuentes de internet**. Gráficos en **SVG generado por Python**. Debe abrirse con doble clic.
- Cifras con formato chileno: miles con punto (2.000) y decimales con coma (77,9%).
- Cada sección nueva se agrega **debajo** de las anteriores, sin romper lo que ya existe.

## 4. Diseño visual

- Fuente: Calibri (alternativa: Arial).
- Colores DGAI: naranjo `#E35205` (principal), carbón `#1D252D` (títulos), gris texto `#5A646E`, gris datos `#A0AEC0`, durazno `#FBEAE0` (fondos de tarjeta).
- Verde `#13612E` y rojo `#B82105` **solo** para bueno/malo (semáforos). Amarillo para alerta: `#D9A400`.
- Tarjetas con bordes redondeados y sombra suave. Fondo blanco.
- Pie de página: **"Elaborado con apoyo de IA (Claude). Revisado por: ____ · Datos ficticios de capacitación"**.

## 5. Definiciones

- **% de ocupación** = inscritos / capacidad. Vacío si la capacidad es 0 o no existe.
- **Fila apta** = fila que no falla ninguna regla de calidad del paso 2 y cuyo salón existe en la hoja `DW_DIM_SALON`. Un `SALO_COD` vacío (clases a distancia) **no** cuenta como salón inexistente.
- **Sede**: usa el nombre de `DW_DIM_SEDE` (unido por `SEDE_COD`), no la columna `Sede`, que trae nombres mal escritos.
- **Hora de inicio**: `HSAL_HORA_INI` viene como número (830, 1330) y a veces como texto ("13:30"). Convierte ambos formatos a hora.
- **Duplicado exacto** = fila idéntica a otra en todas sus columnas (cuenta las repeticiones, no la primera aparición).

---

## 6. Pasos

### Paso 1 · Página base
**Qué hacer:** crea `app.py` que lea las 4 hojas del Excel y genere `index.html` con el título "Radar de Ocupación UDLA", la fecha de generación y una tarjeta por hoja con su número de filas y columnas.
**Git (cuando el alumno lo pida):** inicia el repositorio (`git init`), crea un `.gitignore` para Python (`__pycache__/`, `.venv/`, `.env`) y guarda la versión.
**Commit:** `Paso 1: página base`
**Aceptación:** la página abre con doble clic y muestra 4 tarjetas.

### Paso 2 · Semáforo de calidad
**Qué hacer:** agrega la sección "Calidad de los datos" con 4 tarjetas, una por regla:
1. Duplicados exactos
2. Capacidad igual a 0
3. Inscritos sobre la capacidad
4. Sin carrera asignada

Cada tarjeta muestra: filas afectadas, % del total y un semáforo (verde < 1%, amarillo 1–5%, rojo > 5%).
Para "Inscritos sobre la capacidad" considera solo filas con capacidad mayor que 0 (las de capacidad 0 ya se cuentan en su propia regla).
**Commit:** `Paso 2: semáforo de calidad`
**Aceptación:** 4 tarjetas con número, porcentaje y color.

### Paso 3 · Filas aptas
**Qué hacer:** marca cada fila como apta o no apta (ver definiciones). Agrega arriba de la sección de calidad un indicador grande con el **% de filas aptas** y el número de filas aptas / total. Agrega también una tarjeta con las filas cuyo salón no existe en `DW_DIM_SALON`.
**Commit:** `Paso 3: filas aptas`
**Aceptación:** indicador grande visible; las secciones siguientes usarán solo filas aptas.

### Paso 4 · Ocupación por sede
**Qué hacer:** usa solo filas aptas, con `HSAL_INCLUIR = SI` y % de ocupación numérico. Agrega la sección "Ocupación" con un gráfico de barras SVG: ocupación promedio por sede, con una barra por periodo (202510 y 202610), ordenado de mayor a menor. Muestra el valor sobre cada barra.
**Commit:** `Paso 4: ocupación por sede`
**Aceptación:** gráfico con las sedes, dos barras por sede, valores visibles.

### Paso 5 · Mapa de calor
**Qué hacer:** con el mismo filtro del paso 4, agrega un mapa de calor de ocupación promedio por **día** (filas, de lunes a sábado) y **bloque horario** (columnas, en orden cronológico). Escala de color del gris `#A0AEC0` (baja) al naranjo `#E35205` (alta), con el valor en cada celda. Debajo, escribe 2 frases que expliquen qué muestra.
**Commit:** `Paso 5: mapa de calor`
**Aceptación:** tabla de colores legible; se identifica el día y bloque de mayor ocupación.

### Paso 6 · Romper y volver (práctica de Git)
Este paso **no agrega nada** a la app. El alumno te pedirá un cambio que estropea la página (por ejemplo, colores fosforescentes o borrar el título). Hazlo sin objetar: es parte del ejercicio.
Luego, cuando lo pida:
- muestra el historial de versiones de forma simple (`git log --oneline`), explicando cada línea;
- descarta los cambios no guardados y vuelve a la última versión (`git restore .`);
- regenera `index.html` y confirma que volvió a verse como en el paso 5.
Si el alumno ya había guardado el cambio malo, usa `git revert` (no `reset --hard`) y explica la diferencia en una frase.
**Commit:** ninguno nuevo (o el del revert).

### Paso 7a · Perfil de salones (en una rama)
**Git primero:** crea la rama `cluster` y cámbiate a ella (`git switch -c cluster`). Explica en una frase qué es una rama.
**Qué hacer:** con filas aptas y % de ocupación numérico, agrega una tabla con **una fila por salón** y estas columnas:
- secciones (cantidad de filas)
- capacidad
- ocupación promedio
- % de secciones en la mañana (antes de 13:00)
- % en la tarde (13:00 a 18:29)
- % en la noche (18:30 o después)
- % en sábado

Si los cortes de horario no calzan con los bloques del Excel, muéstrale los bloques al alumno y pregunta.
**Commit:** `Paso 7a: perfil de salones`
**Aceptación:** una fila por salón, ningún salón inexistente (por ejemplo NR o Z999).

### Paso 7b · Clúster K-means
**Qué hacer:**
1. Estandariza las 7 variables de la tabla (`StandardScaler`).
2. Agrupa los salones con **K-means en 4 grupos**, `random_state=42`, `n_init=10`.
3. Agrega a la página:
   - un **gráfico de puntos SVG**: ocupación promedio (eje X) vs. secciones (eje Y), un color por grupo, con leyenda;
   - **una tarjeta por grupo** con: cantidad de salones, promedio de cada variable y un **nombre corto propuesto** que lo describa (por ejemplo "Saturados de mañana");
   - una columna **"grupo"** en la tabla del paso 7a.
4. En una línea bajo las tarjetas: "Nombres propuestos por Claude. Validar con el equipo."

Cuando el alumno pregunte por qué un salón quedó en un grupo, compara sus valores con el promedio de su grupo y del grupo más cercano.
Si el alumno pide renombrar un grupo, cambia solo el nombre.
**Commit:** `Paso 7b: clúster de salones`
**Aceptación:** 4 grupos visibles en el gráfico y en las tarjetas; el resultado es el mismo cada vez que se ejecuta.

### Paso 8 · Integrar
**Qué hacer:** vuelve a la rama principal (`git switch main`), une la rama `cluster` (`git merge cluster`), regenera `index.html` y muestra el historial completo (`git log --oneline --graph`).
**Aceptación:** en la rama principal la página muestra el clúster; el historial muestra todas las versiones.

### Cierre
Cuando el alumno lo pida, resume en 5 líneas qué hace la app y qué cambió en cada versión (a partir del historial de Git).

---

## 7. Qué NO hacer
- No crear otros scripts, carpetas, skills, comandos ni agentes.
- No usar librerías de internet en la página (Chart.js, Google Fonts, CDNs).
- No modificar ni borrar el Excel.
- No hacer `git push`, `reset --hard` ni borrar ramas sin que el alumno lo pida.
- No incluir cifras inventadas: todo número de la página sale del Excel.
- No avanzar al siguiente paso sin que el alumno lo pida.
