# serializers/profile.py
from rest_framework import serializers
from account.models import CustomUser
from django.contrib.auth.password_validation import validate_password
from rest_framework_simplejwt.token_blacklist.models import OutstandingToken

class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = ['id', 'username', 'email', 'mobile_number']  # Include any other fields you want to expose

class UpdateProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = ['username', 'email', 'mobile_number']  # Include fields that can be updated

class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True, validators=[validate_password])



