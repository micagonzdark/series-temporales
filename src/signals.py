"""
signals.py - aca vive todo lo relacionado a procesamiento de señales.

aplica un filtro savitzky-golay para suavizar la serie de precios
y calcula la relacion señal/ruido (SNR) para saber cuanto "ruido"
tiene cada activo en comparacion a su tendencia de fondo.
"""

import numpy as np
from scipy.signal import savgol_filter


def apply_savgol(series: np.ndarray, window_length: int = 31, polyorder: int = 3) -> np.ndarray:
    """
    aplica el filtro savitzky-golay a una serie de tiempo.

    el filtro ajusta polinomios locales a ventanas de la señal,
    que es una forma de suavizar sin perder tanto la forma de los picos
    como lo hace un promedio movil simple.

    devuelve la señal suavizada (la "tendencia de fondo").
    """
    if len(series) < window_length:
        return series.copy()
    return savgol_filter(series, window_length=window_length, polyorder=polyorder)


def calculate_snr(series: np.ndarray, window_length: int = 31, polyorder: int = 3) -> float:
    """
    calcula el SNR (Signal-to-Noise Ratio) de una serie de precios.

    idea basica:
        señal = tendencia suavizada con savitzky-golay
        ruido = precio original - señal
        SNR   = std(señal) / std(ruido)

    un SNR alto significa que la serie se mueve con tendencia clara.
    un SNR bajo significa que hay mucho ruido (volatilidad sin direccion).
    """
    if len(series) < window_length:
        return np.nan

    signal = apply_savgol(series, window_length, polyorder)
    noise = series - signal

    std_signal = np.std(signal)
    std_noise = np.std(noise)

    if std_noise == 0:
        return np.inf

    return float(std_signal / std_noise)
