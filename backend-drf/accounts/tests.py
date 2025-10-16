from django.test import TestCase

# Create your tests here.
# tests/test_auth_and_todos.py
# -*- coding: utf-8 -*-
"""
Tests d'intégration Django REST Framework + SimpleJWT
-----------------------------------------------------
Objectifs :
- Vérifier l'authentification JWT (obtain pair, refresh, accès protégé).
- Vérifier la sécurité et le comportement de l'API 
- Structure AAA (Arrange–Act–Assert).

Conventions :
- Nommage : test_<comportement>_<condition>_<resultat_attendu>
- Chaque test est indépendant (données créées dans le test).
"""

import time
from datetime import timedelta
from typing import Tuple

import pytest
from rest_framework import status
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

# Tous les tests utilisent la base de données
pytestmark = pytest.mark.django_db

# === Endpoints (adapte si besoin à ton routeur/urls) ==========================
REGISTER_URL = "/api/v1/register/"
TOKEN_URL    = "/api/v1/token/"
REFRESH_URL  = "/api/v1/token/refresh/"
PREDICT_URL  = "/api/v1/ml/predict/"
USERS_URL    = "/api/v1/users/"


# === Helpers =================================================================
from django.contrib.auth.models import User

def _auth_client(user: User) -> APIClient:
    client = APIClient()
    refresh = RefreshToken.for_user(user)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {str(refresh.access_token)}")
    return client



# Test de l'utilisateur connecté 

def test_users_me_returns_current_user():
    u = User.objects.create_user(username="etienne", password="etienne")
    c = _auth_client(u)
    res = c.get("/api/v1/users/me/")
    assert res.status_code == 200
    assert res.data["username"] == "etienne"


# === Fixtures =================================================================

@pytest.fixture
def api_client() -> APIClient:
    return APIClient()

# === TESTS AUTH ===============================================================

def test_acces_liste_Users_retourne_401_quand_non_authentifie(api_client):
    # Arrange — aucun token
    # Act
    res = api_client.get(USERS_URL)
    # Assert
    assert res.status_code == status.HTTP_401_UNAUTHORIZED

def test_users_list_forbidden_pour_non_admin():
    u = User.objects.create_user(username="bob", password="Password123!")
    c = _auth_client(u)
    res = c.get("/api/v1/users/")
    assert res.status_code  == 403





# Test token

def test_obtention_token_pair_reussit_quand_identifiants_valides():
     # Arrange
    u = User.objects.create_user(username="etienne", password="etienne")
    c = _auth_client(u)
    username = "etienne"
    password = "etienne"
     # Act
    res = c.post(TOKEN_URL, {"username": username, "password": password},
        format="json" )
    # Assert
    assert res.status_code == status.HTTP_200_OK
    assert "access" in res.data and "refresh" in res.data
    assert isinstance(res.data["access"], str) and isinstance(res.data["refresh"], str)


def test_obtention_token_pair_echoue_quand_identifiants_valides():
     # Arrange
    User.objects.create_user(username="etienne", password="etienne")
    client = APIClient()
     # Act
    res = client.post(TOKEN_URL, {"username": "etienne", "password": "wrong"}, format="json")
    # Assert
    assert res.status_code == status.HTTP_401_UNAUTHORIZED



def test_refresh_retourne_nouveau_access_quand_refresh_valide():
    # Arrange
    username = "etienne"
    password = "etienne"
    User.objects.create_user(username=username, password=password)

    client = APIClient()  # client neutre (pas de Bearer)
    # Obtenir le couple (access, refresh)
    pair_resp = client.post(TOKEN_URL, {"username": username, "password": password}, format="json")
    assert pair_resp.status_code == status.HTTP_200_OK
    refresh_token = pair_resp.data["refresh"]

    # Act : rafraîchir l'access
    res = client.post(REFRESH_URL, {"refresh": refresh_token}, format="json")

    # Assert
    assert res.status_code == status.HTTP_200_OK
    assert "access" in res.data


def test_refresh_echoue_quand_refresh_invalide():
    client = APIClient()
    res = client.post(REFRESH_URL, {"refresh": "not-a-valid-refresh"}, format="json")
    assert res.status_code == status.HTTP_401_UNAUTHORIZED
