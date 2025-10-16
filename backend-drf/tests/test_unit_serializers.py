# -*- coding: utf-8 -*-
import pytest
from django.contrib.auth.models import User, Group
from rest_framework.test import APIRequestFactory
from accounts.serializers import RegisterSerializer, UserSerializer

pytestmark = pytest.mark.django_db


def test_register_public_assigne_user_group_par_defaut():
    # Arrange
    Group.objects.get_or_create(name="user")
    factory = APIRequestFactory()
    request = factory.post("/api/v1/register/", {})
    # user anonyme (public)
    request.user = type("Anon", (), {"is_staff": False, "is_superuser": False})()

    data = {"username": "newbie", "email": "n@n.com", "password": "Password123!"}
    ser = RegisterSerializer(data=data, context={"request": request})
    assert ser.is_valid(), ser.errors

    # Act
    user = ser.save()

    # Assert
    assert isinstance(user, User)
    assert user.check_password("Password123!")  # hashé, pas en clair
    assert user.groups.filter(name="user").exists()










def test_register_admin_peut_assigner_groupes_slug():
    # Arrange
    g_staff, _ = Group.objects.get_or_create(name="staff")
    admin = User.objects.create_user("root", password="x")
    admin.is_staff = True
    admin.is_superuser = True
    admin.save()
    factory = APIRequestFactory()
    request = factory.post("/api/v1/register/", {})
    request.user = admin  # contexte admin

    data = {
        "username": "sam",
        "email": "s@s.com",
        "password": "Password123!",
        "groups": ["staff"],  # SlugRelatedField
    }
    ser = RegisterSerializer(data=data, context={"request": request})
    assert ser.is_valid(), ser.errors

    # Act
    user = ser.save()

    # Assert
    assert user.groups.filter(name="staff").exists()
    assert user.check_password("Password123!")






def test_user_serializer_expose_groupes_par_nom():
    # Arrange
    g_user, _ = Group.objects.get_or_create(name="user")
    u = User.objects.create_user("alice", password="x")
    u.groups.add(g_user)

    # Act
    data = UserSerializer(u).data

    # Assert
    assert data["username"] == "alice"
    assert data["groups"] == ["user"]
    # champs en lecture seule (selon ta Meta)
    assert "is_superuser" in data
