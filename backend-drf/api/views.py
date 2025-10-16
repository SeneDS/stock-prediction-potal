from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response

import yfinance as yf
import pandas as pd
import numpy as np
import math
from datetime import datetime

from sklearn.preprocessing import MinMaxScaler
from sklearn.metrics import mean_squared_error, r2_score
from keras.models import load_model

from .serializers import StockPredictionSerializer


def _json_safe_list(seq):
    """Remplace NaN/Inf par None pour JSON strict."""
    out = []
    for x in seq:
        if x is None:
            out.append(None); continue
        try:
            xf = float(x)
        except Exception:
            out.append(None); continue
        if math.isnan(xf) or math.isinf(xf):
            out.append(None)
        else:
            out.append(xf)
    return out


def _series_from_ticker(ticker: str):
    """Télécharge les données et construit les séries pour Plotly."""
    now = datetime.now()
    start = datetime(now.year - 10, now.month, now.day)
    df = yf.download(ticker, start=start, end=now, auto_adjust=False, progress=False)
    if df is None or df.empty:
        return None

    df = df.reset_index()

    # Récupérer Close en Series de façon robuste (yfinance peut renvoyer un DF)
    close_series = df["Close"]
    if isinstance(close_series, pd.DataFrame):
        close_series = close_series.iloc[:, 0]
    close_series = close_series.astype(float)

    ma100 = close_series.rolling(100).mean()
    ma200 = close_series.rolling(200).mean()

    series = {
        "dates": pd.to_datetime(df["Date"]).dt.strftime("%Y-%m-%d").tolist(),
        "close": _json_safe_list(close_series.tolist()),
        "ma100": _json_safe_list(ma100.tolist()),
        "ma200": _json_safe_list(ma200.tolist()),
    }
    return series, close_series


class MLViewSet(viewsets.ViewSet):
    """
    ViewSet sans modèle : expose deux actions POST
    - /ml/explore/
    - /ml/predict/
    """
    permission_classes = [permissions.IsAuthenticated]

    @action(detail=False, methods=["post"])
    def explore(self, request):
        s = StockPredictionSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        ticker = s.validated_data["ticker"]

        res = _series_from_ticker(ticker)
        if not res:
            return Response(
                {"error": f"No data found for the given ticker: {ticker}"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        series, _ = res
        return Response({"status": "success", "series": series}, status=200)

    @action(detail=False, methods=["post"])
    def predict(self, request):
        s = StockPredictionSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        ticker = s.validated_data["ticker"]

        res = _series_from_ticker(ticker)
        if not res:
            return Response(
                {"error": f"No data found for the given ticker: {ticker}"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        series, close_series = res

        # ---- Split train/test
        close = close_series.reset_index(drop=True)
        split_idx = int(len(close) * 0.7)
        df_training = pd.DataFrame(close[:split_idx])
        df_testing  = pd.DataFrame(close[split_idx:])

        # ---- Scaling [0,1]
        scaler = MinMaxScaler(feature_range=(0, 1))
        past_100_days = df_training.tail(100)
        final_df = pd.concat([past_100_days, df_testing], ignore_index=True)
        input_data = scaler.fit_transform(final_df.values.reshape(-1, 1))

        # ---- Fenêtres de 100 pas
        x_test, y_test = [], []
        for i in range(100, input_data.shape[0]):
            x_test.append(input_data[i - 100 : i])
            y_test.append(input_data[i, 0])
        x_test, y_test = np.array(x_test), np.array(y_test)

        # ---- Charger le modèle et prédire
        model = load_model("stock_prediction_model.keras")  # adapte le chemin si besoin
        y_pred_scaled = model.predict(x_test, verbose=0)

        # ---- Inverse scaling
        y_pred = scaler.inverse_transform(y_pred_scaled.reshape(1, -1)).flatten()
        y_true = scaler.inverse_transform(y_test.reshape(1, -1)).flatten()

        # ---- Données pour Plotly
        prediction = {
            "days": list(range(len(y_true))),
            "y_test": _json_safe_list(y_true.tolist()),
            "y_pred": _json_safe_list(y_pred.tolist()),
        }

        # ---- Métriques (sur valeurs finies)
        yt = np.array([v for v in y_true if np.isfinite(v)])
        yp = np.array([v for v in y_pred if np.isfinite(v)])
        # recoupe pour garder la même longueur si filtrage
        n = min(len(yt), len(yp))
        if n > 1:
            mse = float(mean_squared_error(yt[:n], yp[:n]))
            rmse = float(np.sqrt(mse))
            r2 = float(r2_score(yt[:n], yp[:n])) if len(set(yt[:n])) > 1 else None
        else:
            mse = rmse = r2 = None

        return Response(
            {
                "status": "success",
                "series": series,
                "prediction": prediction,
                "mse": mse,
                "rmse": rmse,
                "r2": r2,
            },
            status=200,
        )
