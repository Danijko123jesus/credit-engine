# Motor de Decisión Crediticia PYME

Sistema de evaluación crediticia para pequeñas y medianas empresas. Analiza estados financieros, historial crediticio y variables externas para recomendar aprobación de crédito con explicación transparente del razonamiento.

## Arquitectura

```
Usuario → Netlify (Frontend estático) → Render (Backend FastAPI) → Motor de Decisión
```

## Stack

| Capa | Tecnología | Costo |
|------|-----------|-------|
| Frontend | HTML/CSS/JS puro | Gratis |
| Hosting frontend | Netlify | Gratis |
| Backend | FastAPI + Python | Gratis |
| Hosting backend | Render | Gratis |
| LLM | Groq API (LLaMA 3) | Gratis |
| PDF | ReportLab | Gratis |

## Estructura

```
credit-engine/
├── frontend/              # Netlify
│   ├── index.html         # Formulario wizard 5 pasos
│   ├── result.html        # Pantalla de resultados
│   ├── css/style.css
│   └── js/app.js
├── backend/               # Render
│   ├── main.py            # FastAPI (2 endpoints)
│   ├── services/
│   │   ├── ratios.py      # Cálculo de ratios financieros
│   │   ├── scoring.py     # Sistema de scoring ponderado
│   │   ├── llm.py         # Integración Groq API
│   │   └── pdf_report.py  # Generación PDF con ReportLab
│   ├── requirements.txt
│   └── Dockerfile
└── README.md
```

## API Endpoints

- `GET /api/health` — Health check
- `POST /api/evaluate` — Evaluar solicitud (devuelve decisión, score, explicación)
- `POST /api/report` — Generar PDF con reporte completo

## Scoring

| Componente | Peso |
|-----------|------|
| Liquidez | 20 |
| Rentabilidad | 20 |
| Endeudamiento | 15 |
| Cobertura | 15 |
| Apalancamiento | 10 |
| Historial crediticio | 10 |
| Estabilidad | 5 |
| Industria | 5 |

**Umbrales:** ≥ 70 → Aprobado | 45-69 → Revisión | < 45 → Rechazado

## Deploy

### Backend (Render)
1. Crear servicio web en Render desde el directorio `backend/`
2. Configurar variables de entorno: `GROQ_API_KEY` (opcional)
3. Render detecta automáticamente el `Dockerfile`

### Frontend (Netlify)
1. Conectar repositorio a Netlify
2. Directorio de publicación: `frontend`
3. En `js/app.js`, actualizar `API_BASE` con la URL de Render
