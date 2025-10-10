from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView, TokenVerifyView
from .views import RequestPhoneOTP, VerifyPhoneOTP, RequestEmailOTP, VerifyEmailOTP, UserProfileView

urlpatterns = [
    path('auth/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('auth/token/verify/', TokenVerifyView.as_view(), name='token_verify'),

    path("request-phone-otp/", RequestPhoneOTP.as_view()),
    path("verify-phone-otp/", VerifyPhoneOTP.as_view()),
    path("request-email-otp/", RequestEmailOTP.as_view()),
    path("verify-email-otp/", VerifyEmailOTP.as_view()),
    path("profile/", UserProfileView.as_view(), name="user-profile"),
]