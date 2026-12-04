# Radar de Ocupación UDLA
# Lee el Excel de horarios y genera index.html (una sola página, sin internet).
# Datos ficticios de capacitación.

from datetime import datetime
from html import escape
from pathlib import Path

import pandas as pd

CARPETA = Path(__file__).parent
RUTA_EXCEL = CARPETA / "datos" / "Horarios_salones_PRUEBA_datos_ficticios.xlsx"
RUTA_HTML = CARPETA / "index.html"


def formato_cl(numero):
    """Formatea un entero con punto de miles (2000 -> 2.000)."""
    return f"{numero:,.0f}".replace(",", ".")


def leer_hojas():
    """Lee las 4 hojas del Excel en un diccionario {nombre_hoja: tabla}."""
    return pd.read_excel(RUTA_EXCEL, sheet_name=None)


def estilos():
    """CSS de la página con los colores DGAI."""
    return """
    body { font-family: Calibri, Arial, sans-serif; background: #FFFFFF;
           color: #5A646E; margin: 0; padding: 32px; }
    h1 { color: #1D252D; margin: 0 0 4px 0; }
    h2 { color: #1D252D; margin-top: 32px; }
    .fecha { color: #A0AEC0; margin-bottom: 24px; }
    .tarjetas { display: flex; flex-wrap: wrap; gap: 16px; }
    .tarjeta { background: #FBEAE0; border-radius: 12px; padding: 16px 20px;
               box-shadow: 0 2px 6px rgba(0,0,0,0.08); min-width: 220px; }
    .tarjeta h3 { color: #1D252D; margin: 0 0 8px 0; font-size: 15px; }
    .cifra { color: #E35205; font-size: 28px; font-weight: bold; }
    .semaforo { margin-top: 8px; font-weight: bold; color: #1D252D; }
    .luz { display: inline-block; width: 14px; height: 14px; border-radius: 50%;
           margin-right: 6px; vertical-align: middle; }
    .pie { margin-top: 40px; padding-top: 12px; border-top: 1px solid #A0AEC0;
           font-size: 13px; color: #5A646E; }
    """


def seccion_hojas(hojas):
    """Una tarjeta por hoja con su número de filas y columnas."""
    tarjetas = ""
    for nombre, tabla in hojas.items():
        filas, columnas = tabla.shape
        tarjetas += f"""
        <div class="tarjeta">
          <h3>{escape(nombre)}</h3>
          <div><span class="cifra">{formato_cl(filas)}</span> filas</div>
          <div><span class="cifra">{formato_cl(columnas)}</span> columnas</div>
        </div>"""
    return f'<h2>Hojas del Excel</h2><div class="tarjetas">{tarjetas}</div>'


def formato_pct(valor):
    """Formatea un porcentaje con coma decimal (0.779 -> 77,9%)."""
    return f"{valor * 100:.1f}%".replace(".", ",")


def color_semaforo(proporcion):
    """Verde < 1%, amarillo 1–5%, rojo > 5%."""
    if proporcion < 0.01:
        return "#13612E", "Verde"
    if proporcion <= 0.05:
        return "#D9A400", "Amarillo"
    return "#B82105", "Rojo"


def reglas_calidad(horarios):
    """Cuenta las filas afectadas por cada regla de calidad."""
    capacidad = horarios["Capacidad del Salon"]
    inscritos = horarios["HSAL_INSCRITOS_SALON"]
    return {
        # Repeticiones de filas idénticas (no cuenta la primera aparición)
        "Duplicados exactos": horarios.duplicated().sum(),
        "Capacidad igual a 0": (capacidad == 0).sum(),
        # Solo salones con capacidad > 0 (los de 0 tienen su propia regla)
        "Inscritos sobre la capacidad": ((capacidad > 0) & (inscritos > capacidad)).sum(),
        "Sin carrera asignada": horarios["Cod Carreras"].isna().sum(),
    }


def seccion_calidad(horarios):
    """Cuatro tarjetas con filas afectadas, % del total y semáforo."""
    total = len(horarios)
    tarjetas = ""
    for regla, afectadas in reglas_calidad(horarios).items():
        proporcion = afectadas / total
        color, etiqueta = color_semaforo(proporcion)
        tarjetas += f"""
        <div class="tarjeta">
          <h3>{regla}</h3>
          <div><span class="cifra">{formato_cl(afectadas)}</span> filas</div>
          <div>{formato_pct(proporcion)} del total ({formato_cl(total)})</div>
          <div class="semaforo"><span class="luz" style="background:{color}"></span>{etiqueta}</div>
        </div>"""
    return f'<h2>Calidad de los datos</h2><div class="tarjetas">{tarjetas}</div>'


def pie_pagina():
    return ('<div class="pie">Elaborado con apoyo de IA (Claude). Revisado por: ____ '
            "· Datos ficticios de capacitación</div>")


def armar_pagina(hojas):
    """Junta todas las secciones en un solo HTML."""
    fecha = datetime.now().strftime("%d-%m-%Y %H:%M")
    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>Radar de Ocupación UDLA</title>
<style>{estilos()}</style>
</head>
<body>
<h1>Radar de Ocupación UDLA</h1>
<div class="fecha">Generado el {fecha}</div>
{seccion_hojas(hojas)}
{seccion_calidad(hojas["BDD_DW_HEC_HORARIOS_SALONES_UTL"])}
{pie_pagina()}
</body>
</html>"""


if __name__ == "__main__":
    hojas = leer_hojas()
    RUTA_HTML.write_text(armar_pagina(hojas), encoding="utf-8")
    print(f"index.html generado con {len(hojas)} hojas.")
