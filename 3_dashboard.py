"""Etapa 3: crea salida/dashboard.html, un solo archivo que funciona sin internet.

Lee datos/contratos_preparados.csv. Las cifras de cada entidad se calculan aquí;
la página solo las muestra y cambia de entidad con el filtro.
"""

import json
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
DATOS = RAIZ / "datos"
SALIDA = RAIZ / "salida"
PLANTILLA = Path(__file__).resolve().parent / "plantilla_dashboard.html"
ENTIDAD_INICIAL = "INVIAS"
TIPOS = ["Interventoría", "Consultoría", "Obra"]
RANGOS = [
    "Hasta $100 millones",
    "Más de $100 a $1.000 millones",
    "Más de $1.000 a $10.000 millones",
    "Más de $10.000 millones",
    "Sin valor registrado",
]


def grupo(contratos):
    """Cantidad y valor total de un grupo de contratos."""
    return {"n": len(contratos), "valor": int(contratos["valor_del_contrato"].sum())}


def prorrogas(contratos):
    """Cantidad, prorrogados y mediana de días adicionados entre los prorrogados."""
    dias = contratos.loc[contratos["prorrogado"], "dias_adicionados"]
    return {
        "n": len(contratos),
        "prorrogados": len(dias),
        "mediana": float(dias.median()) if len(dias) else None,
    }


def concentracion(base):
    return {
        "total": prorrogas(base),
        "tipo": [{"nombre": t, **prorrogas(base[base["tipo_de_contrato"] == t])} for t in TIPOS],
        "rango": [{"nombre": r, **prorrogas(base[base["rango_valor"] == r])} for r in RANGOS],
    }


def caracteristicas(base):
    """Cuántos prorrogados y no prorrogados tienen cada característica."""
    plazo = (
        base["fecha_de_fin_del_contrato"] - base["fecha_de_inicio_del_contrato"]
    ).dt.days - base["dias_adicionados"]
    modalidad = base["modalidad_de_contratacion"]
    condiciones = {
        "Es interventoría": base["tipo_de_contrato"] == "Interventoría",
        "Es obra": base["tipo_de_contrato"] == "Obra",
        "Vale más de $1.000 millones": base["valor_del_contrato"] > 1e9,
        "Plazo original de más de un año (estimado)": plazo > 365,
        "Se contrató por concurso de méritos abierto": modalidad == "Concurso de méritos abierto",
        "Se contrató por mínima cuantía": modalidad == "Mínima cuantía",
    }
    si = base["prorrogado"]
    return [
        {"nombre": nombre, "si": int((c & si).sum()), "no": int((c & ~si).sum())}
        for nombre, c in condiciones.items()
    ]


def filas(contratos):
    """Contratos para las tablas."""
    lista = []
    for c in contratos.itertuples():
        objeto = " ".join(str(c.objeto_del_contrato).split())
        fila = {
            "id": c.id_contrato,
            "objeto": objeto,
            "tipo": c.tipo_de_contrato,
            "estado": c.estado_contrato,
            "fin": c.fecha_de_fin_del_contrato.strftime("%Y-%m-%d"),
            "dias": int(c.dias_para_vencer),
            "valor": int(c.valor_del_contrato),
            "url": c.urlproceso,
        }
        if c.grupo == "Vigente":
            fila["prioridad"] = c.prioridad
            fila["puntaje"] = int(c.puntaje)
            fila["rango"] = c.rango_valor
            # La prioridad ya se ve en su propia columna.
            fila["motivo"] = c.motivo.split(": ", 1)[1]
        lista.append(fila)
    return lista


def resumir(d):
    base = d[d["cuenta_en_porcentaje"]]
    vigentes = d[d["grupo"] == "Vigente"]
    ya = vigentes[vigentes["verificar_ya"] == True]  # noqa: E712 (la columna tiene vacíos)
    resto = vigentes[vigentes["verificar_ya"] == False]  # noqa: E712
    por_verificar = d[d["grupo"] == "Por verificar"]
    dia = ya["fecha_de_fin_del_contrato"].value_counts()
    return {
        "vigentes": grupo(vigentes),
        "ya": grupo(ya),
        "ya_dia": {"fecha": dia.index[0].strftime("%Y-%m-%d"), "n": int(dia.iloc[0])} if len(ya) else None,
        "prioridades": {p: grupo(resto[resto["prioridad"] == p]) for p in ["Alta", "Media", "Baja"]},
        "por_verificar": grupo(por_verificar),
        "vencidos_un_anio": int((por_verificar["dias_para_vencer"] < -365).sum()),
        "aparte": int((~d["cuenta_en_porcentaje"]).sum()),
        **concentracion(base),
        "caracteristicas": caracteristicas(base),
        "lista_ya": filas(
            ya.sort_values(
                ["puntaje", "dias_para_vencer", "valor_del_contrato", "id_contrato"],
                ascending=[False, True, False, True],
            )
        ),
        "lista": filas(resto.sort_values("posicion")),
        "lista_verificar": filas(
            por_verificar.sort_values(["valor_del_contrato", "id_contrato"], ascending=[False, True])
        ),
    }


def main():
    corte = (DATOS / "fecha_descarga.txt").read_text(encoding="utf-8").strip()
    d = pd.read_csv(
        DATOS / "contratos_preparados.csv",
        encoding="utf-8-sig",
        parse_dates=["fecha_de_inicio_del_contrato", "fecha_de_fin_del_contrato"],
    )
    nombres = d["nombre_entidad"].value_counts().index
    base = d[d["cuenta_en_porcentaje"]]
    datos = {
        "corte": corte,
        "inicial": ENTIDAD_INICIAL,
        "sector": concentracion(base),
        "en_bogota": int(base["departamento"].str.contains("Bogot").sum()),
        "entidades": {n: resumir(d[d["nombre_entidad"] == n]) for n in nombres},
    }
    # "<\/" evita que un texto de los datos cierre la etiqueta <script>.
    texto = json.dumps(datos, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    pagina = PLANTILLA.read_text(encoding="utf-8").replace("/*DATOS*/null", texto)
    SALIDA.mkdir(exist_ok=True)
    (SALIDA / "dashboard.html").write_text(pagina, encoding="utf-8")
    print(f"Creado salida/dashboard.html con {len(nombres)} entidades ({len(pagina) / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
