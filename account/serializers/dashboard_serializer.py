# account/serializers.py

from rest_framework import serializers
from account.models import Request

class RequestSerializer(serializers.ModelSerializer):
    class Meta:
        model = Request
        fields = ['id', 'title', 'description', 'created_at', 'updated_at', 'is_active']