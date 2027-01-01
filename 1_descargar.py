"""Etapa 1: descarga los contratos de SECOP II y los guarda tal como vienen.

Crea datos/contratos.csv y datos/fecha_descarga.txt (la fecha de corte).
No limpia, no corrige y no calcula nada: eso corresponde a 2_preparar.py.
"""

import json
from datetime import date
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

import pandas as pd

API = "https://www.datos.gov.co/resource/jbjy-vk9h.json"
FILTRO = (
    "sector='Transporte' AND "
    "tipo_de_contrato in('Obra','Interventoría','Consultoría')"
)
# Solo estas columnas. No agregar datos personales ni columnas de pagos.
COLUMNAS = [
    "id_contrato",
    "nombre_entidad",
    "departamento",
    "ciudad",
    "estado_contrato",
    "tipo_de_contrato",
    "modalidad_de_contratacion",
    "objeto_del_contrato",
    "fecha_de_firma",
    "fecha_de_inicio_del_contrato",
    "fecha_de_fin_del_contrato",
    "valor_del_contrato",
    "dias_adicionados",
    "urlproceso",
    "ultima_actualizacion",
]
POR_PAGINA = 5000
DATOS = Path(__file__).resolve().parent.parent / "datos"


def consultar(**parametros):
    consulta = urlencode({f"${nombre}": valor for nombre, valor in parametros.items()})
    with urlopen(f"{API}?{consulta}", timeout=120) as respuesta:
        return json.load(respuesta)


def main():
    fecha = date.today().isoformat()
    esperados = int(consultar(select="count(*) as n", where=FILTRO)[0]["n"])

    filas = []
    while True:
        pagina = consultar(
            select=",".join(COLUMNAS),
            where=FILTRO,
            order="id_contrato",
            limit=POR_PAGINA,
            offset=len(filas),
        )
        filas.extend(pagina)
        print(f"Descargados: {len(filas)} de {esperados}")
        if len(pagina) < POR_PAGINA:
            break

    if len(filas) != esperados:
        raise SystemExit(
            f"Descarga incompleta: llegaron {len(filas)} y la fuente reporta "
            f"{esperados}. No se guardó nada."
        )

    # La API entrega el enlace como {"url": "..."}; se guarda solo la dirección.
    for fila in filas:
        if isinstance(fila.get("urlproceso"), dict):
            fila["urlproceso"] = fila["urlproceso"].get("url")

    DATOS.mkdir(exist_ok=True)
    tabla = pd.DataFrame(filas, columns=COLUMNAS)
    # utf-8-sig permite abrir el archivo en Excel con las tildes correctas.
    tabla.to_csv(DATOS / "contratos.csv", index=False, encoding="utf-8-sig")
    (DATOS / "fecha_descarga.txt").write_text(fecha, encoding="utf-8")
    print(f"Guardados {len(tabla)} contratos. Fecha de corte: {fecha}")


if __name__ == "__main__":
    main()
