"""Métricas de perfiles sin asumir simetría del foco."""
# Módulo de caracterización del campo focal mediante el cálculo de la anchura
# a media altura de los perfiles de intensidad y las contribuciones relativas
# de las componentes cartesianas del campo eléctrico, sin asumir simetría axial.

# Biblioteca de cálculo numérico y operaciones con arrays.
import numpy as np

# Identifica máximos locales en perfiles unidimensionales.
from scipy.signal import find_peaks

# Realiza integraciones numéricas mediante la regla del trapecio.
from scipy.integrate import trapezoid

# Alias de tipo para arrays de números reales y complejos de doble precisión.
from ..numerics.types import RealArray, ComplexArray


def fwhm(coordinate: RealArray, intensity: RealArray) -> float | None:
    """Calcula la anchura a media altura (FWHM) mediante interpolación lineal."""
    # coordinate: coordenadas espaciales en las que se evalúa el perfil.
    # intensity: valores de intensidad asociados a cada coordenada espacial.

    # La función devuelve la anchura a la mitad de su valor máximo o None si no puede determinarse.

    # Obtiene el máximo absoluto de intensidad del perfil.
    peak = float(np.max(intensity))

    # Descartamos perfiles cuyo máximo no sea finito o estrictamente positivo.
    if not np.isfinite(peak) or peak <= 0:
        return None

    # Identifica los máximos locales cuya intensidad se aproxima al máximo global, admitiendo una tolerancia relativa de 1e-6.
    maxima, _ = find_peaks(intensity, height=peak * (1 - 1e-6))

    # Comprueba que existe un único máximo bien definido.
    # np.isclose permite detectar máximos de intensidad equivalentes
    # mediante una tolerancia relativa de 1e-10 y una tolerancia absoluta nula.
    if (
        len(maxima) != 1
        or np.count_nonzero(np.isclose(intensity, peak, rtol=1e-10, atol=0)) > 1
    ):
        return None

    # Obtiene el índice correspondiente al máximo del perfil.
    i = int(maxima[0])

    # Localiza los índices cuya intensidad es inferior a la mitad del máximo.
    # np.flatnonzero devuelve los índices de los elementos no nulos que cumplen la condición.
    left = np.flatnonzero(intensity[:i] < peak / 2)
    right = np.flatnonzero(intensity[i + 1 :] < peak / 2)

    # Descarta perfiles que no alcanzan la mitad de la intensidad máxima en alguno de los lados.
    if not len(left) or not len(right):
        return None

    # Selecciona los puntos a media altura más próximos al máximo.
    a, b = int(left[-1]), int(i + 1 + right[0])

    # Calcula las coordenadas de los cruces a media altura mediante
    # interpolación lineal entre los puntos consecutivos que delimitan cada cruce.
    xl = coordinate[a] + (peak / 2 - intensity[a]) / (
        intensity[a + 1] - intensity[a]
    ) * (coordinate[a + 1] - coordinate[a])
    xr = coordinate[b - 1] + (peak / 2 - intensity[b - 1]) / (
        intensity[b] - intensity[b - 1]
    ) * (coordinate[b] - coordinate[b - 1])

    # Obtiene la anchura a media altura como la distancia entre ambos cruces.
    return float(xr - xl)


def component_fractions(e: ComplexArray, x: RealArray, y: RealArray) -> RealArray:
    """Calcula las contribuciones relativas de las componentes del campo en el plano XY."""
    # Calcula la contribución relativa de cada componente cartesiana (Ex, Ey, Ez)=e en la región focal.
    # Para ello, integra el módulo cuadrado de cada componente sobre el dominio espacial XY mediante la regla del trapecio en ambas direcciones.
    # Posteriormente, normaliza cada contribución respecto a la suma de las tres, obteniendo fracciones adimensionales.
    # El array e presenta dimensiones (ny, nx, 3), donde el último eje contiene las tres componentes cartesianas del campo eléctrico.
    integrated = trapezoid(trapezoid(abs(e) ** 2, x=x, axis=1), x=y, axis=0)

    # Obtiene la contribución total sumando las integrales de las tres
    # componentes cartesianas del campo.
    total = integrated.sum()

    # Normaliza las contribuciones individuales respecto a la contribución total.
    return integrated / total if total > 0 else np.zeros(3)
