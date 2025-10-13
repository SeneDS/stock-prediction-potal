
from rest_framework.views import APIView
from .serializers import StockPredictionSerializer
from rest_framework import status
from rest_framework.response import Response
import os
from django.conf import settings
from .utils import save_plot

#DATA
import pandas as pd
import yfinance as yf
import matplotlib.pyplot as plt
import numpy as np
from datetime import datetime

from sklearn.preprocessing import MinMaxScaler
from sklearn.metrics import mean_squared_error
from sklearn.metrics import root_mean_squared_error
from sklearn.metrics import r2_score
from keras.models import load_model
#import tensorflow as tf
#from keras.models import Sequential
#from keras.layers import LSTM, Dense, Input

# Create your views here.
class StockPredictionAPIView(APIView):
    def post(self, request):
        serializer = StockPredictionSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        ticker = serializer.validated_data['ticker']

        # Fetch the data from yfinance 
        now = datetime.now()
        start = datetime(now.year - 10, now.month, now.day)
        end = now

        df = yf.download(ticker, start=start, end=end, auto_adjust=False, progress=False)

        if df is None or df.empty:
            return Response(
                {'error': f'No data found for the given ticker: {ticker}'},
                status=status.HTTP_400_BAD_REQUEST  # 400 = invalid input
            )

        # ... traitement/prédiction ici ...
        
        df = df.reset_index()
        print(df)
#############################################################################################################
        #Generate basic plot
        plt.switch_backend('AGG')
        plt.figure(figsize=(12, 5))
        plt.plot(df.Close, label='Closing Price')
        plt.title(f"Closing Price of {ticker}")
        plt.xlabel("Days")
        plt.ylabel("Close Price")
        plt.legend()
        #Save the plot to a file
        plot_img_path=f'{ticker}_plot.png'

        plot_img = save_plot(plot_img_path)
       

        #100 Days moving average
        ma_100 = df.Close.rolling(100).mean()
        plt.switch_backend('AGG')
        plt.figure(figsize=(12, 5))
        plt.plot(df.Close, label='Closing Price')
        plt.plot(ma_100, 'r', label= '100 DMA')
        plt.title(f"100 Days Moving Average of {ticker}")
        plt.xlabel("Days")
        plt.ylabel("Close Price")
        plt.legend()

        plot_img_path=f'{ticker}_100_dma.png'
        plot_100_dma = save_plot(plot_img_path)


        #200 Days moving average
        ma_100 = df.Close.rolling(100).mean()
        ma_200 = df.Close.rolling(200).mean()
        plt.switch_backend('AGG')
        plt.figure(figsize=(12, 5))
        plt.plot(df.Close, label='Closing Price')
        plt.plot(ma_100, 'r', label= '100 DMA')
        plt.plot(ma_100, 'g', label= '200 DMA')
        plt.title(f"200 Days Moving Average of {ticker}")
        plt.xlabel("Days")
        plt.ylabel("Close Price")
        plt.legend()

        plot_img_path=f'{ticker}_200_dma.png'
        plot_200_dma = save_plot(plot_img_path)
###############################################################################################################


        #splining data into training & testing datasets 
        df_training=pd.DataFrame(df.Close[0: int(len(df)*0.7)])
        df_testing =pd.DataFrame(df.Close[int(len(df)*0.7) :int(len(df))])
        
        #scaling down the data between 0 & 1 (parce que le modele comprend que les valeurs situées entre 0 et 1)
        scaler = MinMaxScaler(feature_range=(0, 1))

        # Load ML model 

        model =load_model('stock_prediction_model.keras')
        #preparing test data
        past_100_days = df_training.tail(100)
        final_df= pd.concat([past_100_days, df_testing], ignore_index=True)
        input_data= scaler.fit_transform(final_df)

        x_test =[]
        y_test =[]
        for i in range(100, input_data.shape[0]):
            x_test.append(input_data[i -100 : i])
            y_test.append(input_data[i, 0])
        x_test, y_test = np.array(x_test) , np.array(y_test)

        # Making Prediction original price 
        y_predicted= model.predict(x_test)

        #Revert the scaled prices to 
        y_predicted = scaler.inverse_transform(y_predicted.reshape(1,-1)).flatten()
        y_test= scaler.inverse_transform(y_test.reshape(1, -1)).flatten()

        # Plot the final predictions

        plt.switch_backend('AGG')
        plt.Figure(figsize=(12, 6))
        plt.plot(y_test, 'b', label = 'Original price')
        plt.plot(y_predicted, 'r', label= 'Predicted price')
        plt.title(f'Final Prediction for {ticker}')
        plt.xlabel('Days')
        plt.ylabel('Price')
        plt.legend() 
        plot_img_path=f'{ticker}_final_prediction.png'
        plot_prediction = save_plot(plot_img_path)

        # Model Evaluation

        #Mean Squared Error (MSE)
        mse = mean_squared_error(y_test, y_predicted)
        print(f'MSE : {mse}')

        #Root Mean Squared Error  (RMSE)
        rmse= root_mean_squared_error(y_test, y_predicted)
        print(f'RMSE : {rmse}')

        # R-Squared
        r2 = r2_score (y_test, y_predicted)
        print(f'R-Squared : {r2}')

        return Response({
            'status': 'success',
            'plot_img':plot_img,
            'plot_100_dma': plot_100_dma,
            'plot_200_dma': plot_200_dma,
            'plot_prediction': plot_prediction,
            'mse': mse,
            'rmse': rmse,
            'r2': r2,
            }, status=status.HTTP_200_OK)