"""
URL routes for the Tourist app.
Mounted at /api/ from the root urls.py.
"""

from django.urls import path
from . import views

urlpatterns = [
    # Health
    path('health/', views.health_check, name='health-check'),

    # Authentication
    path('auth/register/', views.RegisterView.as_view(), name='register'),
    path('auth/login/', views.LoginView.as_view(), name='login'),
    path('auth/logout/', views.LogoutView.as_view(), name='logout'),
    path('users/me/', views.CurrentUserProfileView.as_view(), name='users-me'),

    # Posts
    path('posts/', views.PostCreateView.as_view(), name='post-create'),
    path('posts/feed/', views.PostFeedView.as_view(), name='post-feed'),

    # Location
    path('location/update/', views.update_location, name='location-update'),
    path('users/nearby/', views.nearby_users, name='users-nearby'),
]
