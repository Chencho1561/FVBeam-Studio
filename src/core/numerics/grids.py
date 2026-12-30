"""Construcción de las mallas cartesianas en unidades del SI para los planos de observación XY y XZ."""

# Biblioteca de cálculo numérico y operaciones vectorizadas.
import numpy as np

# Importación relativa de los parámetros de la simulación.
from ..parameters import SimulationParameters

# Importación relativa del alias de tipo.
from .types import RealArray


def observation_grids(
    p: SimulationParameters,
) -> tuple[RealArray, RealArray, RealArray, RealArray]:
    """Genera las coordenadas cartesianas y las mallas espaciales de los planos de observación XY y XZ."""

    # p.xy_extent: semiextensión espacial del plano transversal, expresada en metros.
    # p.nx: número de puntos de discretización en cada dirección transversal.
    # p.z_min y p.z_max: límites inferior y superior de la coordenada longitudinal, expresados en metros.
    # p.nz: número de puntos de discretización en la dirección longitudinal.
    # p.z_plane: posición longitudinal del plano de observación XY, expresada en metros.

    # np.linspace genera un array de puntos equiespaciados entre dos valores, incluyendo ambos extremos.
    x = np.linspace(-p.xy_extent, p.xy_extent, p.nx)
    z = np.linspace(p.z_min, p.z_max, p.nz)

    # np.meshgrid genera una malla cartesiana a partir de dos arrays unidimensionales, combinando todos los posibles valores de ambas coordenadas.
    # Para ello, construye una matriz xx que repite el array de coordenadas x en cada fila y una matriz yy que repite el array de coordenadas y en cada columna.
    # Los elementos xx[i, j] e yy[i, j] representan las coordenadas cartesianas (x[i], y[j]) de un mismo punto de la malla.
    xx, yy = np.meshgrid(x, x)

    # np.full_like genera una matriz con las mismas dimensiones que xx, cuyos elementos tienen el valor constante p.z_plane.
    # np.stack agrupa las tres coordenadas cartesianas en un nuevo eje situado en la última dimensión.
    # El array xy tiene dimensiones (nx, nx, 3) y contiene las coordenadas (x, y, z_plane) de cada punto del plano transversal.
    xy = np.stack((xx, yy, np.full_like(xx, p.z_plane)), axis=-1)

    # Se genera la malla cartesiana del plano longitudinal XZ a partir de las coordenadas x y z.
    xx, zz = np.meshgrid(x, z)

    # np.zeros_like genera una matriz de ceros con las mismas dimensiones y tipo de dato que xx.
    # El array xz tiene dimensiones (nz, nx, 3) y contiene las coordenadas (x, 0, z) de cada punto del plano longitudinal.
    xz = np.stack((xx, np.zeros_like(xx), zz), axis=-1)

    # Se devuelve una tupla con los arrays unidimensionales de coordenadas y las dos mallas de observación.
    return x, z, xy, xz
