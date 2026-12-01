# EvidenceGuard

Diario inteligente con chatbot para documentar casos de acoso (vecinal, laboral, escolar y de conducción). El usuario cuenta lo ocurrido cada día en una conversación y el sistema guarda los mensajes y las pruebas con sus fechas, para poder generar después informes cronológicos.

## Estado del proyecto

Hecho:

- Base de datos SQLite con mensajes, hechos y pruebas.
- Chatbot con memoria persistente (Groq) que interpreta fechas relativas ("el jueves pasado").
- API con FastAPI para enviar mensajes y consultar el historial.

En desarrollo:

- Agente con LangGraph y herramientas para consultar días y temas anteriores en la base de datos.
- Dashboard en React.
- Informe en PDF de un intervalo de fechas, resumido día a día.

## Tecnologías

Python, uv, SQLite, Groq, FastAPI.

## Estructura

- `src/evidenceguard/diary/`: base de datos y chatbot.
- `src/evidenceguard/api/`: API con FastAPI.
- `src/evidenceguard/analysis/`, `ingestion/`, `reports/`: módulos previstos para análisis de pruebas, ingesta e informes.

## Puesta en marcha

1. Instalar dependencias: `uv sync`
2. Crear un archivo `.env` en la raíz con `GROQ_API_KEY` y `GROQ_MODEL`.
3. Arrancar la API: `uvicorn evidenceguard.api.main:app --reload`
4. Abrir `http://127.0.0.1:8000/docs` para probar los endpoints.

## Flujo de ramas

El trabajo se hace en `developer`, con una rama `feature/...` por funcionalidad y pull request. `main` solo recibe la versión final.
