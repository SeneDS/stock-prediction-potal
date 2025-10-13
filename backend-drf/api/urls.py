from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from accounts import views as UserViews  # adapte si besoin
from .views import StockPredictionAPIView

router = DefaultRouter()
router.register(r'users', UserViews.UserViewSet, basename='user')

urlpatterns = [
    #register
    path("register/", UserViews.RegisterView.as_view(), name="register"),
    #Prediction
    path("predict/", StockPredictionAPIView.as_view(), name ='stock_prediction'),

#Token
    path("token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("", include(router.urls)),
]
