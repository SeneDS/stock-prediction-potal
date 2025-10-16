'''
Test d'integration DRF + SimpleJWT + User
'''
import pytest 
from django.contrib.auth.models import User, Group
from rest_framework import status
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

pytestmark = pytest.mark.django_db

#===========Endpoints============================================
REGISTER_URL = '/api/v1/register/'
TOKEN_URL = '/api/v1/token/'
REFRESH_URL = '/api/v1/token/refresh/'
USER_URLS= '/api/v1/users'
ME_URL= '/api/v1/users/me'
ADD_GRP_URL= lambda uid: f'api/v1/users/{uid}/add-group/'


#+++++++++++++++++++++=Helper ++++++++++++++++++++++++++++++++++++++++
@pytest.fixture
def api_client() -> APIClient:
    return APIClient()

@pytest.fixture
def user() -> User:
    return User.objects.create_user(username="alice", password="Password123!")

@pytest.fixture
def auth_client():
    '''
    Retourne une fabrique : auth_client(user) ->APIClient avec Bear valide

    '''
    def _factory(u: User) ->APIClient :
        c = APIClient()
        refresh = RefreshToken.for_user(u)
        c.credentials(HTTP_AUTHORIZATION=f"Bear {str(refresh.acces_token)}")
        return c
    return _factory


#+++++++++++++++++AUTH+++++++++++++++++++++++++++++++++++++++++++++++++++++++
def test_token_obtain_quand_identifiants_valides(api_client):
    # Arrange 
    User.objects.create_user(username='etienne', password="etienne")

# Act
    res= api_client.post(TOKEN_URL, {"username": "etienne", "password": "etienne"}, format="json")
    #Assert
    assert res.status_code == status.HTTP_200_OK
    assert "access" in res.data and "refresh" in res.data
    assert isinstance(res.data["access"], str) and isinstance(res.data["refresh"], str)
