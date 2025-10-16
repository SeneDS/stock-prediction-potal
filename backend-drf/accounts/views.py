# accounts/views.py
from rest_framework import viewsets,mixins, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.contrib.auth.models import User, Group

from .serializers import RegisterSerializer, UserSerializer



from rest_framework import generics
from rest_framework.permissions import AllowAny

class UserViewSet(viewsets.ModelViewSet):
    """
    /api/v1/users/                (admin) list, create
    /api/v1/users/{id}/           (admin) retrieve, update, delete
    /api/v1/users/me/             (auth)  profil du user courant
    /api/v1/users/{id}/add-group/ (admin) ajoute un groupe
    /api/v1/users/{id}/remove-group/ (admin) retire un groupe
    """
    queryset = User.objects.all().order_by("id")
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAdminUser]  # par défaut : admin/staff

    @action(detail=False, methods=["get"], permission_classes=[permissions.IsAuthenticated])
    def me(self, request):
        """Profil de l'utilisateur courant."""
        ser = self.get_serializer(request.user)
        return Response(ser.data, status=200)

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

        # si on ajoute 'staff', active is_staff
        if name == "staff" and not user.is_staff:
            user.is_staff = True
            user.save()

        return Response(UserSerializer(user).data, status=200)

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

        # si on retire 'staff' et qu'il n'est plus dans ce groupe, désactive is_staff
        if name == "staff" and user.is_staff and not user.groups.filter(name="staff").exists():
            user.is_staff = False
            user.save()

        return Response(UserSerializer(user).data, status=200)

'''

Vue que les DefaultRouter n’acceptent que des ViewSet (ou GenericViewSet + mixins). 
j'ai remplacé le generic view GenericViewSet + mixins. 
Je ne l'ai pas transformé en model viewset parce que ce dernier xpose list/retrieve/update/destroy en plus de create. 
Or Pour cet endpoint d’inscription publique, je ne veux que create (POST) et rien d’autre accessible à tout le monde.
De plus j'utilise un serializer différent pour créer (hash du mot de passe, groupes par défaut) vs afficher/modifier un user (champs read-only, pas de mot de passe). Mélanger ça dans un seul ViewSet peut compliquer la logique de permissions & serializers.
'''
class RegisterViewSet(mixins.CreateModelMixin, viewsets.GenericViewSet):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]
