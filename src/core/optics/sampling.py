"""Comprobación de las condiciones necesarias para resolver numéricamente el campo electromagnético y su distribución de intensidad."""

# Biblioteca estándar de Python para realizar operaciones matemáticas con valores escalares.
import math

# Importación de los parámetros de la simulación y de los tipos de haces.
from ..parameters import SimulationParameters, BeamType


def sampling_warnings(p: SimulationParameters) -> list[str]:
    """Comprueba si la resolución espacial satisface el criterio de Nyquist para la intensidad
    y estima el número mínimo inicial de muestras angulares necesarias para la integración de Richards–Wolf.

    Devuelve una lista de advertencias cuando la resolución seleccionada puede resultar insuficiente.
    """

    # Se inicializa una lista vacía que almacenará las advertencias de muestreo.
    warnings: list[str] = []

    # Se calculan el seno y el coseno del ángulo máximo de apertura del sistema óptico.
    st, ct = math.sin(p.theta_max), math.cos(p.theta_max)

    # Se calcula la máxima distancia radial al eje óptico dentro de la malla de observación XY.
    radius = math.sqrt(2) * p.xy_extent

    # Se determina la máxima distancia axial respecto al plano focal (z = 0).
    axial = max(abs(p.z_min), abs(p.z_max), abs(p.z_plane))

    # Se estima el número mínimo inicial de muestras del ángulo polar theta.
    # La expresión radius*st + axial*(1-ct) proporciona una cota de la variación de la proyección espacial sobre las direcciones de propagación.
    # Al multiplicar por el número de onda k, esta variación se expresa como una diferencia de fase en radianes.
    # La división entre 2*pi convierte dicha diferencia de fase en un número de ciclos completos.
    # El factor 4 establece un criterio de muestreo de cuatro muestras por ciclo de fase.
    # math.ceil redondea el resultado hacia el entero superior.
    # max(32, ...) establece un mínimo de 32 muestras polares, incluso cuando la variación de fase es pequeña.
    nt = max(32, math.ceil(4 * p.k * (radius * st + axial * (1 - ct)) / (2 * math.pi)))

    # Se calcula una cota superior de la máxima variación de la fase introducida por las aberraciones ópticas respecto al ángulo azimutal phi.
    # El astigmatismo presenta una dependencia angular de segundo orden, mediante cos(2*phi).
    # La coma presenta una dependencia angular de primer orden, mediante cos(phi).
    # Al derivar respecto a phi, el término de astigmatismo introduce un factor 2.
    # El factor 2*pi convierte los coeficientes de aberración, expresados en longitudes de onda, en radianes.
    # Los valores absolutos permiten estimar la máxima contribución de ambas aberraciones independientemente de su signo.
    # math.ceil redondea la cota obtenida hacia el entero superior.
    ab_order = math.ceil(
        2 * math.pi * (2 * abs(p.aberrations.astigmatism) + abs(p.aberrations.coma))
    )

    # Se obtiene el valor absoluto de la carga topológica del haz si este es de tipo vórtice.
    # La fase azimutal de un haz vórtice viene dada por exp(i*charge*phi), por lo que su carga topológica determina el número de ciclos de fase que se producen durante una vuelta completa alrededor del eje óptico.
    # Cuanto mayor sea el valor absoluto de la carga topológica, mayor deberá ser la resolución angular.
    # Si el haz no es de tipo vórtice, esta contribución se considera nula.
    charge = abs(p.charge) if p.beam == BeamType.VORTEX else 0

    # Se estima el número mínimo inicial de muestras del ángulo azimutal phi.
    # p.k*radius*st estima la máxima variación angular de la fase de propagación.
    # charge incorpora la variación de fase asociada a la carga topológica del haz.
    # ab_order incorpora la contribución angular de las aberraciones ópticas.
    # Los dos términos adicionales de valor 1 proporcionan margen para las dependencias angulares
    # de las componentes vectoriales del campo y el muestreo.
    # El factor 4 establece un criterio de cuatro muestras por ciclo angular estimado.
    # Se establece un mínimo de 32 muestras azimutales.
    nphi = max(32, 4 * (math.ceil(p.k * radius * st) + charge + 1 + ab_order + 1))

    # Se comprueba si el paso espacial de la malla transversal satisface el criterio de Nyquist para la intensidad.
    # La extensión total de la malla XY es 2*xy_extent y contiene nx puntos separados por nx-1 intervalos.
    # Por tanto, el paso espacial es dx = dy = 2*xy_extent/(nx-1).
    # La máxima frecuencia espacial transversal de la intensidad es 2*NA/wavelength, ya que la intensidad resulta del producto del campo eléctrico por su complejo conjugado.
    # Según el criterio de Nyquist, el paso espacial no debe superar wavelength/(4*NA).
    if 2 * p.xy_extent / (p.nx - 1) > p.wavelength / (4 * p.na):
        warnings.append("Paso XY superior a Nyquist de intensidad; aumente Nx.")

    # Se calcula la diferencia 1-cos(theta_max) mediante una expresión trigonométrica equivalente para evitar la pérdida de precisión numérica que puede producirse al restar
    delta_cos = st**2 / (1 + ct)

    # Se comprueba si el paso espacial de la malla axial satisface el criterio de Nyquist para la intensidad.
    # El paso axial dz se obtiene dividiendo la extensión total del intervalo Z entre sus nz-1 intervalos.
    # Las componentes axiales de los vectores de onda están comprendidas entre k*cos(theta_max) y k.
    # Por tanto, la máxima diferencia entre componentes axiales es k*(1-cos(theta_max)).
    # Esta diferencia determina la máxima frecuencia espacial axial de la intensidad.
    # El criterio de Nyquist establece un paso máximo de wavelength/(2*n*(1-cos(theta_max))),
    # donde n es el índice de refracción del medio y wavelength es la longitud de onda en el vacío.
    if (p.z_max - p.z_min) / (p.nz - 1) > p.wavelength / (
        2 * p.refractive_index * delta_cos
    ):
        warnings.append("Paso Z superior a Nyquist de intensidad; aumente Nz.")

    # Se comprueba si el número de muestras polares seleccionado es inferior al mínimo estimado.
    # Esta estimación constituye un punto de partida y no garantiza por sí sola la convergencia de la integral.
    # Puede ser necesario aumentar la resolución polar cuando existan aberraciones con una fuerte dependencia radial.
    if p.n_theta < nt:
        warnings.append(
            f"Estimación inicial: n_theta ≥ {nt}; refinar si hay fase radial intensa."
        )

    # Se comprueba si el número de muestras azimutales seleccionado es inferior al mínimo estimado.
    # Una resolución angular insuficiente puede impedir representar correctamente las variaciones de fase
    # asociadas a la propagación, la carga topológica y las aberraciones ópticas.
    if p.n_phi < nphi:
        warnings.append(f"Estimación inicial: n_phi ≥ {nphi}.")

    # Se comprueba si el número de puntos de la malla transversal es par.
    # El operador % devuelve el resto de una división entera, por lo que nx % 2 == 0 indica que nx es par.
    # En una malla uniforme y simétrica respecto al origen, un número par de puntos implica
    # que la coordenada cero queda situada entre los dos puntos centrales.
    # Utilizar un número impar de puntos permite incluir el origen (x = 0, y = 0) en la malla XY.
    if p.nx % 2 == 0:
        warnings.append("Nx par: la malla XY no contiene exactamente el origen.")

    # Se devuelve la lista con todas las advertencias generadas durante las comprobaciones.
    return warnings
