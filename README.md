
<p align="center">

  <img src="src/fvbeam_studio/ui/resources/images/Logo FVB Centrado.png" alt="FVBeam Studio Logo" width="160">

</p>

<h1 align="center">FVBeam Studio</h1>

<p align="center">

  <strong>"Simulador para el análisis de haces vectoriales ópticos enfocados con lentes de alta apertura numérica."</strong>

</p>

<p align="center">

  <em>Una herramienta de escritorio para explorar la estructura espacial, vectorial y energética del campo electromagnético en el foco.</em>

</p>

<p align="center">

  <img src="https://img.shields.io/badge/Python-3.10%2B-blue" alt="Python 3.10+">

  <img src="https://img.shields.io/badge/GUI-PySide6-green" alt="PySide6">

  <img src="https://img.shields.io/badge/Status-MVP-orange" alt="Status MVP">

</p>

---

## Resumen

**FVBeam Studio** es una aplicación de escritorio para analizar haces vectoriales de forma simple y didáctica.

Contiene un conjunto de herramientas que permiten generar, visualizar y analizar distintos tipos de haces y polarizaciones, utilizando el formalismo de Richards–Wolf.

---

## Características principales

### Haces vectoriales avanzados

FVBeam Studio permite generar y analizar distintos tipos de haces ópticos:

- Haces gaussianos con polarización lineal o circular.

- Haces radiales y azimutales.

- Vórtices ópticos con carga topológica configurable.

### Enfoque vectorial exacto

El programa implementa el enfoque mediante integración directa de Richards-Wolf, incluyendo:

- Apodización aplanática.

- Aberraciones básicas de Zernike.

- Alta apertura numérica.

### Visualización científica

La aplicación permite visualizar de forma clara los resultados del campo enfocado:

- Plano focal **XY**.

- Corte axial **XZ**.

- Intensidad total.

- Componentes **|Ex|²**, **|Ey|²** y **|Ez|²**.

- Mapa de **polarización transversal**.

### Métricas automáticas

FVBeam Studio calcula automáticamente parámetros útiles para un análisis cientifico más riguroso:

- FWHM lateral.

- FWHM axial.

- Fracción de energía por componente.

### Presets y exportación

El flujo de trabajo está pensado para ser reproducible y fácil de guardar:

- Presets en formato **YAML**.

- Exportación de resultados en **PNG**, **NPZ** y **CSV**.



## Instalación y ejecución para el desarollo

FVBeam-Studio requiere Python 3.10 o posterior y es compatible tanto con Windows como con macOS.

Se ofrecen dos métodos de instalación:

- **`venv`**: mediante el gestor de entornos virtuales integrado en Python.
- **`Conda`**: mediante un gestor de paquetes, entornos y versiones de Python.

Ambos métodos permiten aislar las dependencias del proyecto y evitar conflictos con otras instalaciones de Python. 

Todos los comandos deben ejecutarse desde el directorio raíz del proyecto.

### 1. Instalación mediante `venv`

Este método utiliza el gestor de entornos virtuales incluido en Python y el gestor de paquetes `pip`.

#### Windows (PowerShell)

```powershell
# Crear el entorno virtual
python -m venv .venv

# Actualizar pip
.\.venv\Scripts\python.exe -m pip install --upgrade pip

# Instalar el proyecto y las dependencias de desarrollo
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"

# Ejecutar la aplicación
.\.venv\Scripts\python.exe -m fvbeam_studio
```

#### macOS (Bash / Zsh)

```bash
# Crear el entorno virtual
python3 -m venv .venv

# Actualizar pip
./.venv/bin/python -m pip install --upgrade pip

# Instalar el proyecto y las dependencias de desarrollo
./.venv/bin/python -m pip install -e ".[dev]"

# Ejecutar la aplicación
./.venv/bin/python -m fvbeam_studio
```

No es necesario activar manualmente el entorno virtual, ya que se utiliza directamente su intérprete de Python.

### 2. Instalación mediante `Conda`

Conda es un gestor de paquetes y entornos virtuales especialmente utilizado en proyectos científicos y de cálculo numérico. Permite gestionar versiones de Python, bibliotecas y dependencias externas.

Para utilizar este método es necesario tener instalado alguno de los siguientes gestores:

- [Anaconda](https://www.anaconda.com/download): distribución científica completa.
- [Miniconda](https://docs.conda.io/projects/miniconda/en/latest/): instalación mínima de Conda.
- [Miniforge](https://github.com/conda-forge/miniforge): distribución ligera basada en conda-forge.

#### Windows (PowerShell)

```powershell
# Crear un entorno Conda con Python 3.12 y pip
conda create -n fvbeam-studio python=3.12 pip -y

# Activar el entorno
conda activate fvbeam-studio

# Actualizar pip
python -m pip install --upgrade pip

# Instalar el proyecto y las dependencias de desarrollo
python -m pip install -e ".[dev]"

# Ejecutar la aplicación
python -m fvbeam_studio
```



#### macOS (Bash / Zsh)

```bash
# Crear un entorno Conda con Python 3.12 y pip
conda create -n fvbeam-studio python=3.12 pip -y

# Activar el entorno
conda activate fvbeam-studio

# Actualizar pip
python -m pip install --upgrade pip

# Instalar el proyecto y las dependencias de desarrollo
python -m pip install -e ".[dev]"

# Ejecutar la aplicación
python -m fvbeam_studio
```



### 3. Ejecuciones posteriores

Una vez instalado el proyecto, no es necesario volver a instalar todas las dependencias cada vez que se quiera ejecutar la aplicación.

#### Entorno `venv` en Windows

```powershell
.\.venv\Scripts\python.exe -m fvbeam_studio
```

#### Entorno `venv` en macOS

```bash
./.venv/bin/python -m fvbeam_studio
```

#### Entorno `Conda` en Windows y macOS

```bash
conda activate fvbeam-studio
python -m fvbeam_studio
```

También es posible ejecutar la aplicación mediante el comando definido en `pyproject.toml`, siempre que el entorno correspondiente esté activado:

```bash
fvbeam-studio
```

### 4. Pruebas automatizadas

Para comprobar el correcto funcionamiento del proyecto:

#### Windows (venv)

```powershell
.\.venv\Scripts\python.exe -m pytest
```

#### macOS (venv)

```bash
./.venv/bin/python -m pytest
```

#### Conda (Windows y macOS)

```bash
conda activate fvbeam-studio
python -m pytest
```

### 5. Consideraciones sobre la instalación

Tanto `venv` como `Conda` permiten crear entornos aislados para gestionar las dependencias del proyecto, aunque presentan algunas diferencias:

- **`venv`**: herramienta integrada en Python que utiliza una instalación existente del intérprete y crea un entorno virtual local en el directorio `.venv/`. Las dependencias se gestionan mediante `pip`.
- **`Conda`**: gestor de paquetes y entornos independiente que permite gestionar tanto la versión de Python como las bibliotecas y dependencias externas. Los entornos se almacenan, por defecto, fuera del directorio del proyecto.

En ambos métodos se utiliza `pip` para instalar FVBeam-Studio y sus dependencias, manteniendo `pyproject.toml` como fuente principal de configuración. No es necesario utilizar ambos métodos de instalación.

#### Instalación y resolución de dependencias

Al ejecutar el comando `python -m pip install -e ".[dev]"`, `pip` reconoce automáticamente el archivo `pyproject.toml` del directorio actual, cuyo nombre y estructura están definidos por los estándares de empaquetado de Python.

Los argumentos del comando tienen las siguientes funciones:

- `.`: indica que el proyecto se encuentra en el directorio actual.
- `-e`: instala el proyecto en modo editable, permitiendo modificar el código fuente sin reinstalarlo.
- `[dev]`: incluye las dependencias opcionales de desarrollo.

Durante la instalación, `pip` y el sistema de construcción (`setuptools`) utilizan las siguientes secciones de `pyproject.toml`:

- `[build-system]`: define el sistema de construcción del paquete.
- `[project]`: contiene los metadatos y las dependencias principales.
- `[project.optional-dependencies]`: define las dependencias opcionales.
- `[project.scripts]`: define los comandos de ejecución de la aplicación.
- `[tool.setuptools]` y sus subsecciones: configuran la localización de paquetes y la inclusión de recursos adicionales.

Por tanto, ni `venv` ni `Conda` determinan directamente qué dependencias necesita FVBeam-Studio. Ambos proporcionan el entorno aislado, mientras que `pip` gestiona la instalación del proyecto y sus dependencias.

#### Ejecución de la aplicación

Una vez completada la instalación, la aplicación puede iniciarse mediante el módulo `fvbeam_studio` o mediante el comando `fvbeam-studio` registrado durante la instalación del paquete.

En el caso de `venv`, la ruta del intérprete depende del sistema operativo:

- **Windows:** `.venv/Scripts/python.exe`.
- **macOS/Linux:** `.venv/bin/python`.

En Windows también se puede iniciar la aplicación mediante el script `./run_fvbeam.ps1`, utilizando el entorno `.venv` previamente configurado.

En el caso de `Conda`, basta con activar el entorno `fvbeam-studio` antes de ejecutar la aplicación.

El comando `fvbeam-studio` no debe confundirse con un ejecutable independiente, ya que requiere que Python y las dependencias estén instalados en el entorno correspondiente.

## Uso del simulador

### Simulación y configuración de parámetros

Seleccione el tipo de haz, configure sus parámetros físicos, ajuste la posición Z del plano XY y pulse **Calcular** para iniciar la simulación.

El cálculo se ejecuta en un hilo independiente de la interfaz gráfica, lo que permite mantener la aplicación operativa durante el procesamiento y cancelar la simulación en cualquier momento.

El menú **Archivo** permite realizar las siguientes operaciones:

- Cargar y guardar configuraciones en formato YAML.
- Exportar la visualización activa como imagen PNG.
- Exportar los campos calculados en formato NPZ.
- Exportar los tres perfiles de intensidad en formato CSV.

### Presets y casos de estudio

El menú **Presets → Explorar presets…** proporciona acceso a diez configuraciones de ejemplo, diseñadas para estudiar diferentes propiedades de los haces vectoriales y su enfoque.

El catálogo incluye:

- Haces gaussianos.
- Haces con polarización radial y azimutal.
- Vórtices ópticos con cargas topológicas opuestas.
- Configuraciones con diferentes aperturas numéricas.
- Medios de propagación idealizados: aire, agua, aceite y etanol.

Cada preset incluye una descripción del caso de estudio y permite consultar sus parámetros antes de incorporarlos al simulador.

La opción **Cargar parámetros** únicamente actualiza la configuración de la aplicación. Para iniciar el cálculo, es necesario pulsar **Simular**.

Los archivos de configuración se encuentran en `data/presets/`. 

### Visualización y referencia espacial 3D

La aplicación incorpora una representación tridimensional del sistema óptico cuyo objetivo es facilitar la interpretación espacial de los resultados.

El objetivo se representa mediante una lente biconvexa volumétrica y un conjunto de rayos que convergen hacia el foco geométrico. La flecha de distancia indica la separación entre el foco y el plano de observación, manteniéndose centrada sobre el eje óptico.

La interacción con la representación tridimensional permite:

- Rotar la escena alrededor del eje físico Y mediante el arrastre horizontal del ratón.
- Acercar y alejar la visualización mediante la rueda del ratón o los controles de zoom.
- Restablecer el nivel de ampliación mediante el control porcentual.

La rotación está restringida al eje Y, sin permitir desplazamientos laterales ni cambios de elevación, con el fin de preservar la orientación de la referencia óptica.

Esta representación tiene carácter ilustrativo y no está dibujada a escala.


## Fundamentos físicos y métodos numéricos

### Convenciones físicas

El simulador adopta las convenciones establecidas en la documentación de `docs/Teoría/`.

- Origen axial: Z = 0 corresponde al foco geométrico del sistema óptico.
- Propagación axial: se consideran posiciones positivas y negativas de Z mediante la fase completa de la formulación de Richards–Wolf.
- Intensidad: los resultados se expresan en unidades relativas.
- Escala de visualización: se utiliza una escala común para los planos XY, XZ y las tres componentes del campo.
- Convergencia numérica: la convergencia de la integración angular y la convergencia asociada a la discretización espacial se evalúan de forma independiente.

Estas convenciones deben tenerse en cuenta al interpretar y comparar los resultados de las simulaciones.

### Implementación numérica

El motor de cálculo está desarrollado en Python mediante NumPy y SciPy. La evaluación numérica de las integrales de Richards–Wolf utiliza los siguientes métodos de cuadratura:

- Cuadratura de Gauss–Legendre para la variable angular polar θ.
- Regla del trapecio periódica para la variable angular azimutal φ.

La interfaz gráfica está desarrollada mediante PySide6, mientras que la representación de los resultados utiliza Matplotlib y su módulo tridimensional `mplot3d`.


## Documentación y biblioteca teórica

### Biblioteca integrada

El menú **Teoría**, situado junto al menú Archivo, proporciona acceso a una biblioteca de documentos PDF que complementa los fundamentos físicos y matemáticos del simulador.

La biblioteca se abre en una ventana independiente y dispone de las siguientes funcionalidades:

- Organización de los documentos en cuatro pestañas.
- Búsqueda de texto mediante `Ctrl+F`.
- Navegación directa entre páginas.
- Ajuste al ancho de la ventana.
- Visualización de página completa.
- Control del nivel de ampliación.
- Adaptación automática al tema claro u oscuro de la aplicación.

Los documentos PDF originales se encuentran en `teoria-pdf/`.



### Actualización de la documentación

La opción **Actualizar teoría** permite sincronizar la biblioteca local con los documentos publicados en el repositorio oficial de GitHub.

El sistema compara los archivos disponibles localmente con los contenidos de `teoria-pdf/` en la rama predeterminada del repositorio y descarga únicamente aquellos que han sido modificados.

Los documentos descargados se validan antes de activar la biblioteca actualizada en la caché local. En ausencia de conexión a Internet, la aplicación mantiene disponible la última versión almacenada.



El procedimiento de publicación y actualización de documentos se describe en las [instrucciones de mantenimiento de la biblioteca](teoria-pdf/README.md).


## Validación y pruebas automatizadas

El proyecto incorpora un conjunto de pruebas automatizadas destinadas a verificar la consistencia física de los resultados, la implementación numérica y el funcionamiento de la aplicación.

Las pruebas abarcan:

- Comparación con referencias semianalíticas en el eje óptico y fuera de él.
- Propagación axial del campo electromagnético.
- Estados de polarización.
- Aberraciones ópticas.
- Convergencia numérica.
- Lectura, escritura y exportación de archivos.
- Integración y ciclo de vida de los componentes Qt.

Las pruebas se ejecutan mediante `pytest` desde el directorio raíz del proyecto.

### Windows (PowerShell)

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

### macOS/Linux (Bash / Zsh)

```bash
./.venv/bin/python -m pytest -q
```

### Conda (Windows y macOS/Linux)

```bash
conda activate fvbeam-studio
python -m pytest -q
```

La opción `-q` (*quiet*) reduce la información mostrada en la terminal, proporcionando un resumen conciso de los resultados.


## Arquitectura del proyecto

El código fuente se organiza de forma modular, separando el motor de cálculo, la interfaz gráfica, la visualización científica y la gestión de archivos.

| Directorio | Descripción |
|---|---|
| `src/fvbeam_studio/core/` | Parámetros físicos, modelos de haces, función pupila, cuadratura numérica, cálculo de campos y métricas. |
| `src/fvbeam_studio/ui/` | Interfaz gráfica PySide6, controladores y gestión de tareas cancelables. |
| `src/fvbeam_studio/viz/` | Representaciones gráficas y visualización científica independientes del motor de cálculo. |
| `src/fvbeam_studio/io/` | Gestión de presets, importación y exportación de datos con metadatos. |
| `data/presets/` | Configuraciones de ejemplo y casos de estudio. |
| `docs/Teoría/` | Documentación teórica y archivos fuente. |
| `teoria-pdf/` | Biblioteca de documentos teóricos en formato PDF. |
| `tests/` | Pruebas físicas, numéricas, de archivos y de integración de la interfaz gráfica. |

Esta separación facilita el mantenimiento, la validación independiente de los componentes y la incorporación de nuevas funcionalidades.


## Documentación adicional

Para ampliar la información sobre el funcionamiento, los fundamentos físicos y la evolución del proyecto, se recomienda consultar los siguientes documentos:

- [Manual de usuario](docs/Manual_Usuario.md): unidades, convenciones físicas, funcionamiento de la interfaz e interpretación de resultados.
- [Notas de Actualización](Actualizacion.md): configuraciones de ejemplo, parámetros y limitaciones físicas.
- [Mantenimiento de la biblioteca](teoria-pdf/README.md): procedimiento de publicación y actualización de los documentos PDF.


## Estado del proyecto

El software se encuentra actualmente en desarrollo, y continuará evolucionando mediante actualizaciones periódicas que incorporarán nuevas funcionalidades, mejoras de rendimiento y correcciones, con el objetivo de ofrecer una experiencia cada vez más completa.
