# Series temporales: mercado argentino como señal

Proyecto personal para explorar series de tiempo financieras usando tecnicas de procesamiento de señales.

Usamos precios del mercado argentino (Merval, YPF, Galicia) como señales y aplicamos un filtro DSP
para separar la tendencia real del ruido de corto plazo. La idea es cuantificar cuanto del movimiento
de un activo es "señal" y cuanto es ruido politico o panico.

---

## Como correrlo

**Requisitos: Python 3.10 o superior.**

```bash
# 1. clonar el repo
git clone https://github.com/micagonzdark/series-temporales.git
cd series-temporales

# 2. crear entorno virtual e instalar dependencias
python -m venv .venv
.venv\Scripts\activate        # windows
# source .venv/bin/activate   # linux/mac
pip install -r requirements.txt

# 3. bajar los datos (tarda un par de minutos, descarga 3 años de precios)
python fetch_data.py

# 4. abrir el dashboard
python -m marimo edit dashboard.py
```

Eso es todo. Se abre el dashboard en el navegador automaticamente.

---

## Que hace

- Descarga precios historicos de Yahoo Finance (Merval, YPF, Galicia, dolar oficial)
- Aplica un filtro **Savitzky-Golay** para extraer la tendencia suavizada
- Calcula el **SNR** (Signal-to-Noise Ratio) de cada activo: cuanto ruido tiene respecto a su tendencia
- Detecta anomalias estadisticas: dias donde el retorno supero 2.5 desviaciones estandar
- Cruza esas anomalias con un catalogo de eventos politicos/economicos argentinos
- Calcula el tipo de cambio **CCL implicito** y la brecha con el dolar oficial

---

## Estructura

```
series-temporales/
├── fetch_data.py           # punto de entrada: baja y guarda los datos
├── dashboard.py            # visualizacion interactiva
├── src/
│   ├── config.py           # tickers y parametros del filtro
│   ├── data_ingestion.py   # descarga y limpieza de datos
│   ├── signals.py          # filtro Savitzky-Golay y calculo de SNR
│   └── analysis.py         # indicadores, anomalias y tipo de cambio CCL
└── tests/
    └── test_processing.py
```

---

## Ver sin instalar nada

El dashboard esta exportado como HTML estatico en `docs/index.html`.
Abri ese archivo en el navegador para ver los resultados sin instalar nada.
