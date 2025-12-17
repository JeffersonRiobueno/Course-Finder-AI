# Udemy Course Finder AI

Esta herramienta de línea de comandos (CLI) automatiza la búsqueda y análisis de cursos en Udemy utilizando Inteligencia Artificial.

## Tecnologías

- **Python 3.11**
- **Typer**: Para la interfaz de línea de comandos.
- **Exa.ai**: Para la búsqueda semántica de cursos.
- **OpenAI (GPT-4o)**: Para extraer y estructurar información (precio, nivel, descripción).
- **Docker & Docker Compose**: Para la containerización.

## Configuración

1. Copia el archivo de ejemplo de variables de entorno:
   ```bash
   cp .env.example .env
   ```
2. Edita el archivo `.env` y agrega tus claves de API:
   - `EXA_API_KEY`: Tu clave de Exa.ai.
   - `OPENAI_API_KEY`: Tu clave de OpenAI.

## Uso con Docker (Recomendado)

Para buscar cursos sobre un tema (ej. "Python"):

```bash
docker compose run --rm app search "Python"
```

## Uso Local

1. Instala las dependencias:
   ```bash
   pip install -r requirements.txt
   ```
2. Ejecuta la aplicación:
   ```bash
   python -m app.main search "Python"
   ```
