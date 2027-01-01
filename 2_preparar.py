"""Etapa 2: aplica las definiciones y las reglas de prioridad de BRIEF.md.

Lee datos/contratos.csv y crea datos/contratos_preparados.csv.
No borra ni corrige ningún contrato: solo agrega columnas.
"""

from pathlib import Path

import pandas as pd

DATOS = Path(__file__).resolve().parent.parent / "datos"
ESTADOS_ACTIVOS = ["En ejecución", "Modificado", "Suspendido"]
# Quedan fuera del % de prorrogados y se cuentan aparte (decisión de Iván, 29/12/2026).
ESTADOS_APARTE = ["Aprobado", "En aprobación", "enviado Proveedor"]
PUNTOS_TIPO = {"Interventoría": 25, "Consultoría": 20, "Obra": 15}
RANGOS = [
    "Sin valor registrado",
    "Hasta $100 millones",
    "Más de $100 a $1.000 millones",
    "Más de $1.000 a $10.000 millones",
    "Más de $10.000 millones",
]
DIAS_VERIFICAR_YA = 7
DESTACADOS = 20  # Supuesto: no se sabe cuántos contratos puede revisar el usuario al mes.
FECHAS = [
    "fecha_de_firma",
    "fecha_de_inicio_del_contrato",
    "fecha_de_fin_del_contrato",
    "ultima_actualizacion",
]


def nivel(puntaje):
    if puntaje >= 60:
        return "Alta"
    return "Media" if puntaje >= 35 else "Baja"


def motivo(fila):
    partes = []
    dias = int(fila.dias_para_vencer)
    if dias == 0:
        partes.append("vence hoy")
    elif dias <= 90:
        partes.append(f"vence en {dias} día{'' if dias == 1 else 's'}")
    partes.append(f"es {fila.tipo_de_contrato.lower()}")
    if fila.prorrogado:
        partes.append("ya fue prorrogada")
    if fila.estado_contrato == "Suspendido":
        partes.append("está suspendida")
    if fila.alto_valor:
        partes.append("está en el 25 % más costoso de su entidad")
    texto = partes[0] if len(partes) == 1 else ", ".join(partes[:-1]) + " y " + partes[-1]
    return f"{fila.prioridad}: {texto}"


def main():
    corte = pd.Timestamp((DATOS / "fecha_descarga.txt").read_text(encoding="utf-8").strip())
    d = pd.read_csv(DATOS / "contratos.csv", encoding="utf-8-sig")
    for columna in FECHAS:
        d[columna] = pd.to_datetime(d[columna]).dt.normalize()

    fin = d["fecha_de_fin_del_contrato"]
    activo = d["estado_contrato"].isin(ESTADOS_ACTIVOS)
    d["prorrogado"] = d["dias_adicionados"] > 0
    # Rangos de la sección 4 del brief. El límite superior va incluido.
    d["rango_valor"] = pd.cut(
        d["valor_del_contrato"], [-1, 0, 1e8, 1e9, 1e10, float("inf")], labels=RANGOS
    )
    d["cuenta_en_porcentaje"] = ~d["estado_contrato"].isin(ESTADOS_APARTE)
    d["grupo"] = "Otro estado"
    d.loc[activo & (fin >= corte), "grupo"] = "Vigente"
    d.loc[activo & ~(fin >= corte), "grupo"] = "Por verificar"
    d["dias_para_vencer"] = (fin - corte).dt.days

    # La prioridad se calcula solo para los vigentes.
    v = d[d["grupo"] == "Vigente"].copy()
    limite = v.groupby("nombre_entidad")["valor_del_contrato"].transform("quantile", 0.75)
    v["alto_valor"] = v["valor_del_contrato"] > limite
    en_30 = v["dias_para_vencer"] <= 30
    en_90 = v["dias_para_vencer"].between(31, 90)
    v["puntaje"] = (
        en_30 * 30
        + en_90 * 20
        + v["tipo_de_contrato"].map(PUNTOS_TIPO)
        + v["prorrogado"] * 15
        + (v["estado_contrato"] == "Suspendido") * 15
        + v["alto_valor"] * 15
    )
    v["prioridad"] = v["puntaje"].map(nivel)
    v["motivo"] = v.apply(motivo, axis=1)

    # Los que vencen en 7 días o menos van aparte (decisión de Iván, 29/12/2026).
    v["verificar_ya"] = v["dias_para_vencer"] <= DIAS_VERIFICAR_YA
    # Posición de los demás dentro de su entidad. En los empates va
    # primero el que vence antes y luego el de mayor valor.
    resto = v[~v["verificar_ya"]].sort_values(
        ["puntaje", "dias_para_vencer", "valor_del_contrato", "id_contrato"],
        ascending=[False, True, False, True],
    )
    v["posicion"] = resto.groupby("nombre_entidad").cumcount() + 1
    v["destacado"] = v["posicion"] <= DESTACADOS

    nuevas = [
        "alto_valor", "puntaje", "prioridad", "motivo",
        "verificar_ya", "posicion", "destacado",
    ]
    d = d.join(v[nuevas])
    for columna in ["puntaje", "posicion"]:
        d[columna] = d[columna].astype("Int64")
    d.to_csv(DATOS / "contratos_preparados.csv", index=False, encoding="utf-8-sig")
    print(f"Preparados {len(d)} contratos, {len(v)} vigentes. Fecha de corte: {corte.date()}")


if __name__ == "__main__":
    main()
