# Ingeniería de Datos — Taller 1 (2026-2)

---

## 1. WEB SCRAPING

### Contexto

Se desea extraer la información disponible en el sitio web [Books to Scrape](https://books.toscrape.com/), una página creada específicamente para practicar técnicas de web scraping.

El sitio contiene un catálogo de libros organizado por categorías y distribuido en varias páginas. Además, cada libro cuenta con una página de detalle que contiene información adicional.

### Objetivo

Desarrollar un programa en Python que recorra el catálogo completo, extraiga la información de las categorías y de los libros, y almacene los resultados en archivos Parquet.

Para realizar la extracción se deben utilizar:

- **Selenium** para navegar por las diferentes páginas del catálogo.
- **Beautiful Soup** para analizar el contenido HTML y extraer la información.
- **Pandas** para crear y guardar los archivos Parquet.

### Actividades

#### 1. Creación del entorno

Crear un entorno virtual utilizando Miniconda con Python 3.12. Usted es el responsable de instalar las librerías necesarias para el correcto funcionamiento del programa.

#### 2. Extracción de la información

Implementar un script (archivo `.py`) de Python que:

- Ingrese a la página principal.
- Recorra todas las páginas del catálogo.
- Identifique las categorías disponibles.
- Ingrese a la página de detalle de cada libro.
- Extraiga la información solicitada.
- Guarde los resultados en los archivos `categorias.parquet` y `libros.parquet`.

> **Importante:** no se permite escribir manualmente las categorías, los libros o la cantidad de páginas. Toda la información debe obtenerse directamente del sitio web.

### 3. Archivos de salida

#### Archivo `categorias.parquet`

| Campo | Descripción |
|---|---|
| `categoria` | Nombre de la categoría del libro. |
| `url_categoria` | Dirección web completa de la categoría. |
| `cantidad_libros` | Cantidad de libros que la página indica que pertenecen a la categoría. |
| `fecha_extraccion` | Fecha y hora en la que se extrajo la información. |
| `extraido_por` | Nombre o identificación del estudiante que ejecutó el programa. |

#### Archivo `libros.parquet`

| Campo | Descripción |
|---|---|
| `upc` | Código único del libro presentado en la sección Product Information. |
| `titulo` | Título completo del libro. |
| `categoria` | Categoría a la que pertenece el libro. |
| `descripcion` | Descripción del libro. Puede estar vacía cuando la página no proporcione una descripción. |
| `tipo_producto` | Tipo de producto indicado en la página. |
| `precio_sin_impuesto` | Precio del libro sin impuestos. |
| `precio_con_impuesto` | Precio del libro con impuestos. Este será el precio utilizado en los análisis. |
| `impuesto` | Valor del impuesto aplicado al libro. |
| `moneda` | Moneda en la que se encuentra expresado el precio. Por ejemplo, GBP. |
| `disponibilidad` | Texto completo relacionado con la disponibilidad del libro. |
| `cantidad_stock` | Cantidad de unidades disponibles del libro. |
| `calificacion` | Calificación del libro convertida a un número entre 1 y 5. |
| `cantidad_resenas` | Número de reseñas registradas para el libro. |
| `url_libro` | Dirección web completa de la página de detalle del libro. |
| `url_imagen` | Dirección web completa de la imagen de portada. |
| `fecha_extraccion` | Fecha y hora en la que se extrajo la información. |
| `extraido_por` | Nombre o identificación del estudiante que ejecutó el programa. |

### 4. Preguntas de análisis

Utilizando exclusivamente la información guardada en los archivos Parquet, responder las siguientes preguntas:

- ¿Cuántas categorías de libros existen?
- ¿Cuántos libros hay en cada categoría?
- ¿Cuál es el libro más caro? Si hay varios libros con el mismo precio máximo, se deben mostrar todos.
- ¿Hay algún libro que aparezca en más de una categoría? La comparación debe realizarse utilizando el `upc`.
- ¿Cuál es el libro más barato de cada categoría? Si hay varios libros con el mismo precio mínimo, se deben mostrar todos.
- ¿Cuánto más caro o más barato es cada libro respecto al precio promedio de su categoría?

  Para responder, se debe calcular:

  ```
  diferencia = precio del libro - precio promedio de su categoría
  ```

  - Un resultado positivo significa que el libro es más caro que el promedio.
  - Un resultado negativo significa que el libro es más barato que el promedio.
  - Un resultado igual a cero significa que cuesta lo mismo que el promedio.

- Suponiendo que se venden todas las unidades disponibles, ¿qué libro produciría el mayor ingreso dentro de cada categoría?

  El ingreso potencial se debe calcular mediante:

  ```
  ingreso potencial = precio_con_impuesto × cantidad_stock
  ```

  Si varios libros presentan el mismo ingreso potencial máximo, se deben mostrar todos.

### Entregables — Web Scraping

- El script de extracción, por ejemplo: `scraper.py`.
- El archivo `categorias.parquet`.
- El archivo `libros.parquet`.
- Un notebook con las respuestas a las preguntas llamado `analisis.ipynb`.
- Los cuatro archivos anteriores deben estar adentro de una carpeta llamada `web_scraping`.
- Evidencia de la creación del entorno virtual con las librerías instaladas (investigar la manera de guardar en un archivo las librerías que posee el entorno virtual usado para este ejercicio).

---

## 2. API'S

### Contexto

Se desea extraer información deportiva utilizando [API-Sports](https://api-sports.io/) y, específicamente, su API de fútbol denominada **API-Football**.

En este ejercicio se trabajará con la información de la Copa Mundial de Fútbol 2026. Se deberá consultar la API, procesar las respuestas en formato JSON, normalizar las columnas y guardar los resultados en archivos Parquet. Todo consumo del API se debe hacer mediante la librería `requests`.

Para realizar las consultas se utilizarán los siguientes valores:

```
Competición: Copa Mundial | league = 1 | season = 2026
```

### Objetivo

Desarrollar un programa en Python que consulte diferentes endpoints de API-Football, extraiga información de los equipos, los partidos y la clasificación, normalice los datos y almacene los resultados en archivos Parquet.

Para este ejercicio, **normalizar** significa:

- Convertir los datos JSON anidados en columnas simples.
- Cambiar los nombres de las columnas a español.
- Utilizar nombres en minúsculas y separados por guion bajo.
- Convertir cada columna al tipo de dato apropiado.
- Evitar columnas que contengan listas o diccionarios.
- Evitar registros duplicados.

### Actividades

#### 1. Creación del entorno

Crear un entorno virtual utilizando Miniconda con Python 3.12. Usted es el responsable de instalar las librerías necesarias para el correcto funcionamiento del programa.

#### 2. Registro y obtención de la API Key

Una API Key es una clave única que identifica y autoriza a una persona o aplicación para utilizar una API, permite al proveedor controlar quién accede al servicio, registrar el consumo y aplicar límites de solicitudes. Como funciona de manera similar a una contraseña, debe mantenerse privada y guardarse en variables de entorno o archivos `.env`, evitando escribirla directamente en el código o publicarla en repositorios de código como GitHub.

- Crear una cuenta gratuita en API-Sports.
- Obtener una API Key para API-Football.
- Guardar la API Key en un archivo `.env`.

Ejemplo:

```
API_SPORTS_KEY=coloque_aqui_su_api_key
```

La API Key se debe leer desde Python utilizando la librería `python-dotenv`.

La API Key **no debe** escribirse directamente dentro del código.

#### 3. Conexión con la API

Las solicitudes se deberán realizar utilizando la siguiente dirección base:

```
https://v3.football.api-sports.io
```

La API Key deberá enviarse en el encabezado `x-apisports-key`. La documentación de la página indica la manera de hacer esto.

Se deberán consultar los siguientes endpoints:

```
/teams | /fixtures | /standings
```

Los parámetros principales serán `league = 1` y `season = 2026`.

El programa debe verificar que la solicitud haya sido exitosa antes de procesar la respuesta. También debe revisar la información de paginación entregada por la API y recorrer todas las páginas cuando sea necesario.

> **Importante:** el plan gratuito tiene un límite diario de solicitudes. El programa debe evitar realizar varias veces la misma consulta.

#### 4. Extracción de la información

- Consultar los equipos participantes.
- Consultar todos los partidos de la competición.
- Consultar la clasificación de los grupos.
- Extraer los datos que se encuentran dentro de objetos JSON anidados.
- Normalizar los nombres y tipos de las columnas (ver ejemplos más abajo).
- Evitar guardar registros duplicados.
- Guardar los resultados en `equipos.parquet`, `partidos.parquet` y `clasificacion.parquet`.

> No se permite escribir manualmente los nombres de los equipos, partidos, estadios o resultados.

### 3. Archivos de salida

#### Archivo `equipos.parquet`

Un registro por cada equipo o selección participante.

| Campo | Descripción |
|---|---|
| `equipo_id` | Identificador numérico del equipo entregado por la API. |
| `nombre_equipo` | Nombre completo del equipo o selección. |
| `codigo_equipo` | Código corto del equipo. |
| `pais` | País representado por el equipo. |
| `anio_fundacion` | Año de fundación registrado en la API. Puede estar vacío. |
| `es_seleccion_nacional` | Indica si el equipo corresponde a una selección nacional. |
| `logo_url` | Dirección web del escudo o bandera del equipo. |
| `competencia_id` | Identificador de la competición consultada. |
| `temporada` | Temporada consultada. |
| `fecha_extraccion` | Fecha y hora en que se consultó la API. |
| `extraido_por` | Nombre o identificación del estudiante que ejecutó el programa. |
| `endpoint_origen` | Endpoint desde el cual se obtuvo la información. |

#### Archivo `partidos.parquet`

Un registro por cada partido.

| Campo | Descripción |
|---|---|
| `partido_id` | Identificador único del partido. |
| `competencia_id` | Identificador de la competición. |
| `competencia_nombre` | Nombre de la competición. |
| `temporada` | Temporada a la que pertenece el partido. |
| `ronda` | Fase o ronda del torneo en la que se disputó el partido. |
| `fecha_partido` | Fecha y hora del partido. |
| `zona_horaria` | Zona horaria utilizada por la API. |
| `estado_partido` | Estado del partido, por ejemplo finalizado, programado o suspendido. |
| `minuto_transcurrido` | Minuto de juego registrado por la API. |
| `arbitro` | Nombre del árbitro principal. |
| `estadio_id` | Identificador del estadio. |
| `estadio_nombre` | Nombre del estadio. |
| `estadio_ciudad` | Ciudad en la que se encuentra el estadio. |
| `equipo_local_id` | Identificador del equipo local. |
| `equipo_local_nombre` | Nombre del equipo local. |
| `equipo_visitante_id` | Identificador del equipo visitante. |
| `equipo_visitante_nombre` | Nombre del equipo visitante. |
| `gano_local` | Indica si el equipo local ganó el partido. |
| `gano_visitante` | Indica si el equipo visitante ganó el partido. |
| `goles_local` | Cantidad de goles anotados por el equipo local. |
| `goles_visitante` | Cantidad de goles anotados por el equipo visitante. |
| `penales_local` | Cantidad de goles del equipo local en la definición por penales. Puede estar vacío. |
| `penales_visitante` | Cantidad de goles del equipo visitante en la definición por penales. Puede estar vacío. |
| `fecha_extraccion` | Fecha y hora en que se consultó la API. |
| `extraido_por` | Nombre o identificación del estudiante que ejecutó el programa. |
| `endpoint_origen` | Endpoint desde el cual se obtuvo la información. |

#### Archivo `clasificacion.parquet`

Un registro por cada equipo dentro de un grupo.

| Campo | Descripción |
|---|---|
| `grupo` | Nombre del grupo al que pertenece el equipo. |
| `posicion` | Posición del equipo dentro del grupo. |
| `equipo_id` | Identificador del equipo. |
| `nombre_equipo` | Nombre del equipo. |
| `puntos` | Cantidad de puntos obtenidos. |
| `partidos_jugados` | Total de partidos jugados. |
| `partidos_ganados` | Total de partidos ganados. |
| `partidos_empatados` | Total de partidos empatados. |
| `partidos_perdidos` | Total de partidos perdidos. |
| `goles_favor` | Cantidad de goles anotados. |
| `goles_contra` | Cantidad de goles recibidos. |
| `diferencia_gol` | Diferencia entre los goles a favor y los goles en contra. |
| `forma_reciente` | Cadena que representa los resultados recientes del equipo. |
| `estado_clasificacion` | Estado del equipo dentro de la clasificación. |
| `descripcion_clasificacion` | Descripción adicional entregada por la API. Puede estar vacía. |
| `fecha_actualizacion` | Fecha de la última actualización de la clasificación. |
| `competencia_id` | Identificador de la competición. |
| `temporada` | Temporada consultada. |
| `fecha_extraccion` | Fecha y hora en que se consultó la API. |
| `extraido_por` | Nombre o identificación del estudiante que ejecutó el programa. |
| `endpoint_origen` | Endpoint desde el cual se obtuvo la información. |

### Ejemplos de normalización

Algunos campos de la respuesta JSON se encuentran dentro de varios niveles. El programa debe convertirlos en columnas simples.

| Campo original de la API | Columna normalizada |
|---|---|
| `team.id` | `equipo_id` |
| `team.name` | `nombre_equipo` |
| `team.logo` | `logo_url` |
| `fixture.id` | `partido_id` |
| `fixture.date` | `fecha_partido` |
| `fixture.venue.name` | `estadio_nombre` |
| `league.name` | `competencia_nombre` |
| `teams.home.id` | `equipo_local_id` |
| `teams.home.name` | `equipo_local_nombre` |
| `teams.away.id` | `equipo_visitante_id` |
| `teams.away.name` | `equipo_visitante_nombre` |
| `goals.home` | `goles_local` |
| `goals.away` | `goles_visitante` |
| `score.penalty.home` | `penales_local` |
| `score.penalty.away` | `penales_visitante` |
| `team.id` dentro de `standings` | `equipo_id` |
| `all.played` | `partidos_jugados` |
| `all.win` | `partidos_ganados` |
| `all.goals.for` | `goles_favor` |
| `all.goals.against` | `goles_contra` |

### 4. Preguntas de análisis

Utilizando exclusivamente los archivos Parquet generados, responder las siguientes preguntas:

- ¿Cuántos equipos participaron en la competición?
- ¿Cuántos partidos se jugaron en cada ronda?
- ¿Cuál fue el partido con mayor cantidad total de goles?

  La cantidad total de goles se debe calcular mediante:

  ```
  total_goles = goles_local + goles_visitante
  ```

  Si varios partidos tienen la misma cantidad máxima de goles, se deben mostrar todos.

- ¿Cuál fue el equipo que anotó más goles durante toda la competición?

  Se deben sumar los goles anotados por el equipo cuando jugó como local y cuando jugó como visitante. Si hay empate, se deben mostrar todos los equipos.

- ¿Cuál fue el equipo que ganó más partidos?

  Para responder se deben utilizar las columnas `gano_local` y `gano_visitante`. Las victorias se deben contar tanto cuando el equipo jugó como local como cuando jugó como visitante.

- ¿Cuál fue el equipo con la mejor diferencia de gol dentro de cada grupo?

  Si varios equipos tienen la misma diferencia máxima dentro del grupo, se deben mostrar todos.

- ¿Qué equipos terminaron en la primera posición de cada grupo?
- ¿Cuál fue el estadio en el que se disputaron más partidos?

  Si varios estadios tienen la misma cantidad máxima de partidos, se deben mostrar todos.

- ¿Existen partidos duplicados según el campo `partido_id`?
- ¿Cuántos valores nulos tiene cada columna de cada archivo?

### Entregables — API's

- El script de extracción, por ejemplo: `extractor_api.py`.
- El archivo `equipos.parquet`.
- El archivo `partidos.parquet`.
- El archivo `clasificacion.parquet`.
- Un notebook con las respuestas a las preguntas llamado `analisis.ipynb`.
- Los archivos anteriores deben estar adentro de una carpeta llamada `apis`.
- Evidencia de la creación del entorno virtual con las librerías instaladas (investigar la manera de guardar en un archivo las librerías que posee el entorno virtual usado para este ejercicio).

---

## 3. Análisis exploratorio de datos

### Objetivo

Seleccione libremente un dataset disponible en [Kaggle](https://www.kaggle.com/) que sea de su interés y realice un análisis exploratorio utilizando Python y las técnicas trabajadas en clase.

### Actividades

- Seleccionar un dataset de Kaggle que sea de su interés.
- Indicar el nombre del dataset, su fuente y el enlace de consulta o descarga.
- Presentar una descripción general del dataset.
- Realizar el análisis univariante.
- Realizar el análisis bivariante.
- Definir cinco preguntas interesantes que puedan responderse con los datos seleccionados.
- Generar el código de Python necesario para responder cada una de las cinco preguntas.
- Presentar los resultados obtenidos mediante tablas o visualizaciones, según corresponda.
- Escribir una conclusión breve para cada pregunta planteada.

### Entregable

Entregue un notebook de Jupyter que incluya:

- Información y enlace del dataset.
- Descripción general del dataset.
- Análisis univariante.
- Análisis bivariante.
- Las cinco preguntas propuestas.
- El código de Python, los resultados y las conclusiones.

> **Nota:** puede reutilizar el entorno virtual del punto de web scraping para este ejercicio.
