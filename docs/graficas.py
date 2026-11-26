"""
Genera las figuras de la memoria a partir del JSON descargado de la AEMET.

Uso (no añade matplotlib a las dependencias del proyecto):
  uv run --with matplotlib docs/graficas.py

Salida: docs/figuras/temperaturas_precipitacion.png
        docs/figuras/humedad.png
"""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator

RAIZ = Path(__file__).resolve().parent.parent
DATOS = RAIZ / "climatologia_octubre_2019_ciudad_universitaria.json"
FIGURAS = Path(__file__).resolve().parent / "figuras"

# Paleta validada (modo claro, superficie blanca): naranja / azul / aqua.
NARANJA = "#f47230"
AZUL = "#257de0"
AQUA = "#00b894"
TINTA = "#191919"
TINTA_2 = "#666666"
REJILLA = "#e6e6e6"


def numero(valor: str | None) -> float | None:
    """La AEMET usa la coma como separador decimal."""
    if valor in (None, ""):
        return None
    return float(valor.replace(",", "."))


def cargar() -> list[dict]:
    return json.loads(DATOS.read_text(encoding="utf-8"))


def estilo_eje(ax) -> None:
    ax.set_facecolor("white")
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)
    for lado in ("left", "bottom"):
        ax.spines[lado].set_color(REJILLA)
    ax.tick_params(colors=TINTA_2, labelsize=8, length=0)
    ax.grid(axis="y", color=REJILLA, linewidth=0.8)
    ax.set_axisbelow(True)


def figura_principal(dias: list[dict]) -> Path:
    x = [int(d["fecha"][-2:]) for d in dias]
    tmax = [numero(d["tmax"]) for d in dias]
    tmed = [numero(d["tmed"]) for d in dias]
    tmin = [numero(d["tmin"]) for d in dias]
    prec = [numero(d["prec"]) for d in dias]

    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(9.2, 6.0), sharex=True, height_ratios=[1.85, 1], dpi=200
    )
    fig.patch.set_facecolor("white")

    # --- Panel 1: temperaturas (una sola escala, tres series) ---
    series = [("T. máxima", tmax, NARANJA), ("T. media", tmed, AZUL), ("T. mínima", tmin, AQUA)]
    for etiqueta, valores, color in series:
        ax1.plot(x, valores, color=color, linewidth=2, marker="o", markersize=3.6,
                 markeredgecolor="white", markeredgewidth=0.8, label=etiqueta, zorder=3)
        # Etiqueta directa al final de la línea (relieve: los colores naranja y
        # aqua quedan por debajo de 3:1 sobre blanco)
        ax1.annotate(etiqueta, (x[-1], valores[-1]), xytext=(7, -3),
                     textcoords="offset points", color=color, fontsize=8.5,
                     fontweight="bold", va="center")

    estilo_eje(ax1)
    ax1.set_ylabel("Temperatura (°C)", color=TINTA_2, fontsize=9)
    ax1.set_ylim(0, 34)
    ax1.yaxis.set_major_locator(MultipleLocator(5))
    ax1.set_title("Temperaturas diarias", color=TINTA, fontsize=11, fontweight="bold",
                  loc="left", pad=10)
    ax1.legend(frameon=False, fontsize=8.5, labelcolor=TINTA_2, ncols=3,
               loc="lower left", bbox_to_anchor=(0, -0.02))
    ax1.set_xlim(0.2, 33.2)

    # Máximo y mínimo absolutos, anotados
    i_max = tmax.index(max(tmax))
    i_min = tmin.index(min(tmin))
    ax1.annotate(f"{tmax[i_max]:.1f} °C".replace(".", ","), (x[i_max], tmax[i_max]),
                 xytext=(0, 9), textcoords="offset points", ha="center",
                 color=NARANJA, fontsize=8.5, fontweight="bold")
    ax1.annotate(f"{tmin[i_min]:.1f} °C".replace(".", ","), (x[i_min], tmin[i_min]),
                 xytext=(0, -14), textcoords="offset points", ha="center",
                 color=AQUA, fontsize=8.5, fontweight="bold")

    # --- Panel 2: precipitación (barras, misma escala temporal) ---
    ax2.bar(x, prec, width=0.68, color=AZUL, zorder=3)
    estilo_eje(ax2)
    ax2.set_ylabel("Precipitación (mm)", color=TINTA_2, fontsize=9)
    ax2.set_xlabel("Día de octubre de 2019", color=TINTA_2, fontsize=9)
    ax2.set_ylim(0, 18)
    ax2.yaxis.set_major_locator(MultipleLocator(5))
    ax2.set_title("Precipitación diaria", color=TINTA, fontsize=11, fontweight="bold",
                  loc="left", pad=10)
    ax2.set_xticks(range(2, 31, 2))
    for dia, valor in zip(x, prec):
        if valor and valor >= 1:
            ax2.annotate(f"{valor:.1f}".replace(".", ","), (dia, valor), xytext=(0, 4),
                         textcoords="offset points", ha="center", color=TINTA_2, fontsize=7.5)

    fig.tight_layout(pad=1.4)
    salida = FIGURAS / "temperaturas_precipitacion.png"
    fig.savefig(salida, facecolor="white")
    plt.close(fig)
    return salida


def figura_humedad(dias: list[dict]) -> Path:
    x = [int(d["fecha"][-2:]) for d in dias]
    hr = [numero(d["hrMedia"]) for d in dias]

    fig, ax = plt.subplots(figsize=(9.2, 2.6), dpi=200)
    fig.patch.set_facecolor("white")
    ax.plot(x, hr, color=AZUL, linewidth=2, marker="o", markersize=3.6,
            markeredgecolor="white", markeredgewidth=0.8, zorder=3)
    estilo_eje(ax)
    ax.set_ylabel("Humedad relativa media (%)", color=TINTA_2, fontsize=9)
    ax.set_xlabel("Día de octubre de 2019", color=TINTA_2, fontsize=9)
    ax.set_title("Humedad relativa media diaria", color=TINTA, fontsize=11,
                 fontweight="bold", loc="left", pad=10)
    ax.set_ylim(20, 100)
    ax.yaxis.set_major_locator(MultipleLocator(20))
    ax.xaxis.set_major_locator(MultipleLocator(2))
    ax.set_xlim(0.2, 31)
    fig.tight_layout(pad=1.2)
    salida = FIGURAS / "humedad.png"
    fig.savefig(salida, facecolor="white")
    plt.close(fig)
    return salida


def main() -> None:
    FIGURAS.mkdir(parents=True, exist_ok=True)
    dias = cargar()
    for salida in (figura_principal(dias), figura_humedad(dias)):
        print(f"escrito {salida.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
