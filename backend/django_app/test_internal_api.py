"""
Test script for Internal API endpoints
"""
import requests
import json

# Configuration
BASE_URL = "http://127.0.0.1:8000"
INTERNAL_API_KEY = "smarthome_internal_api_key_2024"

# Headers for internal API
INTERNAL_HEADERS = {
    "X-Internal-API-Key": INTERNAL_API_KEY,
    "Content-Type": "application/json"
}

def test_health_check():
    """Test internal API health check"""
    print("🔍 Testing Internal API Health Check...")
    response = requests.get(f"{BASE_URL}/internal-api/users/health/", headers=INTERNAL_HEADERS)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    print("-" * 50)

def test_user_list():
    """Test getting user list"""
    print("👥 Testing User List...")
    response = requests.get(f"{BASE_URL}/internal-api/users/users/", headers=INTERNAL_HEADERS)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    print("-" * 50)

def test_user_create():
    """Test creating a new user"""
    print("➕ Testing User Creation...")
    user_data = {
        "username": "test_internal_user",
        "email": "test_internal@example.com",
        "first_name": "Test",
        "last_name": "Internal",
        "password": "TestPass123!",
        "is_active": True,
        "is_email_verified": True,
        "profile": {
            "tier": "buyer",
            "phone_number": "+1234567890",
            "is_verified": True
        }
    }
    
    response = requests.post(
        f"{BASE_URL}/internal-api/users/users/create/", 
        headers=INTERNAL_HEADERS,
        json=user_data
    )
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    print("-" * 50)
    return response.json().get('user_id') if response.status_code == 201 else None

def test_user_detail(user_id):
    """Test getting user detail"""
    if not user_id:
        print("❌ No user ID available for detail test")
        return
    
    print(f"🔍 Testing User Detail for ID: {user_id}...")
    response = requests.get(f"{BASE_URL}/internal-api/users/users/{user_id}/", headers=INTERNAL_HEADERS)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    print("-" * 50)

def test_user_by_email():
    """Test getting user by email"""
    print("📧 Testing User by Email...")
    response = requests.get(
        f"{BASE_URL}/internal-api/users/users/by-email/?email=test_internal@example.com", 
        headers=INTERNAL_HEADERS
    )
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    print("-" * 50)

def test_user_update(user_id):
    """Test updating user"""
    if not user_id:
        print("❌ No user ID available for update test")
        return
    
    print(f"✏️ Testing User Update for ID: {user_id}...")
    update_data = {
        "first_name": "Updated",
        "last_name": "User",
        "profile": {
            "tier": "seller",
            "phone_number": "+9876543210",
            "is_verified": True
        }
    }
    
    response = requests.patch(
        f"{BASE_URL}/internal-api/users/users/{user_id}/update/", 
        headers=INTERNAL_HEADERS,
        json=update_data
    )
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    print("-" * 50)

def test_unauthorized_access():
    """Test unauthorized access (should fail)"""
    print("🚫 Testing Unauthorized Access...")
    response = requests.get(f"{BASE_URL}/internal-api/users/users/", headers={})
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    print("-" * 50)

def main():
    """Run all tests"""
    print("🚀 Starting Internal API Tests...")
    print("=" * 50)
    
    # Test health check
    test_health_check()
    
    # Test user list
    test_user_list()
    
    # Test user creation
    user_id = test_user_create()
    
    # Test user detail
    test_user_detail(user_id)
    
    # Test user by email
    test_user_by_email()
    
    # Test user update
    test_user_update(user_id)
    
    # Test unauthorized access
    test_unauthorized_access()
    
    print("✅ All tests completed!")

if __name__ == "__main__":
    main()
