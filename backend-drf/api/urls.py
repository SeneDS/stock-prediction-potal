from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from accounts import views as UserViews  # adapte si besoin

router = DefaultRouter()
router.register(r'users', UserViews.UserViewSet, basename='user')

urlpatterns = [
    path("register/", UserViews.RegisterView.as_view(), name="register"),
    path("token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("", include(router.urls)),
]
