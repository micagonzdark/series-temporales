"""
data_ingestion.py - descarga y limpieza de datos de mercado.

baja precios historicos de Yahoo Finance via yfinance,
los limpia un poco y los guarda en una base DuckDB local.
"""

import yfinance as yf
import polars as pl
import pandas as pd
import duckdb
from typing import List
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def fetch_market_data(tickers: List[str], period: str = "3y") -> pl.DataFrame:
    """
    descarga datos historicos de cada ticker desde Yahoo Finance
    y devuelve todo junto en un unico DataFrame de Polars.
    """
    all_data = []

    for ticker in tickers:
        logger.info(f"descargando {ticker}...")
        try:
            tkr = yf.Ticker(ticker)
            df = tkr.history(period=period)

            if df.empty:
                logger.warning(f"sin datos para {ticker}, lo salteo")
                continue

            df.reset_index(inplace=True)

            # yfinance devuelve fechas con timezone, DuckDB/Polars no lo manejan bien
            date_col = "Date" if "Date" in df.columns else "Datetime"
            if isinstance(df[date_col].dtype, pd.DatetimeTZDtype):
                df[date_col] = df[date_col].dt.tz_localize(None)

            pldf = pl.from_pandas(df)
            pldf = pldf.with_columns(pl.lit(ticker).alias("Ticker"))
            all_data.append(pldf)

        except Exception as e:
            logger.error(f"error descargando {ticker}: {e}")

    if not all_data:
        raise ValueError("no se pudo descargar ningun ticker.")

    return pl.concat(all_data, how="vertical_relaxed")


def clean_market_data(df: pl.DataFrame) -> pl.DataFrame:
    """
    ordena, estandariza nombres de columnas y rellena nulos.

    el forward fill es suficiente para los fines de fines de semana
    y feriados donde el mercado no opera.
    """
    date_col = "Date" if "Date" in df.columns else "Datetime"

    if date_col == "Datetime":
        df = df.rename({"Datetime": "Date"})
        date_col = "Date"

    df = df.sort(["Ticker", date_col])

    cols_to_fill = ["Open", "High", "Low", "Close", "Volume"]
    actual_cols = [c for c in cols_to_fill if c in df.columns]

    # rellenamos hacia adelante dentro de cada ticker para no mezclar series
    df = df.with_columns([
        pl.col(c).fill_null(strategy="forward").over("Ticker") for c in actual_cols
    ])

    # ojo: si las primeras filas de un ticker ya son nulas no hay nada que forwardfill
    return df.drop_nulls(subset=actual_cols)


def save_to_duckdb(df: pl.DataFrame, db_path: str, table_name: str = "merval_prices"):
    """
    guarda el DataFrame en una tabla de DuckDB.
    si la tabla ya existe la reemplaza completa.
    """
    logger.info(f"guardando en {db_path} tabla {table_name}...")
    con = duckdb.connect(db_path)
    try:
        # registramos el dataframe como vista virtual para que DuckDB lo lea directo
        con.register('df_view', df)
        con.execute(f"CREATE OR REPLACE TABLE {table_name} AS SELECT * FROM df_view")
    finally:
        con.close()
    logger.info("datos guardados correctamente.")
