from django.contrib.auth import login, logout
from django.views.decorators.csrf import ensure_csrf_cookie

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from .models import User
from .serializers import UserSerializer


# =========================
# CSRF TOKEN
# =========================
@ensure_csrf_cookie
@api_view(['GET'])
@permission_classes([AllowAny])
def csrf(request):
    return Response({"message": "CSRF cookie set"})


# =========================
# USER REGISTER
# =========================
@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    mobile = request.data.get('mobile')
    aadhaar = request.data.get('aadhaar')
    role = request.data.get('role')

    if not mobile or not aadhaar or not role:
        return Response(
            {"error": "Mobile, Aadhaar and Role are required"},
            status=status.HTTP_400_BAD_REQUEST
        )

    if User.objects.filter(mobile=mobile, role=role).exists():
        return Response(
            {"error": f"Account already exists as {role}"},
            status=status.HTTP_400_BAD_REQUEST
        )

    serializer = UserSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        return Response(
            {
                "message": "Registration successful",
                "user": UserSerializer(user).data
            },
            status=status.HTTP_201_CREATED
        )

    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# =========================
# USER LOGIN (SESSION)
# =========================
@api_view(['POST'])
@permission_classes([AllowAny])
def user_login(request):
    mobile = request.data.get('mobile')
    aadhaar = request.data.get('aadhaar')
    role = request.data.get('role')

    if not mobile or not aadhaar or not role:
        return Response(
            {"error": "Mobile, Aadhaar and Role are required"},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        user = User.objects.get(mobile=mobile, aadhaar=aadhaar, role=role)

        # 🔥 CREATE SESSION
        login(request, user)

        return Response(
            {
                "message": "Login successful",
                "role": user.role,
                "user": UserSerializer(user).data
            },
            status=status.HTTP_200_OK
        )

    except User.DoesNotExist:
        return Response(
            {"error": "Invalid credentials"},
            status=status.HTTP_400_BAD_REQUEST
        )


# =========================
# USER LOGOUT
# =========================
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def user_logout(request):
    logout(request)
    return Response({"message": "Logout successful"})


# =========================
# AUTH STATUS
# =========================
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def auth_status(request):
    return Response(
        {
            "authenticated": True,
            "user": UserSerializer(request.user).data
        }
    )
