from django.shortcuts import render
from .serializers import RegisterSerializer, UserSerializer
from rest_framework import generics, viewsets, permissions
from django.contrib.auth.models import User
from rest_framework.permissions import AllowAny
from rest_framework.decorators import action



class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAdminUser]  # seuls les admins/staff peuvent manipuler les users

    @action(methods=['post'], detail=True, url_path='add-group')
    def add_group(self, request, pk=None):
        user = self.get_object()
        name = request.data.get('group')
        if not name:
            return Response({"detail": "Paramètre 'group' manquant."}, status=400)
        try:
            group = Group.objects.get(name=name)
        except Group.DoesNotExist:
            return Response({"detail": f"Groupe '{name}' introuvable."}, status=404)
        user.groups.add(group)
        return Response(UserSerializer(user).data)

    @action(methods=['post'], detail=True, url_path='remove-group')
    def remove_group(self, request, pk=None):
        user = self.get_object()
        name = request.data.get('group')
        if not name:
            return Response({"detail": "Paramètre 'group' manquant."}, status=400)
        try:
            group = Group.objects.get(name=name)
        except Group.DoesNotExist:
            return Response({"detail": f"Groupe '{name}' introuvable."}, status=404)
        user.groups.remove(group)
        
        #désactiver is_staff si on retire 'staff' et qu’il ne reste plus de rôle donnant staff
        if name == "staff" and user.is_staff and not user.groups.filter(name="staff").exists():
            user.is_staff = False
            user.save()
        return Response(UserSerializer(user).data)
    
    

# Create your views here.

class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]