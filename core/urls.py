from django.urls import path
from django.contrib import admin
from account.views.admin_view import ListAllUsersView
from account.views.auth_view import ForgotPasswordView, RegisterView, OTPVerifyView, ResendOTPView, ResetPasswordView, OTPLoginView, RequestLoginOTPView, LoginView
from rest_framework_simplejwt.views import TokenRefreshView
from account.views.dashboard_view import cancel_request_view, create_request_view, get_all_requests_view, update_request_view
from account.views.profile_view import ChangePasswordView, GetMyProfileView, UpdateProfileView


urlpatterns = [
    path('admin/', admin.site.urls),  # Admin site URL
    path('admin/users/', ListAllUsersView.as_view(), name='list-all-users'),  # List all users

    path('register/', RegisterView.as_view(), name='register'),
    path('verify-otp/', OTPVerifyView.as_view(), name='verify-otp'),
    path('login/', LoginView.as_view(), name='login'),  # Updated to use username login
    path('login-otp/', OTPLoginView.as_view(), name='login-otp'),  # OTP login
    path('request-login-otp/', RequestLoginOTPView.as_view(), name='request-login-otp'),  # New OTP request endpoint
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('resend-otp/', ResendOTPView.as_view(), name='resend-otp'),
    path('forgot-password/', ForgotPasswordView.as_view(), name='forgot-password'),
    path('reset-password/', ResetPasswordView.as_view(), name='reset-password'),
    path('profile/', GetMyProfileView.as_view(), name='get_my_profile'),
    path('profile/update/', UpdateProfileView.as_view(), name='update_profile'),
    path('change-password/', ChangePasswordView.as_view(), name='change_password'),

    path('api/requests/', get_all_requests_view, name='get_all_requests'),  # Get all requests for logged-in user
    path('api/requests/create/', create_request_view, name='create_request'),  # Create a new request
    path('api/requests/update/<int:request_id>/', update_request_view, name='update_request'),  # Update a request
    path('api/requests/cancel/<int:request_id>/', cancel_request_view, name='cancel_request'),  # Cancel a request
]



