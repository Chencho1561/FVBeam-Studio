"""Cuadratura angular directa"""

# Biblioteca de cálculo numérico y operaciones con arrays.
import numpy as np

# Calcula los nodos y pesos de la cuadratura de Gauss-Legendre definidos en el intervalo de integración [-1, 1].
from scipy.special import roots_legendre

# Alias de tipo para arrays de números reales de doble precisión.
from .types import RealArray


def angular_grid(
    theta_max: float, n_theta: int, n_phi: int
) -> tuple[RealArray, RealArray, RealArray]:
    """Genera la malla angular y los pesos de integración en coordenadas esféricas."""
    # theta_max: ángulo polar máximo de apertura del sistema óptico.
    # n_theta: número de nodos de integración en la dirección polar.
    # n_phi: número de nodos de integración en la dirección azimutal.

    # La función devuelve una tupla de tres arrays reales.
    # Obtiene los nodos y pesos de Gauss-Legendre en [-1, 1].

    nodes, weights = roots_legendre(n_theta)

    # Transforma los nodos del intervalo original [-1, 1] al intervalo físico de integración [0, theta_max].
    theta = (nodes + 1) * theta_max / 2

    # Genera nodos azimutales uniformemente distribuidos en [0, 2*pi).
    phi = np.arange(n_phi) * (2 * np.pi / n_phi)

    # Construye dos matrices con todas las combinaciones de theta y phi.
    # indexing="ij" mantiene theta en el primer eje y phi en el segundo.
    t, p = np.meshgrid(theta, phi, indexing="ij")

    # Calculamos los pesos de integración polar incorporando:
    # - weights: pesos originales de Gauss-Legendre.
    # - theta_max / 2: Jacobiano del cambio de intervalo.
    # - sin(theta): Jacobiano angular de las coordenadas esféricas.

    # [:, None] añade una dimensión al array de pesos.
    # broadcast_to extiende los pesos polares a todos los nodos azimutales sin necesidad de copiar físicamente los datos.
    w = np.broadcast_to((weights * theta_max / 2 * np.sin(theta))[:, None], t.shape)

    # Incorporamos el peso azimutal uniforme (2*pi/n_phi).
    return t, p, w * (2 * np.pi / n_phi)
