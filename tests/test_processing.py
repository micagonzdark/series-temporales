import polars as pl
import numpy as np
import datetime
from src.signals import calculate_snr
from src.analysis import process_market_indicators, calculate_ccl_indicators


def test_calculate_snr_tendencia_clara():
    # una tendencia lineal pura no tiene ruido, entonces el SNR tiene que ser alto
    series = np.linspace(10, 100, 100)
    snr = calculate_snr(series)
    assert snr > 10


def test_calculate_snr_serie_muy_corta():
    # si la serie es mas corta que la ventana del filtro, devuelve NaN
    series = np.array([1, 2, 3])
    snr = calculate_snr(series, window_length=31)
    assert np.isnan(snr)


def test_process_market_indicators_columnas():
    dates = [datetime.date(2023, 1, 1) + datetime.timedelta(days=i) for i in range(100)]
    df = pl.DataFrame({
        "Date": dates,
        "Close": np.linspace(100, 200, 100),
        "Ticker": ["TEST"] * 100
    })

    result = process_market_indicators(df, window_len=31)

    assert "Return" in result.columns
    assert "Rolling_Std" in result.columns
    assert "Is_Anomaly" in result.columns
    assert "Smoothed_Trend" in result.columns
    assert len(result) == 100


def test_calculate_ccl():
    # GGAL.BA=1000, GGAL=100 -> CCL = 1000*10/100 = 100
    # brecha vs tipo oficial (ARS=X=800): (100/800 - 1) * 100 = -87.5
    dt = datetime.date(2023, 1, 1)
    df = pl.DataFrame({
        "Date": [dt, dt, dt],
        "Ticker": ["GGAL.BA", "GGAL", "ARS=X"],
        "Close": [1000.0, 100.0, 800.0]
    })

    ccl_df = calculate_ccl_indicators(df)

    assert len(ccl_df) == 1
    assert ccl_df["CCL_Price"][0] == 100.0
    assert ccl_df["Brecha_Pct"][0] == -87.5
