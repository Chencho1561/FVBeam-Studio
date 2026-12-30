"""Descripción de las aberraciones ópticas mediante polinomios de Zernike no normalizados."""

# Biblioteca de cálculo numérico y operaciones vectorizadas.
import numpy as np

# Importación relativa de losparámetros de las aberraciones.
from ..parameters import AberrationCoefficients

# Importación relativa de los alias de tipo.
from ..numerics.types import RealArray, ComplexArray


def wavefront(rho: RealArray, phi: RealArray, c: AberrationCoefficients) -> RealArray:
    """Calcula el error del frente de onda, es decir W(x,y)."""

    # rho: coordenada radial adimensional de la pupila.
    # phi: coordenada angular azimutal en radianes.
    # c: objeto que contiene los coeficientes de las aberraciones ópticas.

    # El error del frente de onda se expresa como una combinación lineal de polinomios de Zernike no normalizados.
    # El desenfoque y la aberración esférica presentan simetría radial, por lo que dependen únicamente de rho.
    # El astigmatismo presenta una dependencia angular cos(2*phi), mientras que la coma presenta una dependencia cos(phi).

    # El resultado es una magnitud adimensional que representa el error de camino óptico dividido por la longitud de onda en el vacío.
    # No se multiplica por el índice de refracción, ya que el error de camino óptico incorpora la contribución del medio.
    return (
        c.defocus * (2 * rho**2 - 1)
        + c.astigmatism * rho**2 * np.cos(2 * phi)
        + c.coma * (3 * rho**3 - 2 * rho) * np.cos(phi)
        + c.spherical * (6 * rho**4 - 6 * rho**2 + 1)
    )


def aberration_phase(
    rho: RealArray, phi: RealArray, c: AberrationCoefficients
) -> ComplexArray:
    """Calcula el factor de fase complejo asociado a las aberraciones."""

    # wavefront devuelve el error del frente de onda expresado en ondas.
    # El factor 2*pi convierte dicho error en un desfase expresado en radianes.
    # El factor resultante tiene módulo unitario, por lo que modifica la fase del campo eléctrico sin alterar su amplitud.
    return np.exp(2j * np.pi * wavefront(rho, phi, c))
