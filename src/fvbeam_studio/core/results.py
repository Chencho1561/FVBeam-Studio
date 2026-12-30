"""Almacenamiento y análisis de los campos electromagnéticos y resultados de la simulación."""

from __future__ import annotations

# Importación del decorador dataclass, que permite definir clases destinadas principalmente a almacenar datos.
# field permite configurar los atributos de una dataclass y crear listas o diccionarios independientes para cada objeto.
from dataclasses import dataclass, field

# Importación del tipo Any.
from typing import Any

# Biblioteca de cálculo numérico y operaciones vectorizadas.
import numpy as np

# Importación relativa de los parámetros de la simulación.
from .parameters import SimulationParameters

# Importación de los alias de tipo.
from .numerics.types import RealArray, ComplexArray


# El decorador @dataclass genera automáticamente métodos a partir de los atributos definidos en la clase.
@dataclass
class FieldPlane:
    """Almacena los campos eléctrico y magnético complejos calculados sobre un plano de observación.

    Los arrays tienen dimensiones (n_vertical, n_horizontal, 3), donde los dos primeros
    ejes representan las coordenadas espaciales de la malla y el último contiene
    las tres componentes cartesianas de cada campo.
    """

    # Array complejo que contiene las componentes cartesianas del campo eléctrico (Ex, Ey, Ez).
    e: ComplexArray

    # Array complejo que contiene las componentes cartesianas del campo magnético (Hx, Hy, Hz).
    h: ComplexArray

    # El decorador @property permite acceder al resultado de un método como si fuera un atributo de la clase.
    # Por ejemplo, se utiliza plano.components en lugar de plano.components().
    @property
    def components(self) -> RealArray:
        """Calcula el módulo al cuadrado de cada componente cartesiana del campo eléctrico."""

        # np.abs calcula el módulo de cada componente compleja del campo eléctrico.
        # Al elevarlo al cuadrado se obtienen las contribuciones |Ex|², |Ey|² y |Ez|².
        return np.abs(self.e) ** 2

    @property
    def intensity(self) -> RealArray:
        """Calcula la intensidad eléctrica total."""
        # self.components accede a la propiedad definida anteriormente.
        # sum(axis=-1) suma los elementos del último eje del array, que contiene las tres componentes.
        # De esta manera se obtiene |E|² = |Ex|² + |Ey|² + |Ez|² en cada punto de observación.
        # El array pasa de tener dimensiones (n_vertical, n_horizontal, 3)  a tener dimensiones (n_vertical, n_horizontal).
        return self.components.sum(axis=-1)

    @property
    def poynting(self) -> RealArray:
        """Calcula el vector de Poynting promediado temporalmente, conservando la escala relativa establecida por la normalización del campo incidente."""
        # self.h.conj() calcula el complejo conjugado de cada componente del campo magnético.
        # np.cross calcula el producto vectorial entre el campo eléctrico y el complejo conjugado.
        # El atributo .real extrae la parte real del producto vectorial complejo.
        # El factor 1/2 aparece al realizar el promedio temporal sobre un periodo de oscilación de los campos electromagnéticos armónicos.
        # El resultado contiene las tres componentes cartesianas del vector de Poynting (Sx, Sy, Sz).
        return 0.5 * np.cross(self.e, self.h.conj()).real


@dataclass
class SimulationResult:
    """Almacena los resultados completos de una simulación, incluyendo los parámetros físicos, las coordenadas espaciales del plano de observacion, los campos calculados,
    las métricas de análisis y la información sobre la convergencia numérica.

    Los campos electromagnéticos originales se conservan sin aplicar una normalización
    respecto a su intensidad máxima, separando así el cálculo físico de la visualización.
    """

    # Objeto que contiene los parámetros físicos y numéricos utilizados en la simulación.
    parameters: SimulationParameters
    # Array unidimensional que contiene las coordenadas transversales de la malla de observación.
    x: RealArray
    # Array unidimensional que contiene las coordenadas axiales de la malla de observación.
    z: RealArray
    # Campos eléctrico y magnético calculados sobre el plano transversal XY.
    xy: FieldPlane
    # Campos eléctrico y magnético calculados sobre el plano longitudinal XZ.
    xz: FieldPlane
    # Factor de normalización utilizado para representar las intensidades de ambos planos respecto a un máximo común, permitiendo comparar directamente sus valores relativos.
    normalization: float

    # Diccionario que almacena las magnitudes físicas y métricas obtenidas durante el análisis de los campos.
    # dict[str, Any] indica que las claves son strings y los valores pueden ser de cualquier tipo.
    # field(default_factory=dict) crea un diccionario vacío independiente para cada instancia de la clase, evitando que distintas simulaciones compartan accidentalmente el mismo diccionario.
    metrics: dict[str, Any] = field(default_factory=dict)

    # Diccionario que almacena los resultados del estudio de convergencia numérica.
    convergence: dict[str, Any] = field(default_factory=dict)

    # Lista que almacena las advertencias generadas durante la simulación.
    warnings: list[str] = field(default_factory=list)

    def metadata(self) -> dict[str, Any]:
        """Genera un diccionario de metadatos que recoge los parámetros, las convenciones físicas
        y los resultados del análisis numérico necesarios para documentar y reproducir la simulación.
        """
        return {
            # Versión del modelo físico y numérico utilizado en la simulación.
            "model_version": "0.0.1",
            # Conversión del objeto de parámetros en un diccionario para facilitar su exportación.
            "parameters": self.parameters.to_dict(),
            # Parámetro adimensional que caracteriza el llenado de la pupila por el haz incidente.
            "beta": self.parameters.beta,
            # Parámetro que identifica la helicidad o el sentido de polarización circular del haz incidente.
            "helicity": self.parameters.helicity,
            # Unidades y convenciones utilizadas para representar las aberraciones ópticas.
            "aberration_unit": "longitudes de onda; polinomios de Zernike simplificados; coma y astigmatismo presentan una orientación de referencia según el eje x",
            # Unidad de longitud utilizada para las coordenadas y distancias físicas.
            "length_unit": "m",
            # Convención temporal adoptada para representar los campos electromagnéticos armónicos.
            "time_convention": "exp(-i omega t)",
            # Se establece el foco geométrico del sistema óptico como origen de la coordenada axial.
            "z_origin": "foco geométrico del sistema óptico",
            # Prefactor complejo utilizado en la integral vectorial de Richards–Wolf.
            "prefactor": "-i k f / (2 pi)",
            # Condición de normalización del campo eléctrico incidente sobre la pupila.
            "pupil_normalization": "integral |E_pup|^2 rho d_rho d_phi = 1",
            # Se especifica que los campos calculados tienen una escala relativa.
            "field_scale": "realativos; no representan directamente valores absolutos de irradiancia en unidades SI",
            # Se utiliza el máximo común de las intensidades eléctricas totales de los planos XY y XZ como referencia para la normalización de las representaciones gráficas.
            "display_normalization": "maximo comun de las intensidades totales de los planos XY y XZ",
            # Valor numérico del factor de normalización empleado en la visualización.
            "normalization": self.normalization,
            # Paso espacial transversal, calculado como la diferencia entre dos coordenadas consecutivas.
            # float convierte el escalar de NumPy en un número real nativo de Python.
            "dx": float(self.x[1] - self.x[0]),
            # Paso espacial axial, calculado como la diferencia entre dos coordenadas consecutivas.
            "dz": float(self.z[1] - self.z[0]),
            # Magnitudes físicas y métricas obtenidas durante el análisis de los campos.
            "metrics": self.metrics,
            # Resultados del estudio de convergencia numérica.
            "convergence": self.convergence,
            # Advertencias generadas durante la simulación.
            "warnings": self.warnings,
        }
