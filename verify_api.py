import requests

# 1. Login as Admin
login_url = 'http://localhost:8000/api/users/login/'
admin_creds = {'username': 'admin', 'password': 'admin'}
response = requests.post(login_url, data=admin_creds)
if response.status_code != 200:
    print(f"Admin Login failed: {response.text}")
    exit(1)
admin_token = response.json()['access']
admin_headers = {'Authorization': f'Bearer {admin_token}'}

# 2. Get the complaint ID (from previous run, it was 4, but let's fetch list to be sure)
complaint_url = 'http://localhost:8000/api/complaints/'
response = requests.get(complaint_url, headers=admin_headers)
complaints = response.json()
if not complaints:
    print("No complaints found")
    exit(1)
complaint_id = complaints[0]['id']

# 3. Update response
update_url = f'http://localhost:8000/api/complaints/{complaint_id}/'
requests.patch(update_url, headers=admin_headers, data={'admin_response': 'This is a test response from admin.'})

# 4. Login as User
user_creds = {'username': 'testuser_response', 'password': 'password123'}
response = requests.post(login_url, data=user_creds)
user_token = response.json()['access']
user_headers = {'Authorization': f'Bearer {user_token}'}

# 5. Check response
response = requests.get(complaint_url, headers=user_headers)
print(response.json())
