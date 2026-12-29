"""Definición de tipos compartidos por el motor científico"""

# Biblioteca de cálculo numérico y gestión de arrays multidimensionales.
import numpy as np

# Tipo genérico que permite anotar arrays de NumPy, especificando el tipo de dato de sus elementos.
from numpy.typing import NDArray

# Alias de tipo para arrays de números reales de doble precisión
# (64 bits por elemento).
RealArray = NDArray[np.float64]

# Alias de tipo para arrays de números complejos de doble precisión
# (64 bits para la parte real y 64 bits para la imaginaria).
ComplexArray = NDArray[np.complex128]
