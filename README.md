# series temporales: mercado argentino como señal

proyecto para la materia de procesamiento de señales.

usamos precios del mercado argentino (Merval, YPF, Galicia) como señales de tiempo discreto
y aplicamos tecnicas de DSP para separar la tendencia de fondo del ruido de corto plazo.

la idea es que un precio financiero no es muy diferente a cualquier otra señal ruidosa:
tiene una componente de baja frecuencia (la tendencia) y una de alta frecuencia (el ruido),
y podemos usar filtros para separarlas.

---

## de donde viene este proyecto

originalmente era un screener fintech con dashboard interactivo.
lo reutilizamos para esta materia enfocando el analisis en:

- series de tiempo reales con datos de libre acceso (Yahoo Finance)
- filtrado con Savitzky-Golay (filtro de suavizado polinomial local)
- calculo de SNR (Signal-to-Noise Ratio) para cuantificar el ruido de cada activo
- deteccion de anomalias estadisticas en la serie (movimientos bruscos > 2.5 sigma)

el dashboard quedo como herramienta de visualizacion, pero el foco esta en el analisis.

---

## estructura del proyecto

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

## pipeline de datos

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

## como correrlo

**1. instalar dependencias**

```bash
python -m venv .venv
.venv\Scripts\activate      # windows
# source .venv/bin/activate # linux/mac

pip install -r requirements.txt
```

**2. bajar los datos** (tarda un par de minutos)

```bash
python fetch_data.py
```

genera `merval_data.db` con los ultimos 3 años de datos.

**3. abrir el dashboard**

```bash
python -m marimo edit dashboard.py
```

---

## la parte de señales

### `src/signals.py`

**`apply_savgol(series, window_length=31, polyorder=3)`**

aplica un filtro Savitzky-Golay a la serie de precios.
el filtro ajusta polinomios locales de grado `polyorder` en ventanas de `window_length` puntos.
es mejor que un promedio movil simple porque preserva mejor la forma de los picos.

la salida es la "señal de fondo" o tendencia suavizada.

**`calculate_snr(series, window_length=31, polyorder=3)`**

calcula el SNR de la serie:

```
señal = apply_savgol(serie)
ruido = serie original - señal
SNR   = std(señal) / std(ruido)
```

SNR alto → tendencia clara, poco ruido relativo  
SNR bajo → la serie es muy ruidosa, mucho movimiento sin direccion definida

### `src/analysis.py`

**`process_market_indicators(df, window_len=31)`**

para un DataFrame con columna `Close` calcula:
- `Return`: retorno diario
- `Rolling_Std`: desviacion estandar movil de 14 dias (volatilidad)
- `Is_Anomaly`: True si el retorno supera 2.5 sigmas de la ventana movil
- `Smoothed_Trend`: tendencia filtrada con Savitzky-Golay

**`match_historical_events(df, event_catalog, tolerance_days=4)`**

cruza cada fecha de la serie con el catalogo de eventos politicos/economicos.
usa `join_asof` de Polars para hacer el match por proximidad temporal.

**`calculate_ccl_indicators(df)`**

calcula el tipo de cambio CCL (Contado con Liquidacion) implicito:

```
CCL    = (GGAL en pesos × 10) / GGAL en dolares
brecha = (CCL / tipo oficial − 1) × 100
```

el 10 es porque cada ADR representa 10 acciones locales.

---

## activos

| ticker | que es |
|--------|--------|
| `^MERV` | indice Merval |
| `YPF` | YPF en dolares (NYSE) |
| `GGAL` | Galicia en dolares (NYSE) |
| `GGAL.BA` | Galicia en pesos (BYMA) |
| `ARS=X` | tipo de cambio oficial USD/ARS |

`GGAL` y `GGAL.BA` se usan juntos para calcular el CCL.

---

## dependencias principales

| libreria | para que se usa |
|----------|-----------------|
| `polars` | dataframes, pipeline de datos |
| `duckdb` | base de datos local analitica |
| `yfinance` | descarga de precios historicos |
| `scipy` | implementacion del filtro Savitzky-Golay |
| `plotly` | graficos interactivos |
| `marimo` | notebook reactivo para el dashboard |
| `numpy` | operaciones numericas |

---

## correr los tests

```bash
python -m pytest tests/ -v
```

---

## ver sin instalar nada

el dashboard esta exportado como HTML estatico en `docs/index.html`.
abri ese archivo en el navegador para ver los resultados sin correr nada.
