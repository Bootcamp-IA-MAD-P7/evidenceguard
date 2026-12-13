# EvidenceGuard

Diario inteligente para documentar casos de acoso (vecinal, laboral, escolar, de conducción y online). Permite conversar con un asistente, registrar incidentes con su fecha, adjuntar pruebas verificables y generar informes cronológicos en PDF.

El informe no constituye una valoración jurídica.

## Funcionalidades

- Chat con memoria y un agente que consulta los incidentes registrados. Sus herramientas son de solo lectura.
- Registro de incidentes por fecha y categoría, desde el panel o la API.
- Subida de pruebas (audio, vídeo e imagen) con huella SHA-256.
- Transcripción local de audio y vídeo con faster-whisper.
- Verificación de que un archivo no ha cambiado desde que se subió.
- Informe en PDF por categoría e intervalo de fechas.
- Expediente en ZIP con el informe, las pruebas originales, las transcripciones y sus huellas SHA-256.
- Panel web con estadísticas, gráficos y tabla de incidentes, registro de incidentes, subida, reproducción y verificación de pruebas, chat y descarga del informe y del expediente.

## Tecnologías

| Parte | Herramientas |
| --- | --- |
| API | Python 3.12, FastAPI, SQLite |
| Agente | LangChain, LangGraph, Groq |
| Transcripción | faster-whisper |
| Informes | fpdf2 |
| Panel web | React, Vite, Tailwind CSS, Recharts |
| Dependencias | uv, npm |

## Estructura

- `src/evidenceguard/agent/`: agente y herramientas de consulta.
- `src/evidenceguard/api/`: API y esquemas.
- `src/evidenceguard/diary/`: base de datos y chatbot.
- `src/evidenceguard/ingestion/`: almacenamiento de pruebas y huella.
- `src/evidenceguard/transcription/`: transcripción.
- `src/evidenceguard/reports/`: informe en PDF.
- `frontend/`: panel web.
- `scripts/seed_demo.py`: carga de incidentes ficticios para la demostración.

## Puesta en marcha

Todos los comandos se ejecutan desde la raíz del proyecto.

1. Instalar dependencias: `uv sync`
2. Crear un archivo `.env` con estas variables:

   ```Text
   GROQ_API_KEY=
   GROQ_MODEL=
   ```

   Opcionales: `WHISPER_MODEL` (por defecto `small`) y `CORS_ORIGINS`.
3. Activar el entorno virtual: `source .venv/Scripts/activate` (Git Bash en Windows) o `source .venv/bin/activate` (Linux y macOS).
4. Cargar datos de demostración (solo si no hay incidentes): `python scripts/seed_demo.py`
5. Arrancar la API: `uvicorn evidenceguard.api.main:app --reload`
6. En otra terminal, arrancar el panel:

   ```bash
   cd frontend
   npm install
   npm run dev
   ```

El panel queda en `http://localhost:5173` y la documentación de la API en `http://127.0.0.1:8000/docs`.

La primera transcripción descarga el modelo, por lo que tarda más.

## Pruebas y verificación

Los endpoints de pruebas, bajo `/api/v1`:

| Método y ruta | Función |
| --- | --- |
| `POST /incidents/{incident_id}/evidence` | Subir una prueba |
| `GET /incidents/{incident_id}/evidence` | Listar las pruebas de un incidente |
| `GET /incidents/{incident_id}/evidence/{evidence_id}/verify` | Comprobar la huella |
| `GET /incidents/{incident_id}/evidence/{evidence_id}/file` | Ver o reproducir el archivo |

## Informe y expediente

Ambos reciben `start`, `end` y `category`.

| Método y ruta | Función |
| --- | --- |
| `GET /reports/pdf` | Descargar el informe en PDF |
| `GET /reports/zip` | Descargar el expediente en ZIP |

El expediente incluye `LEEME.txt`, que explica su contenido. Para comprobar las huellas, descomprimirlo y ejecutar dentro de la carpeta (Linux o Git Bash):

```bash
sha256sum -c SHA256SUMS.txt
```

## Privacidad y límites

- La base de datos y los archivos se guardan en `data/`, que no se sube al repositorio.
- La conversación y los incidentes que consulta el agente se envían a Groq.
- No hay inicio de sesión ni cifrado. El ZIP tampoco va cifrado: debe entregarse por un medio seguro.
- La huella se guarda en la misma base de datos: detecta cambios en el archivo, pero no una modificación conjunta del archivo y la base de datos.
- Todavía no hay pruebas automáticas.

## Próximos pasos

- Pruebas automáticas.
- Inicio de sesión y cifrado.
- Registrar la huella fuera del equipo con sello de tiempo.

## Flujo de ramas

Cada funcionalidad se desarrolla en una rama `feature/...` y entra en `developer` mediante pull request. `main` solo recibe la versión final.
