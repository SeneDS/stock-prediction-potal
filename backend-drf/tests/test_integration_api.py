# -*- coding: utf-8 -*-
"""
Tests d'intégration DRF + SimpleJWT + Users
"""

import pytest
from django.contrib.auth.models import User, Group
from rest_framework.test import APIClient
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken

import pandas as pd
import numpy as np
from datetime import datetime, timedelta

pytestmark = pytest.mark.django_db

# ==== Endpoints ===============================================================
REGISTER_URL = "/api/v1/register/"
TOKEN_URL    = "/api/v1/token/"
REFRESH_URL  = "/api/v1/token/refresh/"
USERS_URL    = "/api/v1/users/"
ME_URL       = "/api/v1/users/me/"
ADD_GRP_URL  = lambda uid: f"/api/v1/users/{uid}/add-group/"
RM_GRP_URL   = lambda uid: f"/api/v1/users/{uid}/remove-group/"
PREDICT_URL  = "/api/v1/ml/predict/"


# ==== Helpers / Fixtures ======================================================

@pytest.fixture
def api_client() -> APIClient:
    return APIClient()

@pytest.fixture
def user() -> User:
    return User.objects.create_user(username="test", password="Password123!")

@pytest.fixture
def admin_user() -> User:
    u = User.objects.create_user(username="admin", password="Password123!")
    u.is_staff = True
    u.is_superuser = True
    u.save()
    return u

@pytest.fixture
def auth_client():
    """
    Retourne une fabrique: auth_client(user) -> APIClient avec Bearer valide.
    """
    def _factory(u: User) -> APIClient:
        c = APIClient()
        refresh = RefreshToken.for_user(u)
        c.credentials(HTTP_AUTHORIZATION=f"Bearer {str(refresh.access_token)}")
        return c
    return _factory


# ==== AUTH ====================================================================

def test_token_obtain_reussit_quand_identifiants_valides(api_client):
    # Arrange
    User.objects.create_user(username="etienne", password="etienne")
    # Act
    res = api_client.post(TOKEN_URL, {"username": "etienne", "password": "etienne"}, format="json")
    # Assert
    assert res.status_code == status.HTTP_200_OK
    assert "access" in res.data and "refresh" in res.data
    assert isinstance(res.data["access"], str) and isinstance(res.data["refresh"], str)

def test_token_obtain_echoue_quand_mauvais_password(api_client):
    # Arrange
    User.objects.create_user(username="etienne", password="etienne")
    # Act
    res = api_client.post(TOKEN_URL, {"username": "etienne", "password": "wrong"}, format="json")
    # Assert
    assert res.status_code == status.HTTP_401_UNAUTHORIZED

def test_token_refresh_retourne_nouvel_access(api_client):
    # Arrange
    User.objects.create_user(username="bob", password="Password123!")
    pair = api_client.post(TOKEN_URL, {"username": "bob", "password": "Password123!"}, format="json").data
    refresh = pair["refresh"]
    # Act
    res = api_client.post(REFRESH_URL, {"refresh": refresh}, format="json")
    # Assert
    assert res.status_code == status.HTTP_200_OK
    assert "access" in res.data

def test_token_refresh_echoue_quand_refresh_invalide(api_client):
    res = api_client.post(REFRESH_URL, {"refresh": "not-a-valid-token"}, format="json")
    assert res.status_code == status.HTTP_401_UNAUTHORIZED


# ==== USERS: /users/me, /users/ (admin), groupes ==============================

def test_users_me_401_quand_non_authentifie(api_client):
    res = api_client.get(ME_URL)
    assert res.status_code == status.HTTP_401_UNAUTHORIZED

def test_users_me_ok_quand_authentifie(auth_client, user):
    c = auth_client(user)
    res = c.get(ME_URL)
    assert res.status_code == status.HTTP_200_OK
    assert res.data["username"] == user.username

def test_users_list_403_quand_non_admin(auth_client, user):
    c = auth_client(user)
    res = c.get(USERS_URL)
    assert res.status_code == status.HTTP_403_FORBIDDEN

def test_users_list_200_quand_admin(auth_client, admin_user):
    c = auth_client(admin_user)
    res = c.get(USERS_URL)
    assert res.status_code == status.HTTP_200_OK
    assert isinstance(res.data, list)

def test_register_public_assigne_groupe_user_par_defaut(api_client):
    # Arrange
    Group.objects.get_or_create(name="user")
    payload = {"username": "newbie", "email": "n@n.com", "password": "Password123!"}
    # Act
    res = api_client.post(REGISTER_URL, payload, format="json")
    # Assert
    assert res.status_code == status.HTTP_201_CREATED
    created = User.objects.get(username="newbie")
    assert created.groups.filter(name="user").exists()

def test_admin_register_peut_assigner_groupes(auth_client, admin_user):
    # Arrange
    Group.objects.get_or_create(name="staff")
    c = auth_client(admin_user)
    payload = {"username": "sam", "email": "s@s.com", "password": "Password123!", "groups": ["staff"]}
    # Act
    res = c.post(REGISTER_URL, payload, format="json")
    # Assert
    assert res.status_code == status.HTTP_201_CREATED # in (status.HTTP_201_CREATED, status.HTTP_200_OK)
    created = User.objects.get(username="sam")
    assert created.groups.filter(name="staff").exists()

def test_admin_peut_add_et_remove_group(auth_client, admin_user):
    # Arrange
    Group.objects.get_or_create(name="analyst")
    target = User.objects.create_user(username="joe", password="Password123!")
    c = auth_client(admin_user)

    # Act: add group
    res_add = c.post(ADD_GRP_URL(target.id), {"group": "analyst"}, format="json")
    # Assert add
    assert res_add.status_code == status.HTTP_200_OK
    assert User.objects.get(id=target.id).groups.filter(name="analyst").exists()

    # Act: remove group
    res_rm = c.post(RM_GRP_URL(target.id), {"group": "analyst"}, format="json")
    # Assert remove
    assert res_rm.status_code == status.HTTP_200_OK
    assert not User.objects.get(id=target.id).groups.filter(name="analyst").exists()


# ==== ML PREDICT: sans réseau (mock yfinance & keras) ========================
































'''
@pytest.fixture
def fake_df():
    # DataFrame simple : 300 jours, 'Date' & 'Close'
    dates = pd.date_range(end=datetime.today(), periods=300, freq="D")
    close = np.linspace(100, 150, 300) + np.random.normal(scale=1.0, size=300)
    return pd.DataFrame({"Date": dates, "Close": close})

    
class _FakeModel:
    def predict(self, x, verbose=0):
        # Retourne un vecteur de 1 colonne même shape que y (zeros)
        n = x.shape[0]
        return np.zeros((n, 1), dtype=float)

def test_predict_200_avec_mocks(auth_client, user, monkeypatch, fake_df):
    """
    Mock yfinance.download -> fake_df
    Mock keras.load_model   -> _FakeModel
    """
    c = auth_client(user)

    # Monkeypatch yfinance
    import types
    import builtins
    def fake_download(ticker, start=None, end=None, auto_adjust=False, progress=False):
        # Simule la signature; renvoie un df style yfinance (index ou avec 'Date')
        df = fake_df.copy()
        return df.set_index("Date")  # certains codes reset_index ensuite
    import yfinance as yf
    monkeypatch.setattr(yf, "download", fake_download, raising=True)

    # Monkeypatch keras.load_model
    from keras.models import load_model

    monkeypatch.setattr(load_model, "load_model", lambda *a, **k: _FakeModel(), raising=True)
    monkeypatch.setattr(views, "load_model", lambda *a, **k: FakeModel(), raising=True)
    # Act
    res = c.post(PREDICT_URL, {"ticker": "AAPL"}, format="json")

    # Assert
    assert res.status_code == status.HTTP_200_OK
    body = res.data
    assert "series" in body and "prediction" in body
    assert isinstance(body["series"]["dates"], list)
    assert isinstance(body["series"]["close"], list)
    assert isinstance(body["prediction"]["y_pred"], list)
    # métriques présentes (ou None selon ton code)
    assert "mse" in body and "rmse" in body and "r2" in body

def test_predict_400_quand_ticker_introuvable(auth_client, user, monkeypatch):
    c = auth_client(user)

    # yfinance renvoie un df vide
    import yfinance as yf
    def empty_download(*a, **k):
        return pd.DataFrame()
    monkeypatch.setattr(yf, "download", empty_download, raising=True)

    res = c.post(PREDICT_URL, {"ticker": "INVALID"}, format="json")
    assert res.status_code == status.HTTP_400_BAD_REQUEST
    assert "error" in res.data
'''


