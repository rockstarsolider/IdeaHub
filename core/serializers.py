from rest_framework import serializers
from .models import User

class PhoneRequestSerializer(serializers.Serializer):
    phone_number = serializers.CharField()

class OTPVerifySerializer(serializers.Serializer):
    phone_number = serializers.CharField(required=False)
    email = serializers.EmailField(required=False)
    code = serializers.CharField()

class EmailRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()