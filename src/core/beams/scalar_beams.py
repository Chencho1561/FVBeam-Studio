"""Amplitudes escalares sobre la pupila."""

# Biblioteca de cálculo numérico y operaciones vectorizadas.
import numpy as np

# Importación relativa de los alias de tipo para arrays reales (float64) y complejos (complex128).
# Los dos puntos (..) permiten acceder al paquete padre.
from ..numerics.types import RealArray, ComplexArray


def gaussian(rho: RealArray, beta: float) -> ComplexArray:
    """Calcula la amplitud de un haz gaussiano."""
    # rho: coordenada radial adimensional de la pupila.
    # beta: parámetro adimensional que controla la anchura del haz.
    # astype convierte el array real resultante en un array complejo de doble precisión, inicialmente con parte imaginaria nula.
    return np.exp(-((rho / beta) ** 2)).astype(np.complex128)


def vortex(rho: RealArray, phi: RealArray, beta: float, charge: int) -> ComplexArray:
    """Calcula la amplitud de un modo Laguerre-Gauss con índice radial p=0."""

    # rho: coordenada radial adimensional.
    # phi: coordenada angular azimutal en radianes.
    # beta: parámetro que controla la anchura del haz.
    # charge: carga topológica.

    # np.errstate permite modificar temporalmente el tratamiento de los errores numéricos de NumPy dentro del bloque with.
    # over="ignore": ignora las advertencias por desbordamiento, cuando un resultado supera el máximo valor representable.
    # invalid="ignore": ignora las advertencias por operaciones matemáticas inválidas, como multiplicar cero por infinito.
    # Al salir del bloque with se recupera la configuración anterior.
    with np.errstate(over="ignore", invalid="ignore"):
        return (
            (np.sqrt(2) * rho / beta) ** abs(charge)
            * gaussian(rho, beta)
            * np.exp(1j * charge * phi)
        )
