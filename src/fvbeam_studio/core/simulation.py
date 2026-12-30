"""Ejecución de la simulación, verificación de la convergencia y cálculo de las magnitudes características del foco."""

# Permite utilizar anotaciones de tipo que hacen referencia a clases que todavía no han terminado de definirse.
from __future__ import annotations

# Importación de Callable para definir funciones que se reciben como argumentos en otras funciones.
from collections.abc import Callable

# Importación dereplace, que permite crear una copia de una dataclass modificando únicamente los atributos indicados.
from dataclasses import replace

# Biblioteca de cálculo numérico y operaciones vectorizadas.
import numpy as np

# Importación de los parámetros de la simulación.
from .parameters import SimulationParameters

# Importación de los campos electromagnéticos y los resultados de la simulacion.
from .results import FieldPlane, SimulationResult

# Importación de la función que evalúa los campos electromagnéticos mediante la integral de Richar-Wolf.
from .focus.vectorial import evaluate_field

# Importación de la función que genera las mallas de observación.
from .numerics.grids import observation_grids

# Importación de la función que comprueba la tolerancia numérica.
from .optics.sampling import sampling_warnings

# Importación de las funciones que calculan los parámetros caracatersiticos del foco y las contribuciones relativas de las componentes cartesianas del campo.
from .optics.psf import fwhm, component_fractions


def simulate(
    p: SimulationParameters,
    cancelled: Callable[[], bool] | None = None,
    progress: Callable[[float], None] | None = None,
) -> SimulationResult:
    """
    Ejecuta la simulación en los planos XY y XZ, comprueba la
    convergencia angular y calcula las magnitudes características del foco.

    La convergencia angular se comprueba aumentando por separado el número de
    muestras de los ángulos theta y phi y comparando el campo eléctrico complejo
    obtenido con el campo de la simulación anterior.
    """

    # Comprobación de la validez de los parámetros.
    p.validate()
    # Si se solicita comprobar la convergencia, se verifica que al duplicar el número de muestras de uno de los ejes angulares no se supere el límite de 262144 puntos.
    if p.check_convergence and p.n_theta * p.n_phi * 2 > 262_144:
        raise ValueError(
            "El refinamiento excedería el límite de malla angular, reduzca Nθ/Nφ."
        )

    # Creación de una copia independiente de los parámetros mediante su conversión a un diccionario y posterior reconstrucción del objeto SimulationParameters.
    p = SimulationParameters.from_dict(p.to_dict())

    # Generación de las coordenadas espaciales y de las mallas de los planos XY y XZ.
    x, z, xy_points, xz_points = observation_grids(p)

    # Reorganización de las mallas espaciales en arrays bidimensionales de forma (N, 3),
    # donde cada fila contiene las tres coordenadas cartesianas de un punto.
    points = np.concatenate((xy_points.reshape(-1, 3), xz_points.reshape(-1, 3)))

    # Evaluaciones del campo electromagnético:
    # 1 evaluación si no se comprueba la convergencia angular.
    # 3 evaluaciones si sí se comprueba: original, refinamiento en theta y refinamiento en phi.
    passes = 3 if p.check_convergence else 1

    def report(stage: int) -> Callable[[float], None]:
        """
        Convierte el progreso individual de cada evaluación en el progreso global
        de la simulación, expresado mediante un valor comprendido entre 0 y 1.
        """

        # stage indica el número de evaluaciones completadas.
        # fraction indica la fracción completada de la evaluación actual.
        # La función lambda recibe fraction y calcula el progreso global.
        # Si no se ha proporcionado una función progress, no se realiza ninguna acción.
        return lambda fraction: (
            progress((stage + fraction) / passes) if progress else None
        )

    # Evaluación inicial de los campos eléctrico y magnético en todos los puntos del plano de observación.
    e, h = evaluate_field(points, p, cancelled, report(0))

    # Diccionario que almacena la información relativa a la convergencia numérica.
    # Se indica si se solicita comprobar la convergencia angular y se establece que la convergencia espacial no ha sido comprobada.
    convergence: dict[str, object] = {
        "checked": p.check_convergence,
        "spatial_checked": False,
    }

    # Obtención de las advertencias asociadas al muestreo espacial y angular.
    warnings = sampling_warnings(p)

    # Comprobación de la convergencia angular, si se ha solicitado.
    if p.check_convergence:
        # Lista que almacena los errores relativos obtenidos al refinar cada eje angular.
        errors: list[float] = []

        # enumerate permite recorrer los nombres de los parámetros angulares y obtener simultáneamente el número de etapa correspondiente.
        # El argumento 1 indica que la numeración comienza en 1.
        for stage, name in enumerate(("n_theta", "n_phi"), 1):
            # getattr(p, name) obtiene el valor del atributo cuyo nombre contiene name.
            # Se construye un diccionario con dicho atributo y el doble de su valor.
            # El operador ** desempaqueta el diccionario como argumentos de replace.
            # Se genera así una copia de p duplicando únicamente el número de
            # muestras de theta o de phi, manteniendo el resto de parámetros constantes.
            refined = replace(p, **{name: 2 * getattr(p, name)})

            # Evaluación de los campos electromagnéticos utilizando la malla angular refinada.
            # El símbolo _ indica que el campo magnético devuelto no se utiliza en la comprobación de la convergencia.
            er, _ = evaluate_field(points, refined, cancelled, report(stage))

            # Cálculo del error relativo entre el campo eléctrico original y el refinado.
            # np.linalg.norm calcula la norma del array completo, teniendo en cuenta
            # todas las componentes complejas y todos los puntos de observación.
            # np.finfo(float).tiny proporciona el menor número positivo normalizado.
            error = float(
                np.linalg.norm(er - e) / max(np.linalg.norm(er), np.finfo(float).tiny)
            )

            # Almacenamiento del error relativo correspondiente al eje angular refinado.
            convergence[name + "_relative_field_error"] = error

            # Incorporación del error a la lista de errores relativos.
            errors.append(error)

        # La comprobación se considera satisfactoria si el mayor de los dos errores relativos es inferior o igual a la tolerancia establecida.
        convergence["passed"] = max(errors) <= p.tolerance

        # Si alguno de los errores supera la tolerancia, se genera una advertencia.
        if not convergence["passed"]:
            warnings.append("Convergencia angular NO alcanzada: aumente n_theta/n_phi.")

    else:
        # Si no se comprueba la convergencia angular, el resultado se considera experimental, ya que no se ha verificado su estabilidad frente al refinamiento.
        convergence["passed"] = False
        warnings.append("Convergencia angular no comprobada; resultado experimental.")

    # Número de puntos espaciales pertenecientes al plano XY.
    cut = p.nx**2

    # Extracción de los campos eléctrico y magnético correspondientes al plano XY.
    xy = FieldPlane(e[:cut].reshape(p.nx, p.nx, 3), h[:cut].reshape(p.nx, p.nx, 3))

    # Extracción de los campos correspondientes al plano XZ
    xz = FieldPlane(e[cut:].reshape(p.nz, p.nx, 3), h[cut:].reshape(p.nz, p.nx, 3))

    # Obtención del máximo global de intensidad eléctrica entre ambos planos.
    # Este valor se utiliza posteriormente como factor común de normalización
    scale = max(float(xy.intensity.max()), float(xz.intensity.max()))

    # argmax devuelve el índice del valor máximo.
    # np.unravel_index convierte dicho índice en los índices correspondientes a las dimensiones originales del array.
    # iy e ix representan la fila y la columna del máximo de intensidad en el plano XY.
    iy, ix = np.unravel_index(xy.intensity.argmax(), xy.intensity.shape)

    # Obtención de los índices espaciales del máximo de intensidad en el plano XZ.
    iz_ax, ix_ax = np.unravel_index(xz.intensity.argmax(), xz.intensity.shape)

    # Comprobación de si existen varios puntos con intensidades aproximadamente iguales al máximo del plano XY.
    # np.isclose compara cada intensidad con el máximo utilizando una tolerancia relativa de 10^-6 y una tolerancia absoluta nula.
    # np.count_nonzero cuenta el número de elementos que cumplen esta condición.
    # Si existe más de uno, se considera que el máximo lateral no es único.
    ambiguous_xy = (
        np.count_nonzero(
            np.isclose(xy.intensity, xy.intensity.max(), rtol=1e-6, atol=0)
        )
        > 1
    )

    # Diccionario que almacena las magnitudes características del foco.
    metrics = {
        # Anchura a media altura del perfil transversal en la dirección x.
        "fwhm_x_m": fwhm(x, xy.intensity[iy]),
        # Anchura a media altura del perfil transversal en la dirección y.
        "fwhm_y_m": fwhm(x, xy.intensity[:, ix]),
        # Anchura a media altura del perfil longitudinal en la dirección z,
        "fwhm_z_m": fwhm(z, xz.intensity[:, ix_ax]),
        # Coordenadas cartesianas del máximo de intensidad en el plano XY (metros).
        "xy_peak_x_m": float(x[ix]),
        "xy_peak_y_m": float(x[iy]),
        # Coordenadas transversales en las que se evalúa el perfil longitudinal.
        "axial_profile_x_m": float(x[ix_ax]),
        "axial_profile_y_m": 0.0,
        # Coordenada longitudinal del máximo de intensidad en el plano XZ.
        "xz_peak_z_m": float(z[iz_ax]),
        # Cálculo de las contribuciones relativas de las tres componentes cartesianas del campo eléctrico a la intensidad integrada sobre el plano XY.
        # tolist() convierte el array de NumPy en una lista de Python.
        "component_fractions_xy": component_fractions(xy.e, x, x).tolist(),
        # Indicación de que las anchuras calculadas son estimaciones obtenidas a partir de la malla espacial, cuya convergencia no ha sido comprobada.
        "fwhm_status": "sampled estimate; spatial convergence not checked",
    }

    # Si el máximo de intensidad del plano XY no es único, no se considera adecuado definir una anchura transversal asociada a un único máximo.
    if ambiguous_xy:
        # Se asigna None a ambas anchuras transversales para indicar
        # que no se proporciona un valor de FWHM en estas direcciones.
        metrics["fwhm_x_m"] = metrics["fwhm_y_m"] = None

        # Se añade al estado de las FWHM el motivo por el que no se calculan.
        metrics["fwhm_status"] += "; XY maximum not unique"

    # Construcción y devolución del objeto que contiene todos los resultados de la simulación.
    # Si el máximo de intensidad es nulo, se utiliza un factor de normalización igual a 1 para evitar divisiones entre cero.
    return SimulationResult(
        p, x, z, xy, xz, scale if scale > 0 else 1.0, metrics, convergence, warnings
    )
