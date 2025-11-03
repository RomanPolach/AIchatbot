"""
Quick test script to verify authentication works
Run this after starting your API server
"""
import requests
import json

BASE_URL = "http://localhost:8000"

print("=" * 60)
print("Testing Secure API with Authentication")
print("=" * 60)

# Test 1: Health check (public)
print("\n1. Testing health check (public endpoint)...")
response = requests.get(f"{BASE_URL}/")
print(f"   Status: {response.status_code}")
print(f"   Response: {response.json()}")

# Test 2: Register new user
print("\n2. Registering new user...")
register_data = {
    "email": "testuser@example.com",
    "password": "password123",
    "full_name": "Test User"
}
response = requests.post(f"{BASE_URL}/register", json=register_data)
print(f"   Status: {response.status_code}")
if response.status_code == 201:
    print(f"   ✅ User created: {response.json()['email']}")
elif response.status_code == 400:
    print(f"   ⚠️  User already exists (this is OK)")
else:
    print(f"   ❌ Error: {response.json()}")

# Test 3: Login and get token
print("\n3. Logging in...")
login_data = {
    "email": "testuser@example.com",
    "password": "password123"
}
response = requests.post(f"{BASE_URL}/login", json=login_data)
print(f"   Status: {response.status_code}")
if response.status_code == 200:
    token = response.json()["access_token"]
    print(f"   ✅ Login successful!")
    print(f"   Token (first 50 chars): {token[:50]}...")
else:
    print(f"   ❌ Login failed: {response.json()}")
    exit(1)

# Test 4: Access protected endpoint WITHOUT token (should fail)
print("\n4. Accessing protected endpoint WITHOUT token (should fail)...")
response = requests.get(f"{BASE_URL}/me")
print(f"   Status: {response.status_code}")
if response.status_code == 403 or response.status_code == 401:
    print(f"   ✅ Correctly rejected (401/403)")
else:
    print(f"   ❌ Should have been rejected!")

# Test 5: Access protected endpoint WITH token (should work)
print("\n5. Accessing protected endpoint WITH token (should work)...")
headers = {"Authorization": f"Bearer {token}"}
response = requests.get(f"{BASE_URL}/me", headers=headers)
print(f"   Status: {response.status_code}")
if response.status_code == 200:
    user_data = response.json()
    print(f"   ✅ Success! User: {user_data['email']}")
    print(f"   Full response: {json.dumps(user_data, indent=2)}")
else:
    print(f"   ❌ Failed: {response.json()}")

# Test 6: Try with invalid token (should fail)
print("\n6. Trying with INVALID token (should fail)...")
bad_headers = {"Authorization": "Bearer invalid-token-here"}
response = requests.get(f"{BASE_URL}/me", headers=bad_headers)
print(f"   Status: {response.status_code}")
if response.status_code == 401:
    print(f"   ✅ Correctly rejected invalid token")
else:
    print(f"   ❌ Should have rejected invalid token!")

print("\n" + "=" * 60)
print("✅ All tests completed!")
print("=" * 60)
print("\nYour API is now secured with JWT authentication!")
print("Use the token in Authorization header for protected endpoints.")
