from django.urls import path, include
from rest_framework.routers import DefaultRouter
#from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
#from accounts import views 

from .views import MLViewSet

router = DefaultRouter()
#router.register(r'users', views.UserViewSet, basename='user')
router.register(r"ml", MLViewSet, basename="ml")


urlpatterns = [
    path("", include(router.urls)),
]