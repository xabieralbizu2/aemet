"""
Práctica #2 - Requests + AEMET

Obtiene la climatología diaria de octubre de 2019 en la estación
"MADRID, CIUDAD UNIVERSITARIA" usando la API OpenData de la AEMET.

Pasos:
  1. Llamar al inventario de estaciones y buscar el indicativo (idema) de la estación.
  2. Llamar al endpoint de climatologías diarias con ese idema y el rango de fechas.

La API de la AEMET responde en dos pasos: la primera petición devuelve un JSON con
un campo "datos" que es una URL; los datos reales se descargan de esa URL.

Uso:
  uv run --env-file .env main.py
"""

import json
import os
import sys
from pathlib import Path

import requests

BASE_URL = "https://opendata.aemet.es/opendata/api"

URL_INVENTARIO = f"{BASE_URL}/valores/climatologicos/inventarioestaciones/todasestaciones"
URL_DIARIOS = (
    f"{BASE_URL}/valores/climatologicos/diarios/datos"
    "/fechaini/{fechaIniStr}/fechafin/{fechaFinStr}/estacion/{idema}"
)

NOMBRE_ESTACION = "MADRID, CIUDAD UNIVERSITARIA"
FECHA_INI = "2019-10-01T00:00:00UTC"
FECHA_FIN = "2019-10-30T23:59:59UTC"  # tal cual indica el enunciado

SALIDA = Path("climatologia_octubre_2019_ciudad_universitaria.json")
TIMEOUT = 30


def obtener_api_key() -> str:
    api_key = os.environ.get("AEMET_API_KEY")
    if not api_key:
        sys.exit(
            "Falta la API key. Crea un fichero .env con AEMET_API_KEY=tu_clave "
            "(mira .env.example) y ejecuta: uv run --env-file .env main.py"
        )
    return api_key


def pedir_a_aemet(url: str, api_key: str) -> list[dict]:
    """Hace la petición en dos pasos de la AEMET y devuelve los datos ya parseados."""
    # Paso 1: petición al endpoint con la API key como query string
    respuesta = requests.get(url, params={"api_key": api_key}, timeout=TIMEOUT)
    respuesta.raise_for_status()
    cuerpo = respuesta.json()

    # La AEMET puede devolver HTTP 200 con un error dentro del JSON
    if cuerpo.get("estado") != 200:
        raise RuntimeError(
            f"La AEMET respondió estado {cuerpo.get('estado')}: {cuerpo.get('descripcion')}"
        )

    # Paso 2: descargar los datos desde la URL del campo "datos"
    respuesta_datos = requests.get(cuerpo["datos"], timeout=TIMEOUT)
    respuesta_datos.raise_for_status()
    # Los datos vienen en ISO-8859-15; nos aseguramos de decodificar bien las tildes
    respuesta_datos.encoding = respuesta_datos.encoding or "ISO-8859-15"
    return json.loads(respuesta_datos.text)


def buscar_idema(estaciones: list[dict], nombre: str) -> str:
    for estacion in estaciones:
        if estacion.get("nombre", "").strip().upper() == nombre.upper():
            return estacion["indicativo"]
    raise LookupError(f'No se ha encontrado la estación "{nombre}" en el inventario')


def mostrar_tabla(dias: list[dict]) -> None:
    columnas = [
        ("fecha", "Fecha"),
        ("tmed", "T. media"),
        ("tmax", "T. máx"),
        ("tmin", "T. mín"),
        ("prec", "Precip."),
        ("velmedia", "Viento"),
    ]
    print(" | ".join(f"{titulo:>10}" for _, titulo in columnas))
    print("-" * (13 * len(columnas)))
    for dia in dias:
        print(" | ".join(f"{dia.get(clave, '-'):>10}" for clave, _ in columnas))


def main() -> None:
    api_key = obtener_api_key()

    print("1) Consultando el inventario de estaciones...")
    estaciones = pedir_a_aemet(URL_INVENTARIO, api_key)
    idema = buscar_idema(estaciones, NOMBRE_ESTACION)
    print(f'   Indicativo (idema) de "{NOMBRE_ESTACION}": {idema}')

    print("2) Consultando la climatología diaria...")
    url = URL_DIARIOS.format(fechaIniStr=FECHA_INI, fechaFinStr=FECHA_FIN, idema=idema)
    dias = pedir_a_aemet(url, api_key)
    print(f"   Recibidos {len(dias)} días\n")

    mostrar_tabla(dias)

    SALIDA.write_text(json.dumps(dias, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nDatos completos guardados en {SALIDA}")


if __name__ == "__main__":
    main()
