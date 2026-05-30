"""
fetch_data.py - punto de entrada para bajar los datos.

corre esto una vez antes de abrir el dashboard.
tarda un par de minutos dependiendo de la conexion.
"""

import logging
from src.config import TICKERS
from src.data_ingestion import fetch_market_data, clean_market_data, save_to_duckdb

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def main():
    try:
        logger.info("arrancando ingesta de datos...")

        raw_df = fetch_market_data(TICKERS, period="3y")
        clean_df = clean_market_data(raw_df)
        save_to_duckdb(clean_df, "merval_data.db")

        logger.info("listo.")

    except Exception as e:
        logger.error(f"fallo la ingesta: {e}")
        exit(1)


if __name__ == "__main__":
    main()
