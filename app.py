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
    .grande { display: inline-block; text-align: center; padding: 24px 40px; }
    .cifra-grande { color: #E35205; font-size: 56px; font-weight: bold; }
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


def marcas_calidad(horarios):
    """Marca (True/False) qué filas fallan cada regla de calidad."""
    capacidad = horarios["Capacidad del Salon"]
    inscritos = horarios["HSAL_INSCRITOS_SALON"]
    return {
        # Repeticiones de filas idénticas (no cuenta la primera aparición)
        "Duplicados exactos": horarios.duplicated(),
        "Capacidad igual a 0": capacidad == 0,
        # Solo salones con capacidad > 0 (los de 0 tienen su propia regla)
        "Inscritos sobre la capacidad": (capacidad > 0) & (inscritos > capacidad),
        "Sin carrera asignada": horarios["Cod Carreras"].isna(),
    }


def reglas_calidad(horarios):
    """Cuenta las filas afectadas por cada regla de calidad."""
    return {regla: marca.sum() for regla, marca in marcas_calidad(horarios).items()}


def salon_inexistente(horarios, salones):
    """True si la fila tiene un SALO_COD que no está en DW_DIM_SALON.
    Un SALO_COD vacío (clase a distancia) no cuenta como inexistente."""
    codigo = horarios["SALO_COD"]
    return codigo.notna() & ~codigo.isin(salones["SALO_COD"])


def marcar_aptas(horarios, salones):
    """Agrega la columna 'apta': no falla ninguna regla y su salón existe."""
    falla = salon_inexistente(horarios, salones)
    for marca in marcas_calidad(horarios).values():
        falla = falla | marca
    horarios = horarios.copy()
    horarios["apta"] = ~falla
    return horarios


def seccion_aptas(horarios):
    """Indicador grande con el % de filas aptas."""
    total = len(horarios)
    aptas = horarios["apta"].sum()
    return f"""
    <h2>Filas aptas para el análisis</h2>
    <div class="tarjeta grande">
      <div class="cifra-grande">{formato_pct(aptas / total)}</div>
      <div>{formato_cl(aptas)} filas aptas de {formato_cl(total)}</div>
    </div>"""


def seccion_calidad(horarios, salones):
    """Tarjetas con filas afectadas, % del total y semáforo."""
    total = len(horarios)
    conteos = reglas_calidad(horarios)
    conteos["Salón inexistente en DW_DIM_SALON"] = salon_inexistente(horarios, salones).sum()
    tarjetas = ""
    for regla, afectadas in conteos.items():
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
    salones = hojas["DW_DIM_SALON"]
    horarios = marcar_aptas(hojas["BDD_DW_HEC_HORARIOS_SALONES_UTL"], salones)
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
{seccion_aptas(horarios)}
{seccion_calidad(horarios, salones)}
{pie_pagina()}
</body>
</html>"""


if __name__ == "__main__":
    hojas = leer_hojas()
    RUTA_HTML.write_text(armar_pagina(hojas), encoding="utf-8")
    print(f"index.html generado con {len(hojas)} hojas.")
