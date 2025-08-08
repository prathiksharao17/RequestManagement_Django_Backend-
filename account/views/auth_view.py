import random
from rest_framework import generics
from rest_framework_simplejwt.views import TokenObtainPairView
from ..serializers.auth_serializer import CustomTokenObtainPairSerializer, ForgotPasswordSerializer, LoginSerializer, RegisterSerializer, OTPVerifySerializer, ResendOTPSerializer, ResetPasswordSerializer, OTPLoginSerializer
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status
from ..models import CustomUser
from rest_framework_simplejwt.tokens import RefreshToken
from django.core.mail import send_mail
from django.db import models  # Add this import
from django.db.models import Q  # Import Q for query lookups
from django.utils.translation import gettext_lazy as _

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from django.utils import timezone

class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]

from rest_framework import serializers

class RequestLoginOTPSerializer(serializers.Serializer):
    username = serializers.CharField(required=True)


class OTPVerifyView(generics.GenericAPIView):
    serializer_class = OTPVerifySerializer
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response({"detail": "Account verified successfully."}, status=status.HTTP_200_OK)

class LoginView(generics.GenericAPIView):
    serializer_class = LoginSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']  # Get the authenticated user

        # Generate JWT tokens
        refresh = RefreshToken.for_user(user)
        return Response({
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        }, status=status.HTTP_200_OK)

class OTPLoginView(generics.GenericAPIView):
    serializer_class = OTPLoginSerializer
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        identifier = serializer.validated_data['identifier']  # Access identifier from validated data
        
        # Fetch user by email or username
        user = None
        if '@' in identifier:  # Assuming it's an email
            user = CustomUser.objects.filter(email=identifier).first()
        else:  # Otherwise, treat it as a username
            user = CustomUser.objects.filter(username=identifier).first()

        if not user:
            return Response({"detail": "User not found."}, status=status.HTTP_404_NOT_FOUND)

        # Generate JWT tokens
        refresh = RefreshToken.for_user(user)
        return Response({
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        })

class RequestLoginOTPView(generics.GenericAPIView):
    serializer_class = RequestLoginOTPSerializer
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        identifier = request.data.get('username')  # Change to identifier
        try:
            # Fetch user by email or username
            user = None
            if '@' in identifier:  # Assuming it's an email
                user = CustomUser.objects.filter(email=identifier).first()
            else:  # Otherwise, treat it as a username
                user = CustomUser.objects.filter(username=identifier).first()

            if not user:
                return Response({"detail": "User not found."}, status=status.HTTP_404_NOT_FOUND)

            # Generate a 6-digit OTP
            otp = f"{random.randint(100000, 999999)}"
            user.set_otp(otp)
            # Send OTP to user's email
            send_mail(
                subject="Your Login OTP Code",
                message=f"Your OTP code is: {otp}",
                from_email=None,  # Uses DEFAULT_FROM_EMAIL from settings.py
                recipient_list=[user.email],
                fail_silently=False,
            )
            return Response({"detail": "OTP sent to your email."}, status=status.HTTP_200_OK)
        except CustomUser.DoesNotExist:
            return Response({"detail": "User not found."}, status=status.HTTP_404_NOT_FOUND)

class ResetPasswordView(generics.GenericAPIView):
    serializer_class = ResetPasswordSerializer
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        email = serializer.validated_data['email']
        otp = serializer.validated_data['otp']
        new_password = serializer.validated_data['new_password']

        try:
            # Fetch user by email
            user = CustomUser.objects.get(email=email)
        except CustomUser.DoesNotExist:
            return Response({"detail": _("User not found.")}, status=status.HTTP_404_NOT_FOUND)

        # Validate OTP
        if user.otp_code != otp or timezone.now() > user.otp_expiry:
            return Response({"detail": _("Invalid or expired OTP.")}, status=status.HTTP_400_BAD_REQUEST)

        # Update the user's password
        user.set_password(new_password)
        user.otp_code = None  # Clear the OTP after use
        user.otp_expiry = None  # Clear the expiry time
        user.save()

        return Response({"detail": _("Password has been reset successfully.")}, status=status.HTTP_200_OK)

class ForgotPasswordView(generics.GenericAPIView):
    serializer_class = ForgotPasswordSerializer
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data['email']
        
        # Generate a 6-digit OTP
        otp = f"{random.randint(100000, 999999)}"
        user = CustomUser.objects.get(email=email)
        user.otp_code = otp  # Assuming you have a field to store the OTP
        user.otp_expiry = timezone.now() + timezone.timedelta(minutes=10)  # Set expiry time
        user.save()

        # Send email with OTP
        send_mail(
            subject="Your Password Reset OTP Code",
            message=f"Your OTP code is: {otp}",
            from_email=None,
            recipient_list=[email],
            fail_silently=False,
        )
        return Response({"detail": "OTP sent to your email."}, status=status.HTTP_200_OK)

from rest_framework import generics
from rest_framework.response import Response
from rest_framework import status

class ResendOTPView(generics.GenericAPIView):
    serializer_class = ResendOTPSerializer
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        identifier = serializer.validated_data['identifier']

        try:
            user = CustomUser.objects.get(
                models.Q(username=identifier) | models.Q(email=identifier)
            )
            # Generate a new OTP
            otp = f"{random.randint(100000, 999999)}"
            user.set_otp(otp)
            # Send OTP to user's email
            send_mail(
                subject="Your OTP Code",
                message=f"Your OTP code is: {otp}",
                from_email=None,
                recipient_list=[user.email],
                fail_silently=False,
            )
            return Response({"detail": "OTP sent to your email."}, status=status.HTTP_200_OK)
        except CustomUser.DoesNotExist:
            return Response({"detail": "User not found."}, status=status.HTTP_404_NOT_FOUND)
    

class CustomLoginView(APIView):
    def post(self, request, *args, **kwargs):
        serializer = CustomTokenObtainPairSerializer(data=request.data)
        if serializer.is_valid():
            # Generate the token
            token = serializer.validated_data['access']
            is_staff = serializer.validated_data['is_staff']
            is_superuser = serializer.validated_data['is_superuser']

            # Return the token and role information
            return Response({
                'access': token,
                'is_staff': is_staff,
                'is_superuser': is_superuser,
            }, status=status.HTTP_200_OK)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)