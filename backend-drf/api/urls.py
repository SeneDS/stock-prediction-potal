from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from accounts import views 

from .views import MLViewSet

router = DefaultRouter()
router.register(r'users', views.UserViewSet, basename='user')
router.register(r"ml", MLViewSet, basename="ml")

urlpatterns = [
    #register
   path("register/", views.RegisterView.as_view(), name="register"),

#Token
    path("token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("", include(router.urls)),
]


#POST /api/v1/ml/explore/

#POST /api/v1/ml/predict/