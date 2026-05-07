"""
Quick integration test for all Tourist Social API endpoints.
Run with: python test_endpoints.py
"""

import os
import sys
import json
import io
import django

# Force UTF-8 stdout on Windows
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'api.settings')
django.setup()

from django.test import Client
from django.contrib.auth import get_user_model

User = get_user_model()

client = Client()
PASS = "PASS"
FAIL = "FAIL"


def test(label, response, expected_status):
    status = response.status_code
    data = None
    try:
        data = response.json()
    except Exception:
        pass
    ok = status == expected_status
    symbol = PASS if ok else FAIL
    print(f"  {symbol}  {label}  [{status}]")
    if data:
        print(f"         {json.dumps(data, indent=2)[:300]}")
    if not ok:
        print(f"         Expected {expected_status}, got {status}")
    print()
    return data


print("=" * 60)
print("  TOURIST SOCIAL — API Endpoint Tests")
print("=" * 60)

# Ensure test users exist
user1, _ = User.objects.get_or_create(username='alice', defaults={'email': 'alice@test.com'})
user1.set_password('testpass123')
user1.save()

user2, _ = User.objects.get_or_create(username='bob', defaults={'email': 'bob@test.com'})
user2.set_password('testpass123')
user2.save()

# ── 1. Health Check (public) ──────────────────────────
print("\n[1] Health Check")
test("GET /api/health/", client.get('/api/health/'), 200)

# ── 2. Feed — empty (public) ─────────────────────────
print("[2] Post Feed (empty)")
test("GET /api/posts/feed/", client.get('/api/posts/feed/'), 200)

# ── 3. Create Post — unauthenticated should fail ─────
print("[3] Create Post (unauthenticated)")
test(
    "POST /api/posts/ (no auth)",
    client.post('/api/posts/', {'content': 'test'}, content_type='application/json'),
    403,
)

# ── Log in as Alice ──────────────────────────────────
client.login(username='alice', password='testpass123')

# ── 4. Create Post — authenticated ───────────────────
print("[4] Create Post (as Alice)")
post_data = test(
    "POST /api/posts/",
    client.post('/api/posts/', json.dumps({
        'content': 'Beautiful sunrise at Pokhara!',
        'place_name': 'Pokhara',
        'rating': 5,
        'latitude': 28.2096,
        'longitude': 83.9856,
    }), content_type='application/json'),
    201,
)

# ── 5. Feed — should have 1 post ─────────────────────
print("[5] Post Feed (with data)")
test("GET /api/posts/feed/", client.get('/api/posts/feed/'), 200)

# ── 6. Update Location ───────────────────────────────
print("[6] Update Location (Alice)")
test(
    "POST /api/location/update/",
    client.post('/api/location/update/', json.dumps({
        'latitude': 28.2096,
        'longitude': 83.9856,
    }), content_type='application/json'),
    200,
)

# ── 7. Nearby Users — only Alice so far ──────────────
print("[7] Nearby Users (no one else nearby)")
test("GET /api/users/nearby/", client.get('/api/users/nearby/'), 200)

# ── Set Bob's location nearby ────────────────────────
client2 = Client()
client2.login(username='bob', password='testpass123')
client2.post('/api/location/update/', json.dumps({
    'latitude': 28.2100,
    'longitude': 83.9860,
}), content_type='application/json')

# ── 8. Nearby Users — Bob should appear ──────────────
print("[8] Nearby Users (Bob is nearby)")
test("GET /api/users/nearby/?radius=10", client.get('/api/users/nearby/?radius=10'), 200)

# ── 9. Create Chat Room ──────────────────────────────
print("[9] Create Chat Room")
room_data = test(
    "POST /api/chat/rooms/",
    client.post('/api/chat/rooms/', json.dumps({
        'member_ids': [user2.id],
        'name': 'Pokhara Trip',
        'room_type': 'group',
    }), content_type='application/json'),
    201,
)

room_id = room_data['id'] if room_data else 1

# ── 10. Send Message ─────────────────────────────────
print("[10] Send Message")
test(
    f"POST /api/chat/rooms/{room_id}/messages/",
    client.post(f'/api/chat/rooms/{room_id}/messages/', json.dumps({
        'content': 'Hey Bob, want to visit Phewa Lake?',
    }), content_type='application/json'),
    201,
)

# ── 11. Get Messages ─────────────────────────────────
print("[11] Get Messages")
test(
    f"GET /api/chat/rooms/{room_id}/messages/",
    client.get(f'/api/chat/rooms/{room_id}/messages/'),
    200,
)

# ── 12. Non-member cannot access room ────────────────
print("[12] Non-member access denied")
client3 = Client()
user3, _ = User.objects.get_or_create(username='charlie', defaults={'email': 'charlie@test.com'})
user3.set_password('testpass123')
user3.save()
client3.login(username='charlie', password='testpass123')
test(
    f"GET /api/chat/rooms/{room_id}/messages/ (non-member)",
    client3.get(f'/api/chat/rooms/{room_id}/messages/'),
    403,
)

print("=" * 60)
print("  ALL TESTS COMPLETE")
print("=" * 60)
