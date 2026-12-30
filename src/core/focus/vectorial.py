"""Cálculo del enfoque vectorial delcampo electromagnético mediante la integral de Richards–Wolf."""

# Permite posponer la evaluación de las anotaciones de tipo.
from __future__ import annotations

# Importación del tipo Callable, utilizado para indicar que un argumento de una función es otra función ejecutable.
from collections.abc import Callable

# Biblioteca de cálculo numérico y operaciones vectorizadas.
import numpy as np

# Importación de constantes físicas del módulo cientifico de SciPy.
from scipy.constants import c, mu_0

# Importación relativa de los parámetros de la simulación.
from ..parameters import SimulationParameters

# Importación del campo eléctrico y las direcciones de propagación sobre la esfera de referencia.
from ..optics.pupil import reference_sphere

# Importación de los alias de tipo.
from ..numerics.types import ComplexArray, RealArray


class SimulationCancelled(Exception):
    """Excepción personalizada que permite interrumpir la simulación."""


def evaluate_field(
    points: RealArray,
    p: SimulationParameters,
    cancelled: Callable[[], bool] | None = None,
    progress: Callable[[float], None] | None = None,
) -> tuple[ComplexArray, ComplexArray]:
    """Calcula los campos eléctrico E y magnético H mediante la integral vectorial de Richards–Wolf.

    La función permite evaluar ambos campos en cualquier conjunto de puntos
    espaciales expresados en metros, sin restringir el cálculo al plano focal.

    El campo magnético se obtiene integrando las contribuciones magnéticas
    individuales de cada onda plana, en lugar de calcularlo directamente
    a partir del campo eléctrico total en el foco.

    La integración se realiza por bloques de puntos para reducir el consumo
    de memoria.
    """

    # points: array de posiciones espaciales en las que se desea evaluar el campo electromagnético.
    # p: objeto que contiene los parámetros físicos y numéricos de la simulación.
    # cancelled: función opcional que no recibe argumentos y devuelve un booleano que indica si debe cancelarse la simulación.
    # progress: función opcional que recibe un número real entre 0 y 1 que representa la fracción de la simulación completada.

    # Se comprueba que los parámetros físicos y numéricos de la simulación sean válidos.
    p.validate()

    # np.asarray convierte los puntos de observación en un array de NumPy de precisión real de 64 bits.
    # Si points ya es un array con el tipo de dato solicitado, se evita realizar una copia innecesaria.
    points = np.asarray(points, dtype=np.float64)

    # points.ndim devuelve el número de dimensiones del array.
    # points.shape[-1] devuelve el tamaño de su última dimensión, que debe ser igual a tres (x,y,z).
    # np.isfinite comprueba que las coordenadas no contengan valores infinitos ni NaN.
    # np.all devuelve True únicamente cuando todos los elementos del array booleano son verdaderos.
    if points.ndim < 1 or points.shape[-1] != 3 or not np.all(np.isfinite(points)):
        raise ValueError("Se requieren puntos finitos de forma (...,3).")

    # Se almacenan las dimensiones originales del array para recuperarlas al finalizar el cálculo.
    shape = points.shape

    # Se reorganizan los puntos espaciales en una matriz de tres columnas, donde cada fila representa un punto (x, y, z).
    # reshape(-1, 3) indica que NumPy debe calcular automáticamente el número de filas, manteniendo tres columnas.
    flat = points.reshape(-1, 3)

    # s: matriz de vectores unitarios que indican la dirección de propagación de cada onda plana.
    # e: matriz de amplitudes complejas del campo eléctrico asociado a cada dirección de propagación.
    # weights: array unidimensional que contiene los pesos de integración numérica.
    s, e, weights = reference_sphere(p)

    # Se calcula el campo magnético asociado a cada onda plana mediante la relación H = n/(mu_0*c) * (s × E).
    # np.cross calcula el producto vectorial entre cada dirección de propagación y su correspondiente campo eléctrico.
    # El array h tiene las mismas dimensiones que e y contiene las componentes cartesianas Hx, Hy y Hz.
    h = p.refractive_index / (mu_0 * c) * np.cross(s, e)

    # Se agrupan las componentes de los campos eléctrico y magnético en una única matriz.
    # np.concatenate((e, h), axis=1) concatena ambas matrices a lo largo del eje de las columnas.
    # weights[:, None] selecciona todos los elementos del array de pesos mediante ":" y añade un nuevo eje mediante None, convirtiendo el array unidimensional de forma (N,) en un vector columna de forma (N, 1), sin modificar sus valores.
    # Mediante broadcasting, cada peso multiplica las seis componentes electromagnéticas de su correspondiente onda plana.
    amplitudes = np.concatenate((e, h), axis=1) * weights[:, None]

    # Reservamos memoria para almacenar los campos eléctrico y magnético calculados en cada punto de observación.
    # len(flat) devuelve el número total de puntos espaciales en los que se evaluará la integral.
    # np.empty crea un array sin inicializar sus elementos, ya que estos se sobrescribirán durante la integración.
    # Cada fila del array result almacenará las seis componentes electromagnéticas de un punto espacial.
    result = np.empty((len(flat), 6), dtype=np.complex128)

    # Se determina el número máximo de puntos espaciales que se procesarán simultáneamente en cada bloque.
    # p.block_size establece el tamaño máximo de bloque solicitado por el usuario.
    # len(s) devuelve el número total de direcciones de propagación discretizadas sobre la esfera de referencia.
    # El operador // realiza una división entera, descartando la parte decimal del resultado.

    # Se limita el tamaño de la matriz de factores de fases a aproximadamente dos millones de elementos complejos para evitar un consumo excesivo de memoria RAM durante la integración numérica.
    # Cada elemento de tipo complex128 ocupa 128 bits. Por tanto, dos millones de elementos ocupan aproximadamente 30.5 MiB.
    # Este límite permite procesar simultáneamente varios puntos espaciales sin tener que almacenar en memoria la matriz completa de fases de todos los puntos y direcciones de propagación.

    # max(1, ...) garantiza que se procese al menos un punto espacial por bloque.
    # min(...) selecciona el menor tamaño entre el solicitado por el usuario y el determinado por la restricción de memoria.
    block = min(p.block_size, max(1, 2_000_000 // len(s)))

    # Se recorren todos los puntos espaciales mediante bloques consecutivos.
    # range(inicio, final, paso) genera los índices iniciales de cada bloque.
    # start representa el índice del primer punto espacial que se procesará en la iteración actual.
    for start in range(0, len(flat), block):
        # Se comprueba si el usuario ha solicitado cancelar la simulación.
        if cancelled and cancelled():
            raise SimulationCancelled()

        # Se calcula el factor de fase complejo exp(i*k*s·r) de cada onda plana en cada punto espacial del bloque.
        # p.k: número de onda en el medio de propagación.
        # flat[start:start+block] selecciona los puntos espaciales correspondientes al bloque actual.
        # s.T devuelve la matriz transpuesta de s y el operador @ realiza una multiplicación matricial.
        phase = np.exp(1j * p.k * (flat[start : start + block] @ s.T))

        # Se aproxima numéricamente la integral vectorial de Richards–Wolf mediante una multiplicación matricial.
        # Cada factor de fase multiplica las seis componentes electromagnéticas "pesadas" de su correspondiente onda plana.
        # La multiplicación matricial suma las contribuciones de todas las direcciones de propagación para cada punto espacial.
        result[start : start + block] = phase @ amplitudes

        # Si se ha proporcionado una función de progreso, se actualiza la fracción de puntos espaciales procesados.
        # La división entre el número de puntos procesados y el número total de puntos proporciona un valor entre cero y uno.
        # min(1.0, ...) evita que el progreso supere la unidad cuando el último bloque contiene menos puntos que el tamaño establecido.
        if progress:
            progress(min(1.0, (start + block) / len(flat)))

    # Se aplica el prefactor complejo de la integral vectorial de Richards–Wolf: -i*k*f/(2*pi).
    # El operador *= multiplica todos los elementos del array result por el prefactor y almacena el resultado en el mismo array.
    result *= -1j * p.k * p.focal_length / (2 * np.pi)

    # Se comprueba que todas las componentes calculadas del campo electromagnético sean finitas.
    if not np.all(np.isfinite(result)):
        raise ValueError("El campo calculado no es finito. Revise los parámetros.")

    # Se separan las componentes del campo eléctrico y del campo magnético.
    # result[:, :3] selecciona todas las filas y las tres primeras columnas, correspondientes a Ex, Ey y Ez.
    # result[:, 3:] selecciona todas las filas y las columnas restantes, correspondientes a Hx, Hy y Hz.
    # reshape(shape) recupera las dimensiones originales de la malla de observación.
    # Finalmente, se devuelve una tupla que contiene los arrays complejos de los campos eléctrico y magnético.
    return result[:, :3].reshape(shape), result[:, 3:].reshape(shape)
