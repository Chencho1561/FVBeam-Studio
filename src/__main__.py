"""Permite iniciar la aplicación con python -m fvbeam_studio."""

# __main__.py: punto de entrada de un paquete Python.
# La opción -m indica a Python que localice y ejecute un módulo o paquete utilizando sus rutas de búsqueda (sys.path).
# En un paquete, Python ejecuta primero __init__.py y después __main__.py.
# El punto en ".main" indica una importación relativa: busca el módulo main.py dentro del mismo paquete.

# Importa la función principal de la aplicación.
from .main import main

# __name__ es una variable especial que Python asigna automáticamente a cada módulo.
# Si el módulo se ejecuta como programa principal, __name__ toma el valor "__main__".
# Si el módulo se importa desde otro archivo, __name__ contiene el nombre del módulo importado.
# Esta condición permite iniciar la aplicación únicamente cuando el módulo se ejecuta como programa principal, evitando que se inicie accidentalmente al importarlo.
if __name__ == "__main__":
    main()
