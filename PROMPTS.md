# Prompts · Sesión 4 · Radar de Ocupación

Ciclo de cada paso: **pegar el prompt → Claude construye → refrescar index.html (F5) → revisar la cifra → guardar la versión**.

Para guardar una versión, después de cada paso:
> Guarda esta versión con el mensaje del paso.

---

## Paso 1 · Página base
> Lee REQUERIMIENTO.md y haz el paso 1.

Después:
> Inicia el repositorio Git y guarda esta versión.

Abre `index.html` con doble clic.
Revisa: 4 hojas · horarios con 2.000 filas y 27 columnas · DW_DIM_SALON 61 · DW_DIM_SEDE 6 · DW_DIM_CARRERA 10.

## Paso 2 · Semáforo de calidad
> Haz el paso 2.

Revisa: ____ duplicados · ____ con capacidad 0 · ____ inscritos sobre capacidad · ____ sin carrera.
Si una cifra no cuadra: **"¿Cómo calculaste esta cifra? Muéstrame 3 filas de ejemplo."**

## Paso 3 · Filas aptas
> Haz el paso 3.

Revisa: % de filas aptas ____ · salones inexistentes ____.

## Paso 4 · Ocupación por sede
> Haz el paso 4.

Revisa: sede con mayor ocupación ____ · filas analizadas ____.
Iteración: *"¿Qué sede cambió más entre 202510 y 202610?"*

## Paso 5 · Mapa de calor
> Haz el paso 5.

Revisa: día y bloque con mayor ocupación ____ · día más bajo ____.
Extra Git: *"Muéstrame qué cambió entre la versión anterior y esta."*

## Paso 6 · Romper y volver
> Cambia todos los colores a verde fosforescente y borra el título.

Refresca: la página quedó fea. Ahora:
> Muéstrame el historial de versiones.
> Descarta este cambio y vuelve a la última versión guardada.

Refresca: la página vuelve a estar como en el paso 5.

## Paso 7a · Perfil de salones
> Haz el paso 7a.

Revisa: número de salones ____ · que no aparezcan NR ni Z999.

## Paso 7b · Clúster
> Haz el paso 7b.

Revisa: 4 grupos · cuántos salones tiene cada uno ____.
Iteraciones:
> ¿Por qué el salón ____ quedó en el grupo ____?
> Cambia el nombre del grupo ____ a "________".

## Paso 8 · Integrar
> Haz el paso 8.

## Cierre
> Resume en 5 líneas qué hace esta app y qué cambió en cada versión.

---
**Si te atrasas:** copia `rescate/paso_N/app.py` sobre tu `app.py` y pide: *"Ejecuta app.py y guarda esta versión con el mensaje 'Rescate paso N'"*.
