# StayGuard Desk — Sistema Hotelero con Predicción de Cancelaciones (XGBoost)

Aplicación web *full-stack* de gestión de reservas hoteleras (*PMS ligero*) que integra un modelo de **aprendizaje supervisado (XGBoost)** para estimar en tiempo real el riesgo de cancelación de cada reserva, sugerir acciones preventivas para recepción y persistir el historial operativo en **MongoDB Atlas** (`stayguard_db`).

* **Asignatura:** Fundamentos de Inteligencia Artificial
* **Estudiante:** Saulo Román Santillán Nava (`240642` · LITI – 7 – C)
* **Institución:** Universidad Tecnológica de Aguascalientes
* **Paradigma de IA:** Aprendizaje Supervisado — Clasificación Binaria (`is_canceled`)

---

## Tecnologías principales

* **Modelo y Ciencia de Datos:** Python 3.14, XGBoost (`XGBClassifier`), scikit-learn (`ColumnTransformer`, `DummyClassifier`, `LogisticRegression`, `DecisionTreeClassifier`), pandas, numpy, joblib, matplotlib, seaborn
* **Backend:** FastAPI, Uvicorn, Pydantic v2, Motor / PyMongo (`Clean Architecture` + Patrón Repositorio + Datasource)
* **Base de datos en la nube:** MongoDB Atlas (`stayguard_db`, colección `predictions`)
* **Frontend:** React 19, Vite 6, TypeScript, Tailwind CSS v4, Redux Toolkit (slices + thunks clásicos), React Hook Form, Axios, Lucide React

---

## Estructura del repositorio

```text
proyecto-final/
├── backend/
│   ├── artifacts/              # Preprocesador y modelos entrenados (.joblib) + evaluation_report.json
│   ├── docs/
│   │   └── query-pattern.md    # Guía del patrón de consultas dinámicas (QueryOptions)
│   ├── ml/                     # Pipeline reproducible de descarga, EDA, limpieza, entrenamiento y test
│   ├── src/
│   │   ├── config/             # Variables de entorno tipadas (envs.py)
│   │   ├── domain/             # Entidades, errores, QueryOptions, datasources y repositories abstractos
│   │   ├── application/        # DTOs Pydantic, casos de uso y servicios fachada
│   │   ├── infrastructure/     # MongoDB Atlas, mappers, datasource XGBoost + TreeSHAP, repositorios impl
│   │   ├── presentation/       # FastAPI, controladores, rutas, validador de queries y error handler
│   │   └── app.py              # Punto de entrada del servidor (puerto 8000)
│   ├── .env.example
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── api/                # HttpClientAdapter (Axios) y buildQueryParams
│   │   ├── components/         # Layout superior, componentes comunes y módulos de reservas
│   │   ├── config/             # Variables de entorno (VITE_API_URL)
│   │   ├── hooks/              # Store hooks, hooks de página, formularios y modales
│   │   ├── pages/              # ReservationsPage, PolicySimulatorPage, ModelAuditPage
│   │   ├── router/             # AppRouter
│   │   ├── services/           # Clases PredictionService y AnalyticsService
│   │   ├── store/              # Redux store, slices y thunks
│   │   ├── styles/             # Tailwind CSS v4 + tokens verde bosque
│   │   └── types/              # Contratos TypeScript
│   ├── .env.example
│   └── package.json
├── data/
│   ├── raw/                    # Dataset original descargado (hotel_bookings.csv)
│   └── processed/              # Dataset limpio y particiones train / val / test
├── docs/
│   ├── figures/                # Gráficas de EDA y evaluación en test (.png)
│   ├── data-source.md          # Procedencia, DOI y licencia CC BY 4.0
│   ├── data-dictionary.md      # Diccionario completo de variables y columnas excluidas
│   ├── eda-summary.json
│   ├── cleaning-summary.json
│   ├── split-summary.json
│   ├── validation-comparison.json
│   └── test-evaluation.json
└── README.md
```

---

## Requisitos previos

* **Python 3.12+** (probado en `Python 3.14.3`)
* **Node.js 20+** (probado en `v22.15.1`) y **npm**
* Clúster de **MongoDB Atlas** con usuario de lectura/escritura e IP autorizada en *Network Access*

---

## 1. Configuración de variables de entorno

### Backend (`backend/.env`)

Crea `backend/.env` tomando como base [backend/.env.example](backend/.env.example):

```env
PORT=8000
APP_ENV=development
MONGO_DB_NAME=stayguard_db
MONGODB_URI=mongodb+srv://<usuario>:<password>@<cluster>.mongodb.net/?appName=StayGuardAI
CORS_ORIGINS=http://localhost:5173
MODEL_ARTIFACTS_DIR=artifacts
RANDOM_STATE=42
```

> **Nota:** `MONGODB_URI` es obligatoria al iniciar el servidor FastAPI. La base `stayguard_db` y la colección `predictions` se crean automáticamente en Atlas al guardar la primera reserva.

### Frontend (`frontend/.env`, opcional)

Si el backend corre en una URL distinta a `http://localhost:8000/api`, crea `frontend/.env` a partir de [frontend/.env.example](frontend/.env.example):

```env
VITE_API_URL=http://localhost:8000/api
```

---

## 2. Reproducir el pipeline de Inteligencia Artificial (opcional / evidencia)

Los artefactos entrenados (`backend/artifacts/*.joblib`) y reportes ya están generados, pero puedes reproducir todo el flujo desde cero con semilla fija (`RANDOM_STATE=42`):

```powershell
# Crear entorno e instalar dependencias (una sola vez)
python -m venv backend\.venv
backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt

# 1. Descargar dataset real (CC BY 4.0) -> data/raw/hotel_bookings.csv (119,390 filas)
backend\.venv\Scripts\python.exe backend\ml\download_dataset.py

# 2. Auditoría de calidad y EDA -> docs/eda-summary.json + docs/figures/01..03.png
backend\.venv\Scripts\python.exe backend\ml\eda_audit.py

# 3. Limpieza, eliminación de fuga de datos y deduplicación -> 83,512 filas limpias
backend\.venv\Scripts\python.exe backend\ml\prepare_dataset.py

# 4. Partición estratificada (70/15/15) y ajuste del preprocesador solo en train
backend\.venv\Scripts\python.exe backend\ml\preprocessing.py

# 5. Entrenamiento de líneas base y XGBoost ajustado en train/val
backend\.venv\Scripts\python.exe backend\ml\train_models.py

# 6. Evaluación final en test (12,527 filas intactas) + gráficas + 4 casos representativos
backend\.venv\Scripts\python.exe backend\ml\evaluate_test.py
```

---

## 3. Cómo levantar el Backend

Desde la raíz del proyecto:

```powershell
backend\.venv\Scripts\python.exe backend\src\app.py
```

Si la conexión con MongoDB Atlas y la carga de XGBoost son exitosas, verás:

```text
Server running on port 8000
MongoDB connected to database "stayguard_db"
XGBoost & Baseline ML artifacts loaded successfully
```

* Comprobación rápida: `http://localhost:8000/api/health`
* Documentación interactiva Swagger: `http://localhost:8000/docs`

---

## 4. Cómo levantar el Frontend

En **otra terminal**, desde la raíz del proyecto:

```powershell
cd frontend
npm install
npm run dev
```

Abre en tu navegador **`http://localhost:5173`** (redirige automáticamente a `/reservations`).

### Scripts disponibles en `frontend/`

| Comando | Descripción |
| :--- | :--- |
| `npm run dev` | Inicia el servidor de desarrollo de Vite en el puerto `5173`. |
| `npm run build` | Verifica tipos de TypeScript (`tsc -b`) y genera el bundle en `frontend/dist/`. |
| `npm run lint` | Ejecuta ESLint sobre el frontend. |
| `npm run preview` | Previsualiza localmente el build de producción. |

---

## 5. Dataset, metodología y resultados experimentales

* **Fuente real:** *Hotel Booking Demand* (Nuno António, Ana de Almeida, Luís Nunes, *Data in Brief*, 2019 · DOI [`10.1016/j.dib.2018.11.126`](https://doi.org/10.1016/j.dib.2018.11.126)) bajo licencia **CC BY 4.0**. Ver [docs/data-source.md](docs/data-source.md).
* **Limpieza y prevención de fuga (*data leakage*):** de `119,390` registros se excluyeron `reservation_status`, `reservation_status_date`, `assigned_room_type` (fuga post-reserva), `country` (mitigación de sesgo por nacionalidad), `arrival_date_year` (generalización temporal) y se reemplazaron `agent`/`company` por banderas binarias. Tras quitar registros inválidos y `35,051` duplicados exactos, quedaron **`83,512` filas** y **`29` variables** (`68` tras One-Hot Encoding). Ver [docs/data-dictionary.md](docs/data-dictionary.md).
* **Partición estratificada (`random_state=42`):** `train` (`58,458`), `val` (`12,527`) y `test` (`12,527`, sin tocar durante el ajuste).

### Resultados oficiales en `test` (`12,527` reservas nunca vistas)

| Modelo | Accuracy | Precision | Recall | F1-Score | ROC-AUC | PR-AUC |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Dummy (Most Frequent) | 0.7170 | 0.0000 | 0.0000 | 0.0000 | 0.5000 | 0.2830 |
| Logistic Regression (Baseline) | 0.7830 | 0.7006 | 0.4073 | 0.5152 | 0.7964 | 0.6348 |
| Decision Tree (`max_depth=8`) | 0.7973 | 0.7218 | 0.4618 | 0.5632 | 0.8157 | 0.6454 |
| XGBoost (Default) | 0.8063 | 0.7182 | 0.5190 | 0.6026 | 0.8461 | 0.7130 |
| **XGBoost (Tuned)** | **0.8094** | **0.7195** | **0.5348** | **0.6136** | **0.8519** | **0.7204** |

Matriz de confusión de **XGBoost (Tuned)** en `test`: `TN = 8,243`, `FP = 739`, `FN = 1,649`, `TP = 1,896`.

---

## 6. Módulos de la aplicación y endpoints (`/api`)

### Módulos web
1. **Recepción (`/reservations`):** KPIs en vivo desde Atlas (*Llegadas esperadas*, *Ingresos activos ajustados por riesgo*, *Ingresos en riesgo*, *Check-ins confirmados*), alta de reservas con fechas reales, **importación de lotes CSV** con plantilla descargable, acciones rápidas (*Check-In*, *Cancelar*, *Ver análisis de riesgo*, *Editar*, *Eliminar*) y filtros dinámicos.
2. **Simulador y Casos (`/policy-simulator`):** ajuste interactivo de políticas (depósito, canal, anticipación, tarifa, estacionamiento, peticiones) y ejecución en vivo de los 4 casos representativos y límite.
3. **Auditoría del Modelo (`/model-audit`):** **monitoreo en producción** (tasa de acierto y matriz de confusión en vivo sobre reservas cerradas en Atlas), métricas en `test`, ficha CC BY 4.0 y gráficas generadas en Fase 2.

### Endpoints de la API

| Recurso | Rutas disponibles |
| :--- | :--- |
| **Salud** | `GET /api/health` |
| **Reservas / Predicciones** | `GET /api/predictions`, `GET /api/predictions/summary`, `GET /api/predictions/:id`, `POST /api/predictions`, `POST /api/predictions/batch`, `PATCH /api/predictions/:id`, `DELETE /api/predictions/:id` |
| **Analítica ML** | `GET /api/experiments`, `GET /api/test-cases`, `GET /api/dataset`, `GET /api/figures/:filename` |

Las consultas `GET /api/predictions` aceptan `filters` (JSON), `columns`, `sort`, `page` y `limit` (`1..100`) según [backend/docs/query-pattern.md](backend/docs/query-pattern.md).

---

## 7. Consideraciones éticas, limitaciones y uso de IA generativa

* **Privacidad:** el dataset no contiene PII (sin nombres, correos, teléfonos ni tarjetas).
* **Mitigación de sesgos:** se excluyó `country` para evitar discriminación indirecta por nacionalidad; la evaluación por tipo de hotel muestra desempeño equilibrado entre *City Hotel* (`recall=0.5380`) y *Resort Hotel* (`recall=0.5285`).
* **Limitaciones:** los datos históricos corresponden a dos hoteles portugueses (`2015–2017`) y reflejan un sesgo del PMS original en `Non Refund` (tasa histórica de cancelación de `99.36%` en registros crudos). El sistema funciona como herramienta de apoyo a recepción y **no debe tomar decisiones punitivas automáticas** sin supervisión humana.
* **Uso de herramientas generativas:** se utilizó asistencia de IA generativa para estructurar código *boilerplate*, redactar documentación y verificar arquitectura; todos los scripts de datos, entrenamientos, métricas sobre el conjunto de prueba y pruebas de integración con MongoDB Atlas fueron ejecutados y verificados directamente sobre el entorno real.
