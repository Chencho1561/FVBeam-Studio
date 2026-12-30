"""Definición de la pupila aplanática de referencia y normalización de la potencia de los haces sobre la misma."""

# Biblioteca de cálculo numérico y operaciones vectorizadas.
import numpy as np

# Importación relativa de los parámetros de la simulación.
from ..parameters import SimulationParameters

# Importación del campo eléctrico transversal sobre la pupila.
from ..beams.vector_beams import pupil_field

# Importación del factor de fase asociado a las aberraciones ópticas.
from ..focus.aberrations import aberration_phase

# Importación de la función que genera la malla angular y los pesos de la integración numérica.
from ..numerics.integrators import angular_grid

# Importación relativa de los alias de tipo.
from ..numerics.types import RealArray, ComplexArray


def reference_sphere(
    p: SimulationParameters,
) -> tuple[RealArray, ComplexArray, RealArray]:
    """Calcula el campo eléctrico sobre la esfera de referencia de un sistema óptico aplanático.

    Devuelve los vectores unitarios de propagación, las componentes cartesianas
    del campo eléctrico y los pesos de integración.

    El campo incidente se normaliza de modo que la integral de su intensidad
    sobre la pupila adimensional sea igual a uno. Esta normalización permite
    comparar distintos tipos de haz a igual potencia relativa, sin establecer
    una escala absoluta de potencia.
    """

    # p.theta_max: ángulo polar máximo de apertura del sistema óptico.
    # p.n_theta: número de puntos de discretización en la dirección polar.
    # p.n_phi: número de puntos de discretización en la dirección azimutal.

    # Se genera la malla angular que discretiza la superficie de la esfera de referencia y los pesos de integración.
    t, phi, weights = angular_grid(p.theta_max, p.n_theta, p.n_phi)

    # Se calculan las funciones trigonométricas de los ángulos polar y azimutal.
    st, ct, cp, sp = np.sin(t), np.cos(t), np.cos(phi), np.sin(phi)

    # Se aplica la condición del seno de Abbe, que relaciona la coordenada radial de la pupila con el ángulo polar de propagación.
    # La división por sin(theta_max) normaliza la coordenada radial, de modo que rho=0 corresponde al centro de la pupila y rho=1 a su borde.
    rho = st / np.sin(p.theta_max)

    # Se calcula el campo eléctrico incidente sobre la pupila para cada punto de la malla angular.
    ep = pupil_field(rho, phi, p)

    # Se calcula la integral de la intensidad del campo eléctrico sobre la pupila adimensional.
    # abs(ep)**2 calcula el módulo al cuadrado de cada componente compleja del campo eléctrico.
    # La suma interna con axis=-1 suma las contribuciones de Ex y Ey, obteniendo la intensidad transversal en cada punto.
    # El factor cos(theta)/sin(theta_max)**2 procede del Jacobiano del cambio de variable entre las coordenadas radial y polar de la pupila plana y la esfera de referencia.
    # Este factor transforma el elemento de integración angular sin(theta)*dtheta*dphi en el elemento de superficie de la pupila rho*drho*dphi.
    # La suma externa aproxima numéricamente la integral sobre toda la pupila.
    power = np.sum(
        np.sum(abs(ep) ** 2, axis=-1) * weights * ct / np.sin(p.theta_max) ** 2
    )

    # Se comprueba que la potencia calculada y las componentes del campo eléctrico sean numéricamente válidas.
    # np.isfinite comprueba que un valor no sea infinito ni NaN (Not a Number).
    # np.finfo(float).tiny devuelve el menor número positivo normalizado representable en doble precisión.
    # np.all comprueba que todos los elementos del array satisfagan la condición indicada.
    # Si alguna de las condiciones no se cumple, raise ValueError interrumpe la ejecución de la función y muestra un mensaje de error.
    if (
        not np.isfinite(power)
        or power <= np.finfo(float).tiny
        or not np.all(np.isfinite(ep))
    ):
        raise ValueError(
            "Pupila nula o no finita; revise el llenado y la carga topológica."
        )

    # Se normaliza la amplitud del campo eléctrico dividiendo por la raíz cuadrada de la potencia.
    ep = ep / np.sqrt(power)

    # Se proyecta el campo eléctrico transversal sobre los vectores unitarios radial y azimutal de la pupila.
    # El vector unitario radial tiene componentes cartesianas (cos(phi), sin(phi)).
    # El vector unitario azimutal tiene componentes cartesianas (-sin(phi), cos(phi)).
    # Los puntos suspensivos (...) conservan todos los ejes anteriores al último, donde se almacenan Ex y Ey.
    radial = ep[..., 0] * cp + ep[..., 1] * sp
    azimuthal = -ep[..., 0] * sp + ep[..., 1] * cp

    # Se transforma el campo eléctrico de la pupila plana a la superficie de la esfera de referencia.
    # La componente radial se transforma en la dirección polar de la esfera, adquiriendo una componente longitudinal Ez.
    # La componente azimutal conserva su orientación, ya que es perpendicular al plano de incidencia de cada rayo.
    e = np.stack(
        (
            radial * ct * cp - azimuthal * sp,
            radial * ct * sp + azimuthal * cp,
            -radial * st,
        ),
        axis=-1,
    )

    # Se aplica el factor de apodización sqrt(cos(theta)), característico de un sistema óptico aplanático.
    # Este factor tiene en cuenta la redistribución de la energía al transformar el campo de la pupila plana a la esfera de referencia.
    # También se incorpora el factor de fase complejo asociado a las aberraciones ópticas.
    # El operador *= realiza la multiplicación y almacena el resultado en el propio array e.
    e *= (np.sqrt(ct) * aberration_phase(rho, phi, p.aberrations))[..., None]

    # Se construye el vector unitario de propagación de cada onda plana en coordenadas cartesianas.
    s = np.stack((st * cp, st * sp, ct), axis=-1)

    # reshape(-1, 3) reorganiza los arrays s y e como matrices de tres columnas, sin modificar sus elementos.
    # El valor -1 indica que NumPy debe calcular automáticamente el número de filas a partir del número total de elementos.
    # De esta forma, los dos ejes angulares se combinan en un único eje que identifica cada punto de la esfer# Por ejemplo, un array de dimensiones (n_theta, n_phi, 3) pasa a tener dimensiones (n_theta*n_phi, 3).
    # ravel convierte el array bidimensional de pesos de integración en un array unidimensional de longitud n_theta*n_phi.
    # Cada fila de s y e queda asociada al peso de integración situado en la misma posición del array de pesos.
    return s.reshape(-1, 3), e.reshape(-1, 3), weights.ravel()
