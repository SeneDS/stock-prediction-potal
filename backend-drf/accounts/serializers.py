from django.contrib.auth.models import User
from rest_framework import serializers

class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only =True, min_length=8 ,style={'input_type': 'password'})
    class Meta:
        model = User
        fields = ['username', 'email', 'password']

    def create(self, validated_data):
        #User.objects.create_user() va automatiquement hachirer le mot de passe alors que
        #User.objects.create() va l'enregistrer en plaintext
    

        user = User.objects.create_user(
            validated_data ["username"],
            validated_data["email"],
            validated_data["password"])
        #ou bien
            #user = User.objects.create_user(**validated_data)
        return user