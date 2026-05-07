"""
API Views for the Tourist Social application.

Endpoints implemented (auth & AI excluded per user request):
  POST   /posts/             — create a post
  GET    /posts/feed/         — list all posts (newest first)
  POST   /location/update/    — upsert current user's location
  GET    /users/nearby/       — find users within a radius
  POST   /chat/rooms/         — create a chat room
  GET    /chat/rooms/:id/messages/ — list messages in a room
  POST   /chat/rooms/:id/messages/ — send a message to a room
  GET    /health/             — health check
"""

import math

from rest_framework import status, generics, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
from django.shortcuts import get_object_or_404
from django.contrib.auth import login, logout

from .models import Post, UserLocation, ChatRoom, Message
from .serializers import (
    PostCreateSerializer,
    PostSerializer,
    LocationUpdateSerializer,
    UserLocationSerializer,
    ChatRoomCreateSerializer,
    ChatRoomSerializer,
    MessageSerializer,
    MessageCreateSerializer,
    RegisterSerializer,
    LoginSerializer,
    TouristProfileSerializer,
)


# ──────────────────────────────────────────────
# Authentication
# ──────────────────────────────────────────────
from rest_framework.views import APIView
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt

@method_decorator(csrf_exempt, name='dispatch')
class RegisterView(APIView):
    """
    POST /auth/register/
    Registers a new user and populates their TouristProfile.
    """
    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            login(request, user)
            return Response({
                "detail": "Registration successful.",
                "profile": TouristProfileSerializer(user.profile).data
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@method_decorator(csrf_exempt, name='dispatch')
class LoginView(APIView):
    """
    POST /auth/login/
    Logs in a user with email and password via session auth.
    """
    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = LoginSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            user = serializer.validated_data['user']
            login(request, user)
            return Response({
                "detail": "Login successful.",
                "profile": TouristProfileSerializer(user.profile).data
            }, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@method_decorator(csrf_exempt, name='dispatch')
class LogoutView(APIView):
    """
    POST /auth/logout/
    Logs out the current session user.
    """
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        logout(request)
        return Response({"detail": "Successfully logged out."}, status=status.HTTP_200_OK)


@method_decorator(csrf_exempt, name='dispatch')
class CurrentUserProfileView(APIView):
    """
    GET /users/me/
    PUT /users/me/
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, *args, **kwargs):
        return Response(TouristProfileSerializer(request.user.profile).data, status=status.HTTP_200_OK)

    def put(self, request, *args, **kwargs):
        serializer = TouristProfileSerializer(
            request.user.profile,
            data=request.data,
            partial=True,
        )
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ──────────────────────────────────────────────
# Health Check
# ──────────────────────────────────────────────

@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def health_check(request):
    """
    GET /health/
    Simple health-check endpoint — returns 200 if the service is alive.
    """
    return Response({'status': 'healthy'}, status=status.HTTP_200_OK)


# ──────────────────────────────────────────────
# Pagination
# ──────────────────────────────────────────────

class StandardPagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = 'page_size'
    max_page_size = 100


# ──────────────────────────────────────────────
# Posts
# ──────────────────────────────────────────────

class PostCreateView(generics.CreateAPIView):
    """
    POST /posts/
    Create a new experience-sharing post.
    The author is automatically set to the authenticated user.
    """
    serializer_class = PostCreateSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        # Return the full post representation (with author info)
        post = Post.objects.select_related('author').get(pk=serializer.instance.pk)
        return Response(
            PostSerializer(post).data,
            status=status.HTTP_201_CREATED,
        )


class PostFeedView(generics.ListAPIView):
    """
    GET /posts/feed/
    Returns all posts ordered by newest first.
    Supports pagination via ?page=N&page_size=N.
    """
    serializer_class = PostSerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = StandardPagination

    def get_queryset(self):
        return Post.objects.select_related('author').all()


# Location

NEARBY_RADIUS_KM = {
    'city': 5,
    'remote': 15,
}


def calculate_distance_km(lat1, lon1, lat2, lon2):
    """Return the great-circle distance between two coordinates in km."""
    earth_radius_km = 6371
    d_lat = math.radians(lat2 - lat1)
    d_lon = math.radians(lon2 - lon1)
    a = (
        math.sin(d_lat / 2) ** 2
        + math.cos(math.radians(lat1))
        * math.cos(math.radians(lat2))
        * math.sin(d_lon / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return earth_radius_km * c


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def update_location(request):
    """
    POST /location/update/
    Upsert the authenticated user's latest shared location.
    """
    serializer = LocationUpdateSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    location, _ = UserLocation.objects.update_or_create(
        user=request.user,
        defaults=serializer.validated_data,
    )

    return Response(UserLocationSerializer(location).data, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def nearby_users(request):
    """
    GET /users/nearby/?context=city|remote
    Returns sharing users within 5km in city mode or 15km in remote mode.
    """
    try:
        current_location = request.user.location
    except UserLocation.DoesNotExist:
        return Response(
            {'detail': 'Update your location before searching nearby users.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    context = request.query_params.get('context', 'city').lower()
    if context not in NEARBY_RADIUS_KM:
        return Response(
            {'detail': 'context must be either "city" or "remote".'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    radius_km = NEARBY_RADIUS_KM[context]
    radius_param = request.query_params.get('radius')
    if radius_param is not None:
        try:
            radius_km = float(radius_param)
        except ValueError:
            return Response(
                {'detail': 'radius must be a number of kilometers.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

    nearby = []
    locations = (
        UserLocation.objects
        .filter(is_sharing=True)
        .exclude(user=request.user)
        .select_related('user')
    )

    for location in locations:
        distance_km = calculate_distance_km(
            current_location.latitude,
            current_location.longitude,
            location.latitude,
            location.longitude,
        )
        if distance_km <= radius_km:
            nearby.append({
                **UserLocationSerializer(location).data,
                'distance_km': round(distance_km, 2),
            })

    nearby.sort(key=lambda item: item['distance_km'])

    return Response({
        'context': context,
        'radius_km': radius_km,
        'origin': UserLocationSerializer(current_location).data,
        'results': nearby,
        'count': len(nearby),
    }, status=status.HTTP_200_OK)
