# ♟️ Chess Insights Platform

> **Ingeniería de Datos y Microservicios aplicados al Análisis de Comunidades de Ajedrez.**

![Python](https://img.shields.io/badge/Python-3.9-blue?style=for-the-badge&logo=python&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Microservices-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![Neo4j](https://img.shields.io/badge/Neo4j-Graph_DB-008CC1?style=for-the-badge&logo=neo4j&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)

## Sobre el Proyecto

**Chess Insights** no es solo un script de análisis, sino una arquitectura de datos completa diseñada para explorar la dinámica social de los canales de ajedrez que más seguía en YouTube (*Rey Enigma, Capablanca, The Zugzwang Blog...*).

El proyecto responde a preguntas como:
* ¿Qué comunidades están más polarizadas?
* ¿Existen usuarios "puente" que comentan en canales rivales?
* ¿Cómo afecta la viralidad de un vídeo al sentimiento de los comentarios?

Todo ello orquestado sobre una infraestructura robusta de contenedores Docker.

## Arquitectura

El sistema sigue un patrón de microservicios desacoplados:

1.  **ETL:** Un servicio en Python que mina la API de YouTube, aplica limpieza de jerga (NLP) y carga datos.
2.  **Base de Datos (Neo4j):** Base de datos orientada a grafos para modelar relaciones `(Usuario)-[:COMENTO]->(Video)`.
3.  **Dashboard:** Interfaz web en Streamlit para visualizar KPIs, nubes de palabras y grafos en tiempo real.

## Tecnologías Principales

* **Docker Compose:** Orquestación de red interna y volúmenes persistentes.
* **NLP (TextBlob):** Análisis de sentimiento con corrección semántica de jerga (ej: *"brutal"* = positivo).
* **Generadores Python:** Uso de `yield` para procesamiento eficiente de memoria (streaming de datos).
* **Cypher Query Language:** Consultas avanzadas para detección de patrones sociales.

## Instalación y Uso

1.  **Clonar el repositorio:**
    ```bash
    git clone [https://github.com/TU_USUARIO/chess-insights-platform.git](https://github.com/TU_USUARIO/chess-insights-platform.git)
    cd chess-insights-platform
    ```

2.  **Configurar API Key:**
    Edita el archivo `docker-compose.yml` y añade tu clave de YouTube Data API v3.

3.  **Desplegar:**
    ```bash
    docker-compose up --build
    ```

4.  **Acceder:**
    * **Dashboard:** [http://localhost:8501](http://localhost:8501)
    * **Neo4j Browser:** [http://localhost:7474](http://localhost:7474)

---
*Proyecto desarrollado para la asignatura de Infraestructuras de Computación - La Salle Bonanova.*
