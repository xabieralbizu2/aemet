# Práctica #2 - Requests + AEMET (con uv)

Climatología diaria de octubre de 2019 en **MADRID, CIUDAD UNIVERSITARIA** usando la API OpenData de la AEMET.

## Requisitos

- [uv](https://docs.astral.sh/uv/) instalado:
  - macOS / Linux: `curl -LsSf https://astral.sh/uv/install.sh | sh`
  - Windows: `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"`
- Una API key de la AEMET: https://opendata.aemet.es/centrodedescargas/altaUsuario

## Puesta en marcha

```bash
cd aemet
uv sync                      # crea .venv e instala requests (sustituye a virtualenv + pip)
cp .env.example .env         # y pega tu API key dentro
uv run --env-file .env main.py
```

No hace falta activar el entorno virtual: `uv run` usa siempre el `.venv` del proyecto.

### Si quieres partir de cero tú mismo

```bash
uv init aemet && cd aemet
uv add requests
```

## Qué hace `main.py`

1. Llama a `/valores/climatologicos/inventarioestaciones/todasestaciones` con `api_key` como query string.
2. Descarga el inventario desde la URL del campo `datos` y busca el `indicativo` de "MADRID, CIUDAD UNIVERSITARIA".
3. Llama a `/valores/climatologicos/diarios/datos/fechaini/{fechaIniStr}/fechafin/{fechaFinStr}/estacion/{idema}` con
   `2019-10-01T00:00:00UTC` → `2019-10-30T23:59:59UTC`.
4. Muestra una tabla por consola y guarda todos los datos en `climatologia_octubre_2019_ciudad_universitaria.json`.

## Memoria

`MEMORIA.docx` es la memoria de la práctica. Se genera a partir del JSON descargado:

```bash
uv run --with matplotlib docs/graficas.py          # figuras -> docs/figuras/
npm install docx                                   # en una carpeta de trabajo cualquiera
NODE_PATH=<ruta>/node_modules node docs/generar_memoria.js
```

`docs/graficas.py` no añade matplotlib a las dependencias del proyecto: `uv run --with`
la instala solo durante esa ejecución.
