"""Amplitudes vectoriales complejas sobre la pupila."""

# Biblioteca de cálculo numérico y operaciones vectorizadas.
import numpy as np

# Importación relativa de las amplitudes escalares de los haces gaussiano y vórtices.
from .scalar_beams import gaussian, vortex

# Importación relativa de los vectores de Jones.
from .polarization import jones

# Importación relativa de la clase con los parámetros de la simulación y tipos de haz.
from ..parameters import BeamType, SimulationParameters

# Importación relativa de los alias de tipo.
from ..numerics.types import ComplexArray, RealArray


def pupil_field(
    rho: RealArray, phi: RealArray, p: SimulationParameters
) -> ComplexArray:
    """Calcula el campo eléctrico transversal incidente sobre la pupila.

    Devuelve un array de dimensiones (..., 2), cuyo último eje contiene
    las componentes cartesianas Ex y Ey del campo eléctrico.

    Los haces radial y azimutal utilizan un perfil de amplitud Laguerre-Gauss
    de índice radial cero, potencia radial uno y sin fase helicoidal adicional.
    """

    # rho: coordenada radial adimensional de la pupila.
    # phi: coordenada angular azimutal en radianes.
    # p: objeto que contiene los parámetros de configuración de la simulación.

    # El operador in comprueba si el tipo de haz pertenece a la tupla de haces con polarización radial o azimutal.
    if p.beam in (BeamType.RADIAL, BeamType.AZIMUTAL):
        # Se calcula el perfil de amplitud mediante el producto de un factor radial lineal y una envolvente gaussiana.
        amplitude = np.sqrt(2) * rho / p.beta * gaussian(rho, p.beta)

        # Se construye el vector unitario de polarización en coordenadas cartesianas (vector beam).
        # np.stack agrupa las dos componentes cartesianas en un nuevo eje situado en la última dimensión.
        direction = (
            np.stack((np.cos(phi), np.sin(phi)), axis=-1)
            if p.beam == BeamType.RADIAL
            else np.stack((-np.sin(phi), np.cos(phi)), axis=-1)
        )

    else:
        # Se selecciona el perfil de amplitud escalar según el tipo de haz.
        amplitude = (
            vortex(rho, phi, p.beta, p.charge)
            if p.beam == BeamType.VORTEX
            else gaussian(rho, p.beta)
        )
        # Se obtiene el vector de Jones normalizado, que establece un estado de polarización uniforme sobre la pupila.
        direction = jones(p)

    # La condición rho <= 1 define la apertura circular de la pupila.
    # None añade una nueva dimensión al final del array sin modificar sus elementos. Por ejemplo, un array de dimensiones (N, M) pasa a tener dimensiones (N, M, 1).
    # Esto permite multiplicar la amplitud escalar por las dos componentes del vector de polarización.
    # np.where conserva el campo eléctrico dentro de la pupila y asigna amplitud nula fuera de ella.
    return np.where((rho <= 1)[..., None], amplitude[..., None] * direction, 0).astype(
        np.complex128
    )
