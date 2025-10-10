from django.contrib.auth.models import User, Group
from rest_framework import serializers


#################################################
class UserSerializer(serializers.ModelSerializer):
    groups = serializers.SlugRelatedField(
        many=True, slug_field='name', queryset=Group.objects.all()
    )

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'is_staff', 'is_active', 'groups', 'is_superuser']
        read_only_fields = ('is_superuser', 'is_staff')  #pour  éviter qu’un non-admin modifie ça via API
########################################


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only =True, min_length=8 ,style={'input_type': 'password'})
    # Permettre de passer des groupes par noms, mais optionnel
    groups = serializers.SlugRelatedField(
    many=True, slug_field='name', queryset=Group.objects.all(), required=False
    )
    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'groups']

    def create(self, validated_data):
        #User.objects.create_user() va automatiquement hachirer le mot de passe alors que
        #User.objects.create() va l'enregistrer en plaintext
    
        groups = validated_data.pop('groups', [])
        user = User.objects.create_user(
            validated_data ["username"],
            validated_data["email"],
            validated_data["password"])
        #ou bien
            #user = User.objects.create_user(**validated_data)

        request = self.context.get('request', None)
        if request and (request.user.is_staff or request.user.is_superuser):
            # Admin/staff : on respecte ce qui a été fourni
            if groups:
                user.groups.set(groups)
        else:
            # Public : rôle par défaut = "user"
            default_group, _ = Group.objects.get_or_create(name="user")
            user.groups.add(default_group)
        return user