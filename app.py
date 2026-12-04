# Radar de Ocupación UDLA
# Lee el Excel de horarios y genera index.html (una sola página, sin internet).
# Datos ficticios de capacitación.

from datetime import datetime
from html import escape
from pathlib import Path

import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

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
    .calor { border-collapse: separate; border-spacing: 3px; }
    .calor th { color: #1D252D; padding: 6px 10px; font-size: 13px; }
    .calor td { color: #FFFFFF; font-weight: bold; text-align: center;
                padding: 10px 12px; border-radius: 6px; min-width: 56px; }
    .calor td.vacia { background: #FFFFFF; color: #A0AEC0; }
    .perfil { border-collapse: collapse; font-size: 13px; background: #FFFFFF; }
    .perfil th { background: #1D252D; color: #FFFFFF; padding: 6px 10px; }
    .perfil td { padding: 4px 10px; text-align: right; border-bottom: 1px solid #FBEAE0; }
    .perfil td:first-child { text-align: left; font-weight: bold; color: #1D252D; }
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


def formato_dec(valor):
    """Número con un decimal y coma (21.3 -> 21,3)."""
    return f"{valor:.1f}".replace(".", ",")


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
        # Se ignora la columna 'apta' (no viene del Excel) para comparar filas
        "Duplicados exactos": horarios.drop(columns="apta", errors="ignore").duplicated(),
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


def filas_ocupacion(horarios, sedes):
    """Filas aptas, con HSAL_INCLUIR = SI y % de ocupación numérico.
    Agrega la ocupación (inscritos / capacidad) y el nombre de sede de DW_DIM_SEDE."""
    capacidad = horarios["Capacidad del Salon"]
    datos = horarios.copy()
    # Vacío si la capacidad es 0 o no existe
    datos["ocupacion"] = datos["HSAL_INSCRITOS_SALON"] / capacidad.where(capacidad > 0)
    datos = datos[datos["apta"] & (datos["HSAL_INCLUIR"] == "SI") & datos["ocupacion"].notna()]
    return datos.merge(sedes[["SEDE_COD", "SEDE_DESC"]], on="SEDE_COD", how="left")


def grafico_barras_sede(datos):
    """Gráfico de barras SVG: ocupación promedio por sede, una barra por periodo."""
    tabla = datos.pivot_table(index="SEDE_DESC", columns="PACA_COD",
                              values="ocupacion", aggfunc="mean")
    # Orden de mayor a menor según la ocupación promedio de la sede (ambos periodos)
    orden = datos.groupby("SEDE_DESC")["ocupacion"].mean().sort_values(ascending=False).index
    tabla = tabla.loc[orden]
    periodos = list(tabla.columns)
    colores = {periodos[0]: "#A0AEC0", periodos[-1]: "#E35205"}

    alto_util, base_y, izquierda = 220, 260, 40
    ancho_barra, separacion, ancho_grupo = 34, 4, 120
    maximo = max(1.0, tabla.max().max())
    ancho_total = izquierda + ancho_grupo * len(tabla) + 20
    svg = [f'<svg width="{ancho_total}" height="320" font-family="Calibri, Arial">']
    svg.append(f'<line x1="{izquierda}" y1="{base_y}" x2="{ancho_total - 10}" '
               f'y2="{base_y}" stroke="#A0AEC0"/>')

    for i, (sede, fila) in enumerate(tabla.iterrows()):
        x_grupo = izquierda + i * ancho_grupo + 20
        for j, periodo in enumerate(periodos):
            valor = fila[periodo]
            if pd.isna(valor):
                continue
            alto = valor / maximo * alto_util
            x = x_grupo + j * (ancho_barra + separacion)
            svg.append(f'<rect x="{x}" y="{base_y - alto:.1f}" width="{ancho_barra}" '
                       f'height="{alto:.1f}" rx="3" fill="{colores[periodo]}"/>')
            svg.append(f'<text x="{x + ancho_barra / 2}" y="{base_y - alto - 5:.1f}" '
                       f'text-anchor="middle" font-size="12" fill="#1D252D">'
                       f'{formato_pct(valor)}</text>')
        centro = x_grupo + ancho_barra + separacion / 2
        svg.append(f'<text x="{centro}" y="{base_y + 20}" text-anchor="middle" '
                   f'font-size="13" fill="#5A646E">{escape(sede)}</text>')

    # Leyenda
    for j, periodo in enumerate(periodos):
        x = izquierda + j * 110
        svg.append(f'<rect x="{x}" y="295" width="14" height="14" rx="2" fill="{colores[periodo]}"/>')
        svg.append(f'<text x="{x + 20}" y="307" font-size="13" fill="#5A646E">{periodo}</text>')
    svg.append("</svg>")
    return "".join(svg)


def seccion_ocupacion(horarios, sedes):
    """Sección Ocupación con el gráfico por sede."""
    datos = filas_ocupacion(horarios, sedes)
    return f"""
    <h2>Ocupación</h2>
    <div class="tarjeta">
      <h3>Ocupación promedio por sede y periodo</h3>
      {grafico_barras_sede(datos)}
      <div>Base: {formato_cl(len(datos))} filas aptas, con HSAL_INCLUIR = SI y ocupación calculable.</div>
    </div>"""


DIAS = ["LUN", "MAR", "MIE", "JUE", "VIE", "SAB"]
NOMBRES_DIA = {"LUN": "Lunes", "MAR": "Martes", "MIE": "Miércoles",
               "JUE": "Jueves", "VIE": "Viernes", "SAB": "Sábado"}


def hora_inicio(valor):
    """Convierte 830 / 1330 / "13:30" a texto "08:30". Vacío si no hay hora."""
    if pd.isna(valor):
        return None
    texto = str(valor).strip()
    if ":" in texto:
        horas, minutos = texto.split(":")[:2]
    else:
        numero = int(float(texto))
        horas, minutos = numero // 100, numero % 100
    return f"{int(horas):02d}:{int(minutos):02d}"


def color_calor(proporcion):
    """Mezcla del gris #A0AEC0 (0) al naranjo #E35205 (1)."""
    gris, naranjo = (0xA0, 0xAE, 0xC0), (0xE3, 0x52, 0x05)
    rgb = [round(g + (n - g) * proporcion) for g, n in zip(gris, naranjo)]
    return "#{:02X}{:02X}{:02X}".format(*rgb)


def seccion_mapa_calor(horarios, sedes):
    """Mapa de calor: ocupación promedio por día (filas) y bloque horario (columnas)."""
    datos = filas_ocupacion(horarios, sedes)
    datos["bloque"] = datos["HSAL_HORA_INI"].map(hora_inicio)
    tabla = datos.pivot_table(index="HSAL_DIA", columns="bloque",
                              values="ocupacion", aggfunc="mean")
    tabla = tabla.reindex(index=[d for d in DIAS if d in tabla.index],
                          columns=sorted(tabla.columns))  # "08:30" < "13:30" ordena bien
    minimo, maximo = tabla.min().min(), tabla.max().max()

    encabezado = "".join(f"<th>{bloque}</th>" for bloque in tabla.columns)
    filas = ""
    for dia, fila in tabla.iterrows():
        celdas = ""
        for valor in fila:
            if pd.isna(valor):
                celdas += '<td class="vacia">–</td>'
            else:
                proporcion = (valor - minimo) / (maximo - minimo)
                celdas += (f'<td style="background:{color_calor(proporcion)}">'
                           f"{formato_pct(valor)}</td>")
        filas += f"<tr><th>{NOMBRES_DIA[dia]}</th>{celdas}</tr>"

    # Frases explicativas calculadas desde la tabla
    dia_max, bloque_max = tabla.stack().idxmax()
    dia_min, bloque_min = tabla.stack().idxmin()
    texto = (f"Cada celda muestra la ocupación promedio de los salones (inscritos / capacidad) "
             f"según el día y la hora de inicio del bloque; más naranjo significa más lleno. "
             f"La mayor ocupación está el {NOMBRES_DIA[dia_max].lower()} a las {bloque_max} "
             f"({formato_pct(tabla.loc[dia_max, bloque_max])}) y la menor el "
             f"{NOMBRES_DIA[dia_min].lower()} a las {bloque_min} "
             f"({formato_pct(tabla.loc[dia_min, bloque_min])}).")
    return f"""
    <h2>Mapa de calor</h2>
    <div class="tarjeta">
      <h3>Ocupación promedio por día y bloque horario</h3>
      <table class="calor"><tr><th></th>{encabezado}</tr>{filas}</table>
      <p>{texto}</p>
    </div>"""


def perfil_salones(horarios):
    """Una fila por salón: secciones, capacidad, ocupación y % por franja horaria.
    Usa filas aptas con % de ocupación numérico."""
    capacidad = horarios["Capacidad del Salon"]
    datos = horarios.copy()
    datos["ocupacion"] = datos["HSAL_INSCRITOS_SALON"] / capacidad.where(capacidad > 0)
    datos = datos[datos["apta"] & datos["ocupacion"].notna()]
    hora = datos["HSAL_HORA_INI"].map(hora_inicio)  # "08:30": el texto ordena como la hora
    datos["manana"] = hora < "13:00"
    datos["tarde"] = (hora >= "13:00") & (hora < "18:30")
    datos["noche"] = hora >= "18:30"
    datos["sabado"] = datos["HSAL_DIA"] == "SAB"
    perfil = datos.groupby("SALO_COD").agg(
        secciones=("ocupacion", "size"),
        capacidad=("Capacidad del Salon", "max"),
        ocupacion=("ocupacion", "mean"),
        pct_manana=("manana", "mean"),
        pct_tarde=("tarde", "mean"),
        pct_noche=("noche", "mean"),
        pct_sabado=("sabado", "mean"),
    )
    return perfil.sort_values("secciones", ascending=False)


VARIABLES = ["secciones", "capacidad", "ocupacion", "pct_manana",
             "pct_tarde", "pct_noche", "pct_sabado"]
# Nombres propuestos por Claude a partir del promedio de cada grupo (validar con el equipo)
NOMBRES_GRUPO = {1: "Nocturnos y sabatinos", 2: "Grandes de mañana",
                 3: "Diurnos de semana", 4: "Más usados y llenos"}
COLORES_GRUPO = {1: "#1D252D", 2: "#A0AEC0", 3: "#8C4A2F", 4: "#E35205"}


def agregar_grupos(perfil):
    """Estandariza las 7 variables y agrupa los salones con K-means (4 grupos)."""
    escaladas = StandardScaler().fit_transform(perfil[VARIABLES])
    modelo = KMeans(n_clusters=4, random_state=42, n_init=10)
    perfil = perfil.copy()
    perfil["grupo"] = modelo.fit_predict(escaladas) + 1  # grupos 1 a 4
    return perfil


def grafico_puntos(perfil):
    """Gráfico de puntos SVG: ocupación promedio (X) vs. secciones (Y), color por grupo."""
    ancho, alto, margen = 640, 360, 50
    x_min, x_max = perfil["ocupacion"].min() - 0.02, perfil["ocupacion"].max() + 0.02
    y_max = perfil["secciones"].max() + 5

    def x_de(valor):
        return margen + (valor - x_min) / (x_max - x_min) * (ancho - 2 * margen)

    def y_de(valor):
        return alto - margen - valor / y_max * (alto - 2 * margen)

    svg = [f'<svg width="{ancho + 200}" height="{alto}" font-family="Calibri, Arial">']
    # Ejes
    svg.append(f'<line x1="{margen}" y1="{alto - margen}" x2="{ancho - margen}" '
               f'y2="{alto - margen}" stroke="#A0AEC0"/>')
    svg.append(f'<line x1="{margen}" y1="{margen}" x2="{margen}" y2="{alto - margen}" '
               f'stroke="#A0AEC0"/>')
    for paso in range(0, 6):
        valor = x_min + paso * (x_max - x_min) / 5
        svg.append(f'<text x="{x_de(valor):.1f}" y="{alto - margen + 18}" text-anchor="middle" '
                   f'font-size="11" fill="#5A646E">{formato_pct(valor)}</text>')
        secciones = round(paso * y_max / 5)
        svg.append(f'<text x="{margen - 8}" y="{y_de(secciones) + 4:.1f}" text-anchor="end" '
                   f'font-size="11" fill="#5A646E">{secciones}</text>')
    svg.append(f'<text x="{ancho / 2}" y="{alto - 8}" text-anchor="middle" font-size="13" '
               f'fill="#1D252D">Ocupación promedio</text>')
    svg.append(f'<text x="14" y="{alto / 2}" text-anchor="middle" font-size="13" fill="#1D252D" '
               f'transform="rotate(-90 14 {alto / 2})">Secciones</text>')
    # Puntos
    for salon, fila in perfil.iterrows():
        svg.append(f'<circle cx="{x_de(fila["ocupacion"]):.1f}" cy="{y_de(fila["secciones"]):.1f}" '
                   f'r="6" fill="{COLORES_GRUPO[int(fila["grupo"])]}" fill-opacity="0.85">'
                   f'<title>{escape(str(salon))} · grupo {int(fila["grupo"])}</title></circle>')
    # Leyenda
    for i, (grupo, nombre) in enumerate(NOMBRES_GRUPO.items()):
        y = margen + i * 24
        svg.append(f'<circle cx="{ancho + 10}" cy="{y}" r="6" fill="{COLORES_GRUPO[grupo]}"/>')
        svg.append(f'<text x="{ancho + 22}" y="{y + 4}" font-size="13" fill="#5A646E">'
                   f'{grupo}. {nombre}</text>')
    svg.append("</svg>")
    return "".join(svg)


def seccion_cluster(perfil):
    """Gráfico de puntos y una tarjeta por grupo con sus promedios."""
    promedios = perfil.groupby("grupo")[VARIABLES].mean()
    tarjetas = ""
    for grupo, fila in promedios.iterrows():
        cantidad = (perfil["grupo"] == grupo).sum()
        tarjetas += f"""
        <div class="tarjeta" style="border-top: 6px solid {COLORES_GRUPO[grupo]}">
          <h3>Grupo {grupo} · {NOMBRES_GRUPO[grupo]}</h3>
          <div><span class="cifra">{formato_cl(cantidad)}</span> salones</div>
          <div>Secciones: {formato_dec(fila['secciones'])}</div>
          <div>Capacidad: {formato_dec(fila['capacidad'])}</div>
          <div>Ocupación: {formato_pct(fila['ocupacion'])}</div>
          <div>Mañana: {formato_pct(fila['pct_manana'])} · Tarde: {formato_pct(fila['pct_tarde'])}</div>
          <div>Noche: {formato_pct(fila['pct_noche'])} · Sábado: {formato_pct(fila['pct_sabado'])}</div>
        </div>"""
    return f"""
    <h2>Clúster de salones</h2>
    <div class="tarjeta">
      <h3>Ocupación promedio vs. secciones (K-means, 4 grupos)</h3>
      {grafico_puntos(perfil)}
    </div>
    <div class="tarjetas" style="margin-top:16px">{tarjetas}</div>
    <p>Nombres propuestos por Claude. Validar con el equipo.</p>"""


def seccion_perfil_salones(perfil):
    """Tabla con el perfil de cada salón y su grupo."""
    filas = ""
    for salon, fila in perfil.iterrows():
        filas += (f"<tr><td>{escape(str(salon))}</td>"
                  f"<td>{formato_cl(fila['secciones'])}</td>"
                  f"<td>{formato_cl(fila['capacidad'])}</td>"
                  f"<td>{formato_pct(fila['ocupacion'])}</td>"
                  f"<td>{formato_pct(fila['pct_manana'])}</td>"
                  f"<td>{formato_pct(fila['pct_tarde'])}</td>"
                  f"<td>{formato_pct(fila['pct_noche'])}</td>"
                  f"<td>{formato_pct(fila['pct_sabado'])}</td>"
                  f"<td>{int(fila['grupo'])}. {NOMBRES_GRUPO[int(fila['grupo'])]}</td></tr>")
    return f"""
    <h2>Perfil de salones</h2>
    <div class="tarjeta">
      <h3>{formato_cl(len(perfil))} salones · filas aptas con ocupación calculable</h3>
      <table class="perfil">
        <tr><th>Salón</th><th>Secciones</th><th>Capacidad</th><th>Ocupación promedio</th>
            <th>% mañana<br>(antes 13:00)</th><th>% tarde<br>(13:00–18:29)</th>
            <th>% noche<br>(18:30 o después)</th><th>% sábado</th><th>Grupo</th></tr>
        {filas}
      </table>
    </div>"""


def pie_pagina():
    return ('<div class="pie">Elaborado con apoyo de IA (Claude). Revisado por: ____ '
            "· Datos ficticios de capacitación</div>")


def armar_pagina(hojas):
    """Junta todas las secciones en un solo HTML."""
    fecha = datetime.now().strftime("%d-%m-%Y %H:%M")
    salones = hojas["DW_DIM_SALON"]
    horarios = marcar_aptas(hojas["BDD_DW_HEC_HORARIOS_SALONES_UTL"], salones)
    perfil = agregar_grupos(perfil_salones(horarios))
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
{seccion_ocupacion(horarios, hojas["DW_DIM_SEDE"])}
{seccion_mapa_calor(horarios, hojas["DW_DIM_SEDE"])}
{seccion_cluster(perfil)}
{seccion_perfil_salones(perfil)}
{pie_pagina()}
</body>
</html>"""


if __name__ == "__main__":
    hojas = leer_hojas()
    RUTA_HTML.write_text(armar_pagina(hojas), encoding="utf-8")
    print(f"index.html generado con {len(hojas)} hojas.")
