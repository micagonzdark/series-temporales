# Series temporales: mercado argentino como señal

Proyecto para la materia de procesamiento de señales.

Usamos precios del mercado argentino (Merval, YPF, Galicia) como señales de tiempo discreto
y aplicamos tecnicas de DSP para separar la tendencia de fondo del ruido de corto plazo.

La idea es que un precio financiero no es muy diferente a cualquier otra señal ruidosa:
tiene una componente de baja frecuencia (la tendencia) y una de alta frecuencia (el ruido),
y podemos usar filtros para separarlas.

---

## De donde viene este proyecto

Originalmente era un screener fintech con dashboard interactivo.
Lo reutilizamos para esta materia enfocando el analisis en:

- Series de tiempo reales con datos de libre acceso (Yahoo Finance)
- Filtrado con Savitzky-Golay (filtro de suavizado polinomial local)
- Calculo de SNR (Signal-to-Noise Ratio) para cuantificar el ruido de cada activo
- Deteccion de anomalias estadisticas en la serie (movimientos bruscos > 2.5 sigma)

El dashboard quedo como herramienta de visualizacion, pero el foco esta en el analisis.

---

## Estructura del proyecto

```
series-temporales/
├── fetch_data.py           # descarga datos de Yahoo Finance y los guarda en DuckDB
├── dashboard.py            # visualizacion interactiva (Marimo)
├── requirements.txt
├── src/
│   ├── config.py           # tickers, parametros del filtro, catalogo de eventos
│   ├── data_ingestion.py   # funciones de descarga y limpieza de datos
│   ├── signals.py          # filtro savitzky-golay y calculo de SNR  <- core del analisis
│   └── analysis.py         # retornos, volatilidad, anomalias, tipo de cambio CCL
└── tests/
    └── test_processing.py  # tests de las funciones principales
```

---

## Pipeline de datos

```
Yahoo Finance (yfinance)
        |
        v
  fetch_market_data()        <- descarga los ultimos 3 años de cada ticker
        |
        v
  clean_market_data()        <- estandariza fechas, forward-fill de nulos
        |
        v
  merval_data.db (DuckDB)    <- base local, se regenera con fetch_data.py
        |
        v
  process_market_indicators() <- retornos, volatilidad movil, deteccion de anomalias
        |
        v
  apply_savgol() / calculate_snr()  <- aca entra el DSP
        |
        v
  dashboard.py               <- visualizacion
```

---

## Como correrlo

**1. Instalar dependencias**

```bash
python -m venv .venv
.venv\Scripts\activate      # windows
# source .venv/bin/activate # linux/mac

pip install -r requirements.txt
```

**2. Bajar los datos** (tarda un par de minutos)

```bash
python fetch_data.py
```

Genera `merval_data.db` con los ultimos 3 años de datos.

**3. Abrir el dashboard**

```bash
python -m marimo edit dashboard.py
```

---

## La parte de señales

### `src/signals.py`

**`apply_savgol(series, window_length=31, polyorder=3)`**

Aplica un filtro Savitzky-Golay a la serie de precios.
El filtro ajusta polinomios locales de grado `polyorder` en ventanas de `window_length` puntos.
Es mejor que un promedio movil simple porque preserva mejor la forma de los picos.

La salida es la "señal de fondo" o tendencia suavizada.

**`calculate_snr(series, window_length=31, polyorder=3)`**

Calcula el SNR de la serie:

```
señal = apply_savgol(serie)
ruido = serie original - señal
SNR   = std(señal) / std(ruido)
```

SNR alto → tendencia clara, poco ruido relativo  
SNR bajo → la serie es muy ruidosa, mucho movimiento sin direccion definida

### `src/analysis.py`

**`process_market_indicators(df, window_len=31)`**

Para un DataFrame con columna `Close` calcula:
- `Return`: retorno diario
- `Rolling_Std`: desviacion estandar movil de 14 dias (volatilidad)
- `Is_Anomaly`: True si el retorno supera 2.5 sigmas de la ventana movil
- `Smoothed_Trend`: tendencia filtrada con Savitzky-Golay

**`match_historical_events(df, event_catalog, tolerance_days=4)`**

Cruza cada fecha de la serie con el catalogo de eventos politicos/economicos.
Usa `join_asof` de Polars para hacer el match por proximidad temporal.

**`calculate_ccl_indicators(df)`**

Calcula el tipo de cambio CCL (Contado con Liquidacion) implicito:

```
CCL    = (GGAL en pesos × 10) / GGAL en dolares
brecha = (CCL / tipo oficial − 1) × 100
```

El 10 es porque cada ADR representa 10 acciones locales.

---

## Activos

| Ticker | Que es |
|--------|--------|
| `^MERV` | Indice Merval |
| `YPF` | YPF en dolares (NYSE) |
| `GGAL` | Galicia en dolares (NYSE) |
| `GGAL.BA` | Galicia en pesos (BYMA) |
| `ARS=X` | Tipo de cambio oficial USD/ARS |

`GGAL` y `GGAL.BA` se usan juntos para calcular el CCL.

---

## Dependencias principales

| Libreria | Para que se usa |
|----------|-----------------|
| `polars` | Dataframes, pipeline de datos |
| `duckdb` | Base de datos local analitica |
| `yfinance` | Descarga de precios historicos |
| `scipy` | Implementacion del filtro Savitzky-Golay |
| `plotly` | Graficos interactivos |
| `marimo` | Notebook reactivo para el dashboard |
| `numpy` | Operaciones numericas |

---

## Correr los tests

```bash
python -m pytest tests/ -v
```

---

## Ver sin instalar nada

El dashboard esta exportado como HTML estatico en `docs/index.html`.
Abri ese archivo en el navegador para ver los resultados sin correr nada.
