# Procedencia, Licencia y Tratamiento de Datos — *Hotel Booking Demand*

Este documento respalda los requisitos de **procedencia, tamaño, permisos/licencia y privacidad** exigidos en la rúbrica de *Fundamentos de Inteligencia Artificial*.

---

## 1. Identificación de la fuente

* **Nombre del conjunto de datos:** *Hotel Booking Demand Datasets*
* **Autores:** Nuno António, Ana de Almeida y Luís Nunes
* **Publicación original:** *Data in Brief*, Vol. 22, febrero de 2019 (Elsevier)
* **DOI oficial:** <https://doi.org/10.1016/j.dib.2018.11.126>
* **URL de descarga directa utilizada (espejo público abierto):**
  `https://raw.githubusercontent.com/rfordatascience/tidytuesday/master/data/2020/2020-02-11/hotels.csv`
* **Script reproducible de descarga:** [download_dataset.py](../backend/ml/download_dataset.py)
* **Archivo local generado:** `data/raw/hotel_bookings.csv` (16.07 MB)

---

## 2. Permisos y Licencia

* **Licencia:** **Creative Commons Attribution 4.0 International (CC BY 4.0)**
* **Condiciones de uso:** Permite compartir, copiar, redistribuir y adaptar los datos para fines académicos o comerciales dando el crédito correspondiente a los autores originales.
* **Cita recomendada (APA):**
  > Antonio, N., de Almeida, A., & Nunes, L. (2019). Hotel booking demand datasets. *Data in Brief*, 22, 41–49. https://doi.org/10.1016/j.dib.2018.11.126

---

## 3. Alcance, tamaño y tratamiento de información sensible (PII)

* **Tamaño verificado en disco:** **119,390 registros** (reservas individuales) y **32 columnas**.
* **Cobertura real:** Reservas operativas reales de dos hoteles en Portugal (un hotel urbano — *City Hotel* — y un hotel vacacional — *Resort Hotel*) con fechas de llegada entre julio de 2015 y agosto de 2017.
* **Privacidad y datos personales (PII):** El conjunto académico descargado **no contiene nombres, correos electrónicos, teléfonos, direcciones ni números de tarjeta**, ya que toda información personal identificable fue eliminada por los autores antes de su publicación. Las agencias (`agent`) y empresas (`company`) aparecen únicamente como identificadores numéricos anonimizados.
* **Uso responsable y posibles sesgos:** Aunque `country` contiene el código de país (ISO 3166-3), en el **Paso 3 (Auditoría y EDA)** analizaremos si conviene excluirla o auditarla para evitar decisiones discriminatorias por nacionalidad. Asimismo, se revisarán columnas de fuga de datos (*data leakage*) como `reservation_status` y `reservation_status_date`, que solo existen *después* de concretarse o cancelarse la reserva.
