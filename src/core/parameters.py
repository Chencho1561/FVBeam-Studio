# Define los parámetros físicos, ópticos y numéricos necesarios y su validación y almacenamiento en archivos de configuración.
# Utilizamos unidades del SI en el backend, mientras que en la interfaz de usuario se emplean unidades más convenientes (nm y µm).

# Permite utilizar anotaciones de tipo que hacen referencia a clases que todavía no han terminado de definirse.
from __future__ import annotations

# dataclass: permite definir clases destinadas principalmente a almacenar datos.
# field: permite personalizar la inicialización de los atributos.
# asdict: convierte una instancia de una dataclass en un diccionario.
from dataclasses import dataclass, field, asdict

# Representa un tipo de dato genérico, sin restringir su naturaleza.
from typing import Any

# Permite definir conjuntos cerrados de opciones mediante enumeraciones.
from enum import Enum

# Biblioteca de funciones y constantes matemáticas.
import math

# Clase abstracta que permite comprobar si un valor pertenece a un tipo numérico real.
from numbers import Real


class BeamType(str, Enum):
    """Enumera los tipos de haces vectoriales disponibles en la simulación."""

    # La herencia de str y Enum permite representar los tipos de haz
    # mediante cadenas de texto pertenecientes a un conjunto controlado.

    # Haz vectorial cilíndrico con polarización radial.
    RADIAL = "RADIAL"

    # Haz vectorial cilíndrico con polarización azimutal.
    AZIMUTAL = "AZIMUTAL"

    # Haz con polarización uniforme y perfil de intensidad gaussiano.
    GAUSSIANO = "GAUSSIANO"

    # Haz con polarización uniforme, envolvente gaussiana y fase helicoidal.
    VORTEX = "VORTEX"


class PolarizationType(str, Enum):
    """Enumera los estados de polarización uniforme disponibles."""

    # Polarización lineal.
    LINEAL = "LINEAL"

    # Polarización circular derecha.
    CIRCULAR_DERECHA = "CIRCULAR_DERECHA"

    # Polarización circular izquierda.
    CIRCULAR_IZQUIERDA = "CIRCULAR_IZQUIERDA"


# El decorador @dataclass genera automáticamente métodos especiales
# a partir de los atributos declarados en la clase, como __init__ para
# inicializar las instancias, __repr__ para obtener su representación
# textual y __eq__ para comparar instancias según sus atributos.
@dataclass
class AberrationCoefficients:
    """Almacena los coeficientes de aberración del sistema óptico."""

    # Se expresan en unidades de longitud de onda, utilizando polinomios
    # de Zernike simplificados sin factores de normalización RMS.
    # rho: coordenada radial normalizada de la pupila.
    # phi: coordenada angular azimutal de la pupila.

    # Desenfoque: desplazamiento axial de la posición del foco.
    # W = C_defocus * (2*rho**2 - 1).
    defocus: float = 0.0

    # Astigmatismo: diferencia de enfoque entre direcciones perpendiculares.
    # W = C_astigmatism * rho**2 * cos(2*phi).
    astigmatism: float = 0.0

    # Coma: deformación asimétrica de la distribución focal.
    # W = C_coma * (3*rho**3 - 2*rho) * cos(phi).
    coma: float = 0.0

    # Aberración esférica: diferencia de enfoque entre los rayos
    # que atraviesan las regiones centrales y periféricas de la pupila.
    # W = C_spherical * (6*rho**4 - 6*rho**2 + 1).
    spherical: float = 0.0

    def is_zero(self) -> bool:
        """Comprueba si el sistema está libre de las aberraciones consideradas."""

        # all devuelve True si todos los coeficientes son inferiores en valor absoluto a la tolerancia numérica establecida.
        return all(
            abs(v) < 1e-15
            for v in (self.defocus, self.astigmatism, self.coma, self.spherical)
        )


# frozen=True impide reasignar los atributos de la instancia una vez creada.
@dataclass(frozen=True)
class SimulationParameters:
    """Almacena los parámetros físicos, ópticos y numéricos de la simulación."""

    # Longitud de onda roja (defecto) en el vacío, expresada en metros.
    wavelength: float = 633e-9

    # Índice de refracción (vacio) del medio en el que se produce el enfoque.
    refractive_index: float = 1.0

    # Apertura numérica (defecto) del sistema óptico: NA = n*sin(theta_max).
    na: float = 0.85

    # Distancia focal (defecto)del sistema óptico, expresada en metros.
    focal_length: float = 3e-3

    # Radio de cintura del haz gaussiano incidente (defecto), expresado en metros.
    waist: float = 2.55e-3

    # Tipo de haz incidente (defecto)seleccionado para la simulación.
    beam: BeamType = BeamType.RADIAL

    # Estado de polarización uniforme (defecto) del haz incidente.
    polarization: PolarizationType = PolarizationType.LINEAL

    # Ángulo de orientación de la polarización lineal respecto al eje X (defecto), expresado en radianes.
    linear_angle: float = 0.0

    # Carga topológica del vórtice óptico (defecto).
    charge: int = 1

    # Coeficientes de aberración del sistema óptico.
    # default_factory genera una instancia independiente para cadaconjunto de parámetros.
    aberrations: AberrationCoefficients = field(default_factory=AberrationCoefficients)
    # ================================================================
    # DOMINIO ESPACIAL DE SIMULACIÓN
    # ================================================================

    # Semiextensión de la ventana transversal XY respecto al eje óptico.
    xy_extent: float = 1.5e-6

    # Límites inferior y superior del dominio axial, expresados en metros.
    z_min: float = -3e-6
    z_max: float = 3e-6

    # Posición axial del plano transversal XY que se desea evaluar (defecto).
    z_plane: float = 0.0

    # ================================================================
    # PARÁMETROS DE DISCRETIZACIÓN NUMÉRICA (defecto)
    # ================================================================

    # Número de puntos de muestreo en cada dirección transversal.
    nx: int = 65

    # Número de puntos de muestreo en la dirección axial.
    nz: int = 81

    # Número de nodos de integración en la dirección angular polar.
    n_theta: int = 32

    # Número de nodos de integración en la dirección angular azimutal.
    n_phi: int = 128

    # Número de puntos espaciales procesados simultáneamente por bloque.
    # Permite controlar el consumo de memoria durante la evaluación
    # numérica de las integrales del campo focal.
    block_size: int = 128

    # Tolerancia numérica utilizada en la comprobación de convergencia.
    tolerance: float = 1e-3

    # Activa o desactiva la comprobación de convergencia numérica.
    check_convergence: bool = True

    # ================================================================
    # MAGNITUDES FÍSICAS DERIVADAS
    # ================================================================

    # El decorador property permite acceder a magnitudes calculadas
    # dinámicamente como si fueran atributos de la clase.

    @property
    def theta_max(self) -> float:
        """Calcula el semiángulo máximo de apertura del sistema óptico."""

        # El resultado se expresa en radianes.
        return math.asin(self.na / self.refractive_index)

    @property
    def pupil_radius(self) -> float:
        """Calcula el radio de la pupila del sistema óptico aplanático."""

        # Aplica la condición del seno de Abbe:
        return self.focal_length * self.na / self.refractive_index

    @property
    def beta(self) -> float:
        """Calcula el factor de llenado de la pupila."""

        # Relaciona el radio de cintura del haz incidente con el radio de la pupila del sistema óptico: beta = w0/a.
        return self.waist / self.pupil_radius

    @property
    def k(self) -> float:
        """Calcula el número de onda en el medio."""

        # El resultado se expresa en rad/m.
        return 2 * math.pi * self.refractive_index / self.wavelength

    @property
    def helicity(self) -> int:
        """Devuelve el parámetro sigma asociado al estado de polarización."""

        # Asocia cada estado de polarización a un valor entero según la convención adoptada para representar los vectores de Jones.
        return {
            PolarizationType.LINEAL: 0,
            PolarizationType.CIRCULAR_IZQUIERDA: 1,
            PolarizationType.CIRCULAR_DERECHA: -1,
        }[self.polarization]

    # ================================================================
    # VALIDACIÓN DE LOS PARÁMETROS DE ENTRADA
    # ================================================================

    def validate(self) -> None:
        """Comprueba la validez física y numérica de los parámetros."""

        # Convierte los atributos de la instancia en un diccionario para facilitar su recorrido y validación.
        data = asdict(self)

        # Comprueba que las magnitudes físicas y espaciales sean números reales, excluyendo explícitamente los valores booleanos.
        for name in (
            "wavelength",
            "refractive_index",
            "na",
            "focal_length",
            "waist",
            "linear_angle",
            "xy_extent",
            "z_min",
            "z_max",
            "z_plane",
            "tolerance",
        ):
            if isinstance(data[name], bool) or not isinstance(data[name], Real):
                raise ValueError(f"{name}: se requiere un número real.")

        # Comprueba que los parámetros de tipo int o float sean finitos.
        for name, value in data.items():
            if isinstance(value, (int, float)) and not math.isfinite(value):
                raise ValueError(f"{name}: se requiere un valor finito.")

        # Comprueba que las magnitudes físicas que requieren valores
        # estrictamente positivos satisfagan dicha condición.
        # getattr permite acceder a un atributo mediante su nombre.
        for name in (
            "wavelength",
            "refractive_index",
            "na",
            "focal_length",
            "waist",
            "xy_extent",
        ):
            if getattr(self, name) <= 0:
                raise ValueError(f"{name} debe ser positivo.")

        # Garantiza que el cociente NA/n pertenezca al dominio físico.
        if self.na > self.refractive_index:
            raise ValueError("La apertura numérica debe cumplir 0 < NA ≤ n.")

        # Comprueba que el dominio axial esté correctamente ordenado.
        if self.z_min >= self.z_max:
            raise ValueError("El rango axial debe cumplir z_min < z_max.")

        # Restringe la tolerancia numérica al intervalo abierto (0, 1).
        if not 0 < self.tolerance < 1:
            raise ValueError("La tolerancia debe estar entre 0 y 1.")

        # Establece un número mínimo de puntos de discretización.
        for name, minimum in (
            ("nx", 3),
            ("nz", 3),
            ("n_theta", 2),
            ("n_phi", 4),
            ("block_size", 1),
        ):
            value = getattr(self, name)

            # Comprueba que satisfagan el mínimo establecido.
            if type(value) is not int or value < minimum:
                raise ValueError(f"{name} debe ser un entero ≥ {minimum}.")

        # Comprueba que la carga topológica sea un número entero.
        if type(self.charge) is not int:
            raise ValueError("La carga topológica debe ser entera.")

        # Comprueba que la opción de convergencia sea un valor booleano.
        if type(self.check_convergence) is not bool:
            raise ValueError("check_convergence debe ser booleano.")

        # Verifica que el tipo de haz y el estado de polarización pertenezcan a las enumeraciones definidas anteriormente.
        if not isinstance(self.beam, BeamType) or not isinstance(
            self.polarization, PolarizationType
        ):
            raise ValueError("Tipo de haz o polarización desconocido.")

        # Comprueba las aberraciones.
        if not isinstance(self.aberrations, AberrationCoefficients):
            raise ValueError("Se requiere un modelo de coeficientes de aberración.")

        # Comprueba que todos los coeficientes de aberración sean números reales finitos y no booleanos.
        if not all(
            isinstance(v, Real) and not isinstance(v, bool) and math.isfinite(v)
            for v in asdict(self.aberrations).values()
        ):
            raise ValueError("Los coeficientes de aberración deben ser finitos.")

        # Limita el tamaño de las mallas para prevenir un consumo excesivo de memoria durante la simulación.
        # nx**2: número de puntos de la malla transversal XY.
        # nx*nz: número de puntos de una malla longitudinal.
        # n_theta*n_phi: número total de nodos de integración angular.
        # La elección de los límites se basa en la experiencia práctica y en la capacidad de memoria del equipo en el que desarrollo la app.
        if (
            self.nx**2 + self.nx * self.nz > 2_000_000
            or self.n_theta * self.n_phi > 262_144
        ):
            raise ValueError(
                "Malla demasiado grande; reduzca el muestreo o la ventana."
            )

    # ================================================================
    # ALMACENAMIENTO DE VALORES
    # ================================================================

    def to_dict(self) -> dict[str, Any]:
        """Convierte los parámetros de simulación en un diccionario."""

        # Convierte recursivamente los atributos de la dataclass y sus dataclasses anidadas en diccionarios.
        result = asdict(self)

        # Extrae las cadenas de texto asociadas a las enumeraciones
        result["beam"] = self.beam.value
        result["polarization"] = self.polarization.value

        # Devuelve una representación de los parámetros independiente
        # de las clases y enumeraciones específicas del proyecto.
        return result

    # ================================================================
    # RECUPERACIÓN DE VALORES
    # ================================================================

    # classmethod permite utilizar la clase como primer argumento (cls),
    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> SimulationParameters:
        """Reconstruye y valida una configuración de simulación."""

        # Comprueba que los datos de entrada estén organizados.
        if not isinstance(data, dict):
            raise ValueError("Los parámetros deben ser un mapa (diccionario) YAML.")

        try:
            # Crea una copia del diccionario.
            values = dict(data)

            # Reconstruye las enumeraciones a partir de sus valores.
            # get permite utilizar un valor predeterminado cuando el parámetro correspondiente no está presente.
            values["beam"] = BeamType(values.get("beam", BeamType.RADIAL))
            values["polarization"] = PolarizationType(
                values.get("polarization", PolarizationType.LINEAL)
            )

            #  ** toma los nombres y valores de un diccionario y los pasa por separado.
            values["aberrations"] = AberrationCoefficients(
                **values.get("aberrations", {})
            )

            # Construimos una instancia de SimulationParameters utilizando los parámetros recuperados del diccionario.
            result = cls(**values)

            # Valida los parámetros.
            result.validate()

            return result

        # Captura errores asociados a tipos incompatibles, claves inexistentes o desbordamientos durante la reconstrucción.
        except (TypeError, KeyError, OverflowError) as exc:
            raise ValueError(f"Preset no válido: {exc}") from exc
