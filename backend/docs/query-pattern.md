# Guía del Patrón de Consultas Dinámicas (`QueryOptions`) en StayGuard AI

Este documento describe cómo funciona el patrón genérico de **filtros dinámicos, selección de columnas (`columns`), ordenamiento (`sort`) y paginación (`pagination`)** en el backend Python de **StayGuard AI**, replicando exactamente el patrón de **BiblioCloud**.

---

## 1. Arquitectura y Flujo Desacoplado

```text
Frontend (GET /api/predictions?filters=...&columns=...&sort=...&page=...&limit=...)
   │
   ▼
Presentation (PredictionController + QueryValidator con Allowlist)
   │  Construye QueryOptions
   ▼
Application (PredictionService -> ListPredictionsUseCase)
   │  Llama a PredictionRepository.find_many(options)
   ▼
Domain (BaseRepository / BaseDatasource)
   │
   ▼
Infrastructure (MongoQueryMapper + MongoPredictionDatasource)
      Traduce QueryOptions → .find(filter, projection).sort().skip().limit()
```

---

## 2. Parámetros en la URL (`GET /api/predictions`)

| Parámetro | Formato | Ejemplo |
| :--- | :--- | :--- |
| `filters` | JSON serializado | `{"risk_level":"Alto"}` |
| `columns` | Campos separados por coma | `id,booking_label,xgboost_result,actual_outcome,created_at` |
| `sort` | `campo:dirección` (`asc` \| `desc`) | `created_at:desc` |
| `page` | Entero `>= 1` (default `1`) | `1` |
| `limit` | Entero `1..100` (default `20`) | `20` |

### Operadores soportados dentro de `filters`
- Igualdad directa (`{"hotel":"City Hotel"}`)
- `eq`, `ne`, `gt`, `gte`, `lt`, `lte`
- `in`, `nin` (arreglos)
- `contains` (búsqueda parcial insensible a mayúsculas con escape de regex)

### Campos permitidos (`allowlist`)
`id`, `booking_label`, `booking_input`, `xgboost_result`, `baseline_result`, `top_factors`, `actual_outcome`, `notes`, `created_at`, `risk_level`, `will_cancel`, `cancel_probability`, `hotel`, `deposit_type`, `market_segment`, `lead_time`.
