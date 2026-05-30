"""
analysis.py - analisis de series de mercado argentino.

aca viven las funciones que procesan los datos de precios:
- calcular retornos y volatilidad
- detectar anomalias estadisticas
- cruzar eventos historicos con la serie
- calcular el tipo de cambio implicito (CCL) y la brecha
"""

import polars as pl
import numpy as np
from typing import Dict, List

from src.signals import apply_savgol


def process_market_indicators(df: pl.DataFrame, window_len: int = 31) -> pl.DataFrame:
    """
    a partir de una serie de precios calcula:
      - Return: retorno diario
      - Rolling_Std: volatilidad movil (14 dias)
      - Is_Anomaly: True si el retorno supera 2.5 desviaciones estandar
      - Smoothed_Trend: tendencia suavizada con el filtro savitzky-golay
    """
    df = df.with_columns([
        (pl.col("Close") / pl.col("Close").shift(1) - 1).alias("Return")
    ]).with_columns([
        pl.col("Return").rolling_std(window_size=14).alias("Rolling_Std")
    ])

    # anomalia = movimiento brusco que supera 2.5 sigmas
    df = df.with_columns(
        (pl.col("Return").abs() > (2.5 * pl.col("Rolling_Std"))).alias("Is_Anomaly")
    )

    # aplicamos el filtro de señales para extraer la tendencia
    if len(df) > window_len:
        prices = df["Close"].to_numpy()
        smoothed = apply_savgol(prices, window_length=window_len)
        df = df.with_columns(pl.Series("Smoothed_Trend", smoothed))
    else:
        # si hay muy pocos datos, la tendencia es el precio mismo
        df = df.with_columns(pl.col("Close").alias("Smoothed_Trend"))

    return df


def match_historical_events(
    df: pl.DataFrame,
    event_catalog: List[Dict[str, str]],
    tolerance_days: int = 4
) -> pl.DataFrame:
    """
    cruza cada fila de la serie con el catalogo de eventos historicos.

    usa join_asof de polars para hacer el match por fecha con tolerancia,
    que es mucho mas rapido que un loop anidado O(N*M).

    si no hay evento cercano, rellena con "Unknown Anomaly Event".
    """
    event_df = pl.DataFrame(event_catalog).with_columns(
        pl.col("date").str.to_date("%Y-%m-%d").alias("Date")
    ).sort("Date")

    df = df.with_columns(pl.col("Date").cast(pl.Date)).sort("Date")

    matched = df.join_asof(
        event_df.select(["Date", "title", "category"]),
        on="Date",
        strategy="nearest",
        tolerance=f"{tolerance_days}d"
    ).rename({
        "title": "Headline",
        "category": "Category"
    })

    return matched.with_columns([
        pl.col("Headline").fill_null("Unknown Anomaly Event"),
        pl.col("Category").fill_null("Unknown")
    ])


def calculate_ccl_indicators(df: pl.DataFrame) -> pl.DataFrame:
    """
    calcula el tipo de cambio CCL (Contado con Liquidacion) implicito
    usando la paridad entre GGAL en pesos (GGAL.BA) y en dolares (GGAL).

    formula: CCL = (GGAL.BA * 10) / GGAL
    brecha:  ((CCL / tipo_oficial) - 1) * 100

    ojo: el ratio 10 es porque cada ADR de GGAL representa 10 acciones locales.
    """
    df_ggalba = df.filter(pl.col("Ticker") == "GGAL.BA").select(["Date", "Close"]).rename({"Close": "GGAL_BA_Close"})
    df_ggal   = df.filter(pl.col("Ticker") == "GGAL").select(["Date", "Close"]).rename({"Close": "GGAL_Close"})
    df_arsx   = df.filter(pl.col("Ticker") == "ARS=X").select(["Date", "Close"]).rename({"Close": "ARS_X_Close"})

    df_ccl = df_ggalba.join(df_ggal, on="Date", how="inner").join(df_arsx, on="Date", how="inner")

    return df_ccl.with_columns([
        ((pl.col("GGAL_BA_Close") * 10) / pl.col("GGAL_Close")).alias("CCL_Price")
    ]).with_columns([
        (((pl.col("CCL_Price") / pl.col("ARS_X_Close")) - 1) * 100).alias("Brecha_Pct")
    ])
