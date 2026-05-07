"""
DRF Serializers for the Tourist Social API.
"""

from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import TouristProfile, Post, UserLocation, ChatRoom, Message

User = get_user_model()


# ──────────────────────────────────────────────
# User / Profile
# ──────────────────────────────────────────────    
from django.contrib.auth import authenticate

class RegisterSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(required=True)
    password = serializers.CharField(write_only=True, required=True, style={'input_type': 'password'})
    profile_picture = serializers.ImageField(required=False, allow_null=True)
    # TouristProfile fields
    bio = serializers.CharField(allow_blank=True, required=False)
    travel_style = serializers.CharField(allow_blank=True, required=False)
    budget_category = serializers.CharField(allow_blank=True, required=False)

    class Meta:
        model = User
        fields = ('email', 'password', 'profile_picture', 'bio', 'travel_style', 'budget_category')

    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("A user with this email already exists.")
        return value

    def create(self, validated_data):
        email = validated_data['email']
        password = validated_data['password']
        
        # We use the email as the username
        user = User.objects.create_user(
            username=email,
            email=email,
            password=password
        )
        
        # Update the automatically created profile
        profile = user.profile
        profile.bio = validated_data.get('bio', '')
        profile.travel_style = validated_data.get('travel_style', '')
        profile.budget_category = validated_data.get('budget_category', '')
        profile.profile_picture = validated_data.get('profile_picture')
        profile.save()
        
        return user

from django.contrib.auth import authenticate
from rest_framework import serializers

class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        request = self.context.get('request')

        user = authenticate(
            request=request,
            username=attrs['email'],
            password=attrs['password']
        )

        if not user:
            raise serializers.ValidationError("Invalid credentials")

        attrs['user'] = user
        return attrs

class TouristProfileSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    email = serializers.EmailField(source='user.email', read_only=True)

    class Meta:
        model = TouristProfile
        fields = [
            'id',
            'username',
            'email',
            'bio',
            'profile_picture',
            'travel_interests',
            'travel_style',
            'budget_category',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class UserMinimalSerializer(serializers.ModelSerializer):
    """Lightweight user representation for nested use."""

    class Meta:
        model = User
        fields = ['id', 'username']


# ──────────────────────────────────────────────
# Posts / Feed
# ──────────────────────────────────────────────

class PostCreateSerializer(serializers.ModelSerializer):
    """Used when creating a new post (author is set from the request)."""

    class Meta:
        model = Post
        fields = [
            'id',
            'content',
            'image',
            'place_name',
            'rating',
        ]
        read_only_fields = ['id']

    def validate_rating(self, value):
        if value is not None and not (1 <= value <= 5):
            raise serializers.ValidationError('Rating must be between 1 and 5.')
        return value


class PostSerializer(serializers.ModelSerializer):
    """Full post representation for reading (includes author info)."""

    author = UserMinimalSerializer(read_only=True)

    class Meta:
        model = Post
        fields = [
            'id',
            'author',
            'content',
            'image',
            'place_name',
            'rating',
            'created_at',
            'updated_at',
        ]
        read_only_fields = fields


# ──────────────────────────────────────────────
# Location
# ──────────────────────────────────────────────

class LocationUpdateSerializer(serializers.Serializer):
    """Validates incoming location-update payloads."""

    latitude = serializers.FloatField(min_value=-90, max_value=90)
    longitude = serializers.FloatField(min_value=-180, max_value=180)
    is_sharing = serializers.BooleanField(default=True)


class UserLocationSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    user_id = serializers.IntegerField(source='user.id', read_only=True)

    class Meta:
        model = UserLocation
        fields = [
            'user_id',
            'username',
            'latitude',
            'longitude',
            'is_sharing',
            'updated_at',
        ]
        read_only_fields = fields


# ──────────────────────────────────────────────
# Chat
# ──────────────────────────────────────────────

class ChatRoomCreateSerializer(serializers.Serializer):
    """
    Payload for creating a chat room.
    - For direct messages: send exactly one member_id.
    - For group chats: send a list of member_ids and an optional name.
    """

    member_ids = serializers.ListField(
        child=serializers.IntegerField(),
        min_length=1,
        help_text='List of user IDs to add to the room (excluding yourself).',
    )
    name = serializers.CharField(max_length=100, required=False, default='')
    room_type = serializers.ChoiceField(
        choices=['direct', 'group'],
        default='direct',
    )

    def validate_member_ids(self, value):
        existing = set(
            User.objects.filter(id__in=value).values_list('id', flat=True)
        )
        missing = set(value) - existing
        if missing:
            raise serializers.ValidationError(
                f'User IDs not found: {sorted(missing)}'
            )
        return value


class MessageSerializer(serializers.ModelSerializer):
    sender = UserMinimalSerializer(read_only=True)

    class Meta:
        model = Message
        fields = ['id', 'sender', 'content', 'created_at']
        read_only_fields = fields


class MessageCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Message
        fields = ['content']


class ChatRoomSerializer(serializers.ModelSerializer):
    members = UserMinimalSerializer(many=True, read_only=True)
    last_message = serializers.SerializerMethodField()

    class Meta:
        model = ChatRoom
        fields = ['id', 'name', 'room_type', 'members', 'last_message', 'created_at']
        read_only_fields = fields

    def get_last_message(self, obj):
        msg = obj.messages.order_by('-created_at').first()
        if msg:
            return MessageSerializer(msg).data
        return None
