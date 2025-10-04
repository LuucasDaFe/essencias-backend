import pytest
from main import app, db

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        with app.app_context():
            db.create_all()
        yield client
        with app.app_context():
            db.drop_all()

def test_register_user(client):
    response = client.post('/api/auth/register', json={
        'username': 'testuser',
        'email': 'testeUser@example.com',
        'password': 'testpassword'
    })
    assert response.status_code == 201
    data = response.get_json()
    assert data['username'] == 'testuser'
    assert data['email'] == 'testeUser@example.com'

def test_login_user(client):
    # First, register the user
    client.post('/api/auth/register', json={
        'username': 'testuser',
        'email': 'testeUser@example.com',
        'password': 'testpassword'
    })

    # Then, attempt to log in
    response = client.post('/api/auth/login', json={
        'username': 'testuser',
        'password': 'testpassword'
    })
    assert response.status_code == 200
    data = response.get_json()
    assert 'access_token' in data
    assert data['user']['username'] == 'testuser'

def test_login_invalid_credentials(client):
    response = client.post('/api/auth/login', json={
        'username': 'nonexistent',
        'password': 'wrongpassword'
    })
    assert response.status_code == 401
    data = response.get_json()
    assert data['message'] == 'Invalid credentials'

def test_get_users_unauthorized(client):
    response = client.get('/api/users')
    assert response.status_code == 401  # Unauthorized

def test_get_users_authorized(client):
    # Register and log in as admin
    client.post('/api/auth/register', json={
        'username': 'admin',
        'email': 'admin@example.com',
        'password': 'adminpassword',
        'role': 'ADMIN'
    })
    login_response = client.post('/api/auth/login', json={
        'username': 'admin',
        'password': 'adminpassword'
    })
    token = login_response.get_json()['access_token']

def test_get_user(client):
    # Register and log in as admin
    res_response = client.post('/api/auth/register', json={
        'username': 'admin',
        'email': 'teste@gmail.com',
        'password': 'adminpassword',
        'role': 'ADMIN'
    })

    user_id = res_response.get_json()['id']
    login_response = client.post('/api/auth/login', json={
        'username': 'admin',
        'password': 'adminpassword'
    })
    token = login_response.get_json()['access_token']

    response = client.get(f'/api/users/{user_id}', headers={
        'Authorization': f'Bearer {token}'
    })
    
    assert response.status_code == 200
    data = response.get_json()
    assert data['username'] == 'admin'
    assert data['email'] ==  'teste@gmail.com'


    