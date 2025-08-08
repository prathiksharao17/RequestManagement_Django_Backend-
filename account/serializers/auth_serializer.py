from rest_framework import serializers
from ..models import CustomUser
from django.contrib.auth.password_validation import validate_password
from django.core.mail import send_mail
import random
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True, validators=[validate_password])
    confirm_password = serializers.CharField(write_only=True, required=True)

    class Meta:
        model = CustomUser
        fields = ('username', 'email', 'password', 'confirm_password', 'mobile_number')

    def validate(self, attrs):
        if attrs['password'] != attrs['confirm_password']:
            raise serializers.ValidationError({"password": "Passwords do not match."})
        return attrs

    def create(self, validated_data):
        validated_data.pop('confirm_password')
        user = CustomUser.objects.create_user(**validated_data)
        # Generate a 6-digit OTP
        otp = f"{random.randint(100000, 999999)}"
        user.set_otp(otp)
        # Send OTP to user's email
        send_mail(
            subject="Your OTP Code",
            message=f"Your OTP code is: {otp}",
            from_email=None,  # Uses DEFAULT_FROM_EMAIL from settings.py
            recipient_list=[user.email],
            fail_silently=False,
        )
        return user



class OTPVerifySerializer(serializers.Serializer):
    email = serializers.EmailField()
    otp = serializers.CharField(max_length=6)

    def validate(self, attrs):
        email = attrs.get('email')
        otp = attrs.get('otp')
        try:
            user = CustomUser.objects.get(email=email)
        except CustomUser.DoesNotExist:
            raise serializers.ValidationError("User not found.")
        if user.verify_otp(otp):
            return attrs
        raise serializers.ValidationError("Invalid or expired OTP.")

class LoginSerializer(serializers.Serializer):
    identifier = serializers.CharField(required=True)  # This will accept both username and email
    password = serializers.CharField(required=True)

    def validate(self, attrs):
        identifier = attrs.get("identifier")  # Get the identifier (username or email)
        password = attrs.get("password")  # Get the password
        
        # Fetch user by email or username
        user = None
        if '@' in identifier:  # Assuming it's an email
            user = CustomUser.objects.filter(email=identifier).first()
        else:  # Otherwise, treat it as a username
            user = CustomUser.objects.filter(username=identifier).first()

        if user is None:
            raise serializers.ValidationError("No active account found with the given credentials")

        # Check if the password is correct
        if not user.check_password(password):
            raise serializers.ValidationError("No active account found with the given credentials")

        # Check if the user is verified
        if not user.is_verified:
            raise serializers.ValidationError("Account not verified. Please verify your email.")
        
        attrs['user'] = user  # Store the user object for later use
        return attrs
    
class OTPLoginSerializer(serializers.Serializer):
    identifier = serializers.CharField(required=True)  # Change to identifier to accept both username and email
    otp = serializers.CharField(max_length=6, required=True)

    def validate(self, attrs):
        identifier = attrs.get('identifier')  # Get the identifier (username or email)
        otp = attrs.get('otp')  # Get the OTP
        
        # Fetch user by email or username
        user = None
        if '@' in identifier:  # Assuming it's an email
            user = CustomUser.objects.filter(email=identifier).first()
        else:  # Otherwise, treat it as a username
            user = CustomUser.objects.filter(username=identifier).first()

        if not user:
            raise serializers.ValidationError("User not found.")
        
        if not user.verify_otp(otp):  # Ensure you have a method to verify OTP
            raise serializers.ValidationError("Invalid or expired OTP.")
        
        return attrs


class ResendOTPSerializer(serializers.Serializer):
    identifier = serializers.CharField(required=True)

class ForgotPasswordSerializer(serializers.Serializer):
    email = serializers.EmailField(required=True)

    def validate_email(self, value):
        if not CustomUser.objects.filter(email=value).exists():
            raise serializers.ValidationError("No user found with this email address.")
        return value



class ResetPasswordSerializer(serializers.Serializer):
    email = serializers.EmailField(required=True)
    otp = serializers.CharField(max_length=6, required=True)
    new_password = serializers.CharField(write_only=True, required=True, validators=[validate_password])


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)

        # Add custom claims
        token['is_staff'] = user.is_staff
        token['is_superuser'] = user.is_superuser
        
        return token

