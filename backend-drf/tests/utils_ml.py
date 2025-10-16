# api/utils_ml.py
import numpy as np
import pandas as pd
from sklearn.preprocessing import MinMaxScaler
from sklearn.metrics import mean_squared_error, r2_score

def make_series(df: pd.DataFrame):
    """
    df doit avoir 'Date' (datetime) et 'Close' (float).
    Retourne dict: {dates, close, ma100, ma200}
    """
    if "Date" not in df or "Close" not in df:
        raise ValueError("DataFrame must contain 'Date' and 'Close' columns")

    dates = pd.to_datetime(df["Date"]).dt.strftime("%Y-%m-%d").tolist()
    close = df["Close"].astype(float)
    ma100 = close.rolling(100).mean().tolist()
    ma200 = close.rolling(200).mean().tolist()
    return {
        "dates": dates,
        "close": close.tolist(),
        "ma100": ma100,
        "ma200": ma200,
    }

def split_scale_close(df: pd.DataFrame, train_ratio=0.7, window=100):
    """
    Prépare x_test, y_test sur la série Close uniquement.
    Retourne (x_test, y_test, scaler), où:
      - x_test shape: (n_samples, window, 1)
      - y_test shape: (n_samples,)
    """
    close = df["Close"].astype(float).to_frame()
    split = int(len(close) * train_ratio)
    train = close.iloc[:split]
    test  = close.iloc[split:]

    scaler = MinMaxScaler(feature_range=(0, 1))
    # On fit sur train + début de test (past window), mais ici on reste simple
    past = train.tail(window)
    final = pd.concat([past, test], ignore_index=True)
    input_data = scaler.fit_transform(final)

    x_test, y_test = [], []
    for i in range(window, input_data.shape[0]):
        x_test.append(input_data[i - window: i])
        y_test.append(input_data[i, 0])

    x_test = np.array(x_test)
    y_test = np.array(y_test)
    # reshape (samples, window, features=1)
    if x_test.ndim == 2:
        x_test = x_test.reshape(x_test.shape[0], x_test.shape[1], 1)
    return x_test, y_test, scaler

def eval_metrics(y_true: np.ndarray, y_pred: np.ndarray):
    """
    Calcule MSE, RMSE, R2. Retourne un dict.
    """
    mse = float(mean_squared_error(y_true, y_pred))
    rmse = float(mse ** 0.5)
    r2 = float(r2_score(y_true, y_pred))
    return {"mse": mse, "rmse": rmse, "r2": r2}
