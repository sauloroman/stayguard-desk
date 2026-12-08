# Diccionario de Datos y Reglas de Limpieza

Este documento describe todas las variables del dataset limpio (`data/processed/hotel_bookings_clean.csv`), las variables derivadas y las columnas excluidas respecto al archivo original (`data/raw/hotel_bookings.csv`), generado mediante [prepare_dataset.py](../backend/ml/prepare_dataset.py).

---

## 1. Resumen de limpieza y trazabilidad

| Etapa | Registros | Detalle |
| :--- | ---: | :--- |
| Dataset original (`hotel_bookings.csv`) | 119,390 | 32 columnas originales (CC BY 4.0) |
| Sin huéspedes (`adults + children + babies = 0`) | -180 | Registros inválidos sin ocupantes |
| Estancia de 0 noches (`total_nights = 0`) | -645 | Registros sin pernocta real |
| Tarifa `adr` fuera de rango (`< 0` o `> 1000`) | -2 | Un valor negativo (`-6.38`) y un atípico extremo (`5400.0`) |
| Duplicados exactos tras selección de columnas | -35,051 | Eliminados antes de dividir `train/val/test` para evitar fuga entre particiones |
| **Dataset limpio final** | **83,512** | **29 variables predictoras + 1 objetivo (`is_canceled`), 0 valores nulos** |

### Distribución final de la variable objetivo (`is_canceled`)
* `0` (No cancelada): **59,875** (**71.70%**)
* `1` (Cancelada): **23,637** (**28.30%**)

---

## 2. Variable objetivo

| Variable | Tipo | Valores | Descripción |
| :--- | :--- | :--- | :--- |
| `is_canceled` | Binaria (`int`) | `0` = No, `1` = Sí | Indica si la reserva fue cancelada antes o al momento de la llegada. |

---

## 3. Variables predictoras finales (29 variables)

### A. Variables originales conservadas (24)

| Variable | Tipo | Valores / Rango | Descripción |
| :--- | :--- | :--- | :--- |
| `hotel` | Categórica | `City Hotel`, `Resort Hotel` | Tipo de establecimiento hotelero. |
| `lead_time` | Numérica (`int`) | `0` – `737` | Días transcurridos entre la fecha de reserva y la fecha de llegada. |
| `arrival_date_month` | Categórica | `January` – `December` | Mes previsto de llegada (estacionalidad). |
| `arrival_date_week_number` | Numérica (`int`) | `1` – `53` | Número de semana del año de la llegada. |
| `arrival_date_day_of_month` | Numérica (`int`) | `1` – `31` | Día del mes de la llegada. |
| `stays_in_weekend_nights` | Numérica (`int`) | `>= 0` | Noches de fin de semana (sábado/domingo) reservadas. |
| `stays_in_week_nights` | Numérica (`int`) | `>= 0` | Noches entre semana (lunes–viernes) reservadas. |
| `adults` | Numérica (`int`) | `>= 0` | Número de adultos en la reserva. |
| `children` | Numérica (`int`) | `>= 0` | Número de niños (4 nulos originales imputados con `0`). |
| `babies` | Numérica (`int`) | `>= 0` | Número de bebés en la reserva. |
| `meal` | Categórica | `BB`, `FB`, `HB`, `SC`, `Undefined` | Plan de alimentación contratado. |
| `market_segment` | Categórica | `Online TA`, `Offline TA/TO`, `Groups`, `Direct`, `Corporate`, `Complementary`, `Aviation`, `Undefined` | Segmento de mercado origen de la reserva. |
| `distribution_channel` | Categórica | `TA/TO`, `Direct`, `Corporate`, `GDS`, `Undefined` | Canal de distribución por el cual ingresó la reserva. |
| `is_repeated_guest` | Binaria (`int`) | `0` = No, `1` = Sí | Indica si el huésped ya había visitado el hotel previamente. |
| `previous_cancellations` | Numérica (`int`) | `>= 0` | Reservas previas canceladas por el mismo cliente. |
| `previous_bookings_not_canceled` | Numérica (`int`) | `>= 0` | Reservas previas concretadas (no canceladas) por el cliente. |
| `reserved_room_type` | Categórica | `A`, `B`, `C`, `D`, `E`, `F`, `G`, `H`, `L` | Código de categoría de habitación solicitada al reservar. |
| `booking_changes` | Numérica (`int`) | `>= 0` | Número de modificaciones realizadas a la reserva antes del check-in. |
| `deposit_type` | Categórica | `No Deposit`, `Non Refund`, `Refundable` | Modalidad de depósito registrada en el sistema. |
| `days_in_waiting_list` | Numérica (`int`) | `>= 0` | Días que la reserva estuvo en lista de espera antes de confirmarse. |
| `customer_type` | Categórica | `Transient`, `Transient-Party`, `Contract`, `Group` | Tipo de contrato/cliente de la reserva. |
| `adr` | Numérica (`float`) | `0.0` – `1000.0` | Tarifa diaria promedio (*Average Daily Rate*, en EUR). |
| `required_car_parking_spaces` | Numérica (`int`) | `>= 0` | Lugares de estacionamiento solicitados. |
| `total_of_special_requests` | Numérica (`int`) | `>= 0` | Total de peticiones especiales registradas (cuna, piso alto, etc.). |

### B. Variables derivadas (*Feature Engineering*, 5)

| Variable | Tipo | Fórmula / Origen | Descripción |
| :--- | :--- | :--- | :--- |
| `has_agent` | Binaria (`int`) | `1` si `agent` no es nulo, si no `0` | Indica si la reserva provino de una agencia de viajes. |
| `has_company` | Binaria (`int`) | `1` si `company` no es nulo, si no `0` | Indica si la reserva está asociada a un convenio empresarial. |
| `total_nights` | Numérica (`int`) | `stays_in_weekend_nights + stays_in_week_nights` | Duración total de la estancia en noches. |
| `total_guests` | Numérica (`int`) | `adults + children + babies` | Número total de huéspedes. |
| `is_family` | Binaria (`int`) | `1` si `children + babies > 0`, si no `0` | Indica si viajan menores en la reserva. |

---

## 4. Columnas originales excluidas (7)

| Columna | Motivo | Justificación |
| :--- | :--- | :--- |
| `reservation_status` | **Fuga de datos (*Data Leakage*)** | Toma valores `Check-Out`, `Canceled` o `No-Show`, que reflejan directamente la variable objetivo al finalizar la estancia. |
| `reservation_status_date` | **Fuga de datos (*Data Leakage*)** | Fecha en que se registró el estado final posterior a la reserva. |
| `assigned_room_type` | **Fuga temporal (*Post-booking*)** | Se asigna normalmente en check-in o confirmación operativa, no siempre al momento inicial de la reserva. |
| `country` | **Ética / Mitigación de sesgos** | Evita discriminación indirecta por nacionalidad y elimina 177 categorías altamente desbalanceadas hacia `PRT`. |
| `agent` | **Reemplazada por `has_agent`** | ID interno opaco de agencia con 13.69% nulos; el indicador binario generaliza mejor sin memorizar IDs. |
| `company` | **Reemplazada por `has_company`** | ID interno de empresa con 94.31% nulos; el indicador binario conserva la señal sin ruido de IDs escasos. |
| `arrival_date_year` | **Generalización temporal** | Solo contiene años históricos (`2015–2017`); excluirlo evita que el modelo dependa de años pasados al predecir reservas futuras. |
