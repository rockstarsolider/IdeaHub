from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, generics, permissions
from django.contrib.auth import get_user_model
from rest_framework_simplejwt.tokens import RefreshToken
from .models import OTP, UserProfile
from .serializers import PhoneRequestSerializer, OTPVerifySerializer, EmailRequestSerializer, UserProfileSerializer

User = get_user_model()

def send_otp_via_sms(phone, code):
    print(f"Sending SMS OTP {code} to {phone}")  # Replace with Twilio, Kavenegar, etc.

def send_otp_via_email(email, code):
    print(f"Sending Email OTP {code} to {email}")  # Replace with django.core.mail


class RequestPhoneOTP(APIView):
    def post(self, request):
        serializer = PhoneRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        phone = serializer.validated_data["phone_number"]

        try:
            user = User.objects.get(phone_number=phone)
        except User.DoesNotExist:
            user = None

        code = OTP.generate_code()
        otp = OTP.objects.create(user=user, temp_identifier=phone, code=code, purpose="phone")
        send_otp_via_sms(phone, code)
        return Response({"detail": "OTP sent"}, status=status.HTTP_200_OK)


class VerifyPhoneOTP(APIView):
    def post(self, request):
        serializer = OTPVerifySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        phone = serializer.validated_data.get("phone_number")
        code = serializer.validated_data["code"]

        try:
            otp = OTP.objects.filter(temp_identifier=phone, code=code, purpose="phone", is_used=False).latest("created_at")
        except OTP.DoesNotExist:
            return Response({"detail": "Invalid OTP"}, status=status.HTTP_400_BAD_REQUEST)

        if not otp.is_valid():
            return Response({"detail": "OTP expired"}, status=status.HTTP_400_BAD_REQUEST)

        otp.is_used = True
        otp.save()

        user, created = User.objects.get_or_create(phone_number=phone)

        refresh = RefreshToken.for_user(user)
        return Response({"refresh": str(refresh), "access": str(refresh.access_token)})


class RequestEmailOTP(APIView):
    def post(self, request):
        serializer = EmailRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"]

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return Response({"detail": "Email not found"}, status=status.HTTP_404_NOT_FOUND)

        code = OTP.generate_code()
        OTP.objects.create(user=user, temp_identifier=email, code=code, purpose="email")
        send_otp_via_email(email, code)
        return Response({"detail": "OTP sent"}, status=status.HTTP_200_OK)


class VerifyEmailOTP(APIView):
    def post(self, request):
        serializer = OTPVerifySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data.get("email")
        code = serializer.validated_data["code"]

        try:
            otp = OTP.objects.filter(temp_identifier=email, code=code, purpose="email", is_used=False).latest("created_at")
        except OTP.DoesNotExist:
            return Response({"detail": "Invalid OTP"}, status=status.HTTP_400_BAD_REQUEST)

        if not otp.is_valid():
            return Response({"detail": "OTP expired"}, status=status.HTTP_400_BAD_REQUEST)

        otp.is_used = True
        otp.save()

        user = otp.user
        refresh = RefreshToken.for_user(user)
        return Response({"refresh": str(refresh), "access": str(refresh.access_token)})
    

class UserProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user.profile