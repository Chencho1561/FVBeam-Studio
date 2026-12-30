"""Vectores de Jones y parámetros de Stokes"""

# Biblioteca de cálculo numérico y operaciones vectorizadas.
import numpy as np

# Importación relativa de la clase con los parámetros de la simulación.
from ..parameters import SimulationParameters

# Importación relativa de los alias de tipo.
from ..numerics.types import ComplexArray, RealArray


def jones(parameters: SimulationParameters) -> ComplexArray:
    """Calcula el vector de Jones normalizado."""

    # Si la helicidad es distinta de cero, se construye un vector de Jones correspondiente a polarización circular.
    # El factor 1j introduce un desfase relativo de ±pi/2 entre las componentes transversales del campo eléctrico.
    # La división por sqrt(2) garantiza que el vector tenga norma unitaria.
    if parameters.helicity:
        return np.array([1, 1j * parameters.helicity], dtype=np.complex128) / np.sqrt(2)

    # Para helicidad nula, las componentes del vector se obtienen mediante la proyección de la dirección de polarización sobre los ejes x e y.
    return np.array(
        [np.cos(parameters.linear_angle), np.sin(parameters.linear_angle)],
        dtype=np.complex128,
    )


def stokes(e: ComplexArray) -> RealArray:
    """Calcula los cuatro parámetros de Stokes asociados a las componentes transversales del campo eléctrico."""

    # Se extraen las componentes transversales del campo eléctrico.
    # Los puntos suspensivos (...) permiten conservar todos los ejes anteriores al último.
    ex, ey = e[..., 0], e[..., 1]

    # Se calcula el producto de la componente x por el complejo conjugado de la componente y.
    # Este producto contiene información sobre la diferencia de fase relativa entre ambas componentes.
    cross = ex * ey.conj()

    # S0: intensidad total asociada a las componentes transversales.
    # S1: diferencia de intensidad entre las componentes x e y.
    # S2: diferencia de intensidad entre las polarizaciones lineales orientadas a +45 y -45 grados.
    # S3: diferencia de intensidad entre los estados de polarización circular de helicidad +1 y -1.

    # np.stack agrupa los cuatro parámetros de Stokes en un nuevo eje.
    # axis=-1 sitúa este nuevo eje en la última dimensión del array resultante.
    return np.stack(
        (
            abs(ex) ** 2 + abs(ey) ** 2,
            abs(ex) ** 2 - abs(ey) ** 2,
            2 * cross.real,
            -2 * cross.imag,
        ),
        axis=-1,
    )
