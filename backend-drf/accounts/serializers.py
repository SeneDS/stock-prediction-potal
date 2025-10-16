# accounts/serializers.py
from django.contrib.auth.models import User, Group
from rest_framework import serializers


class UserSerializer(serializers.ModelSerializer):
    groups = serializers.SlugRelatedField(
        many=True, slug_field='name', queryset=Group.objects.all()
    )

    class Meta:
        model = User
        fields = ['id','username','email','first_name','last_name',
                  'is_staff','is_active','groups','is_superuser']
        read_only_fields = ('is_superuser', 'is_staff')  # empêche modif via API


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8, style={'input_type': 'password'})
    groups = serializers.SlugRelatedField(
        many=True, slug_field='name', queryset=Group.objects.all(), required=False
    )

    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'groups']

    def create(self, validated_data):
        groups = validated_data.pop('groups', [])
        user = User.objects.create_user(
            validated_data["username"],
            validated_data.get("email"),
            validated_data["password"]
        )

        request = self.context.get('request')
        if request and (request.user.is_staff or request.user.is_superuser):
            if groups:
                user.groups.set(groups)
        else:
            default_group, _ = Group.objects.get_or_create(name="user")
            user.groups.add(default_group)

        return user
