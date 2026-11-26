import pytest
from unittest.mock import patch, MagicMock

# Application factory and db
from app import create_app
from app.extensions import db

@pytest.fixture
def app_client():
    """Create a Flask test client with an in‑memory SQLite DB."""
    app = create_app(test_config={"SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:", "TESTING": True})
    with app.app_context():
        db.create_all()
        with app.test_client() as client:
            yield client
        db.session.remove()
        db.drop_all()

def test_home_page_get(app_client):
    response = app_client.get('/')
    assert response.status_code == 200
    assert b"AirWise" in response.data or b"Home" in response.data

def test_air_quality_page_get(app_client):
    response = app_client.get('/air-quality')
    assert response.status_code == 200
    assert b"form" in response.data or b"Air Quality" in response.data

def test_tracker_page_get(app_client):
    response = app_client.get('/tracker')
    assert response.status_code == 200
    assert b"Tracker" in response.data

# POST routes – patch services to avoid external calls or DB access
@patch('app.services.assistant_service.answer_question', return_value='mock answer')
@patch('app.services.air_quality_service.get_dashboard', return_value=MagicMock())
def test_assistant_post(mock_get_dashboard, mock_answer, app_client):
    data = {
        'question': 'What is the AQI?',
        'lat': '12.34',
        'lon': '56.78',
        'place': 'Test City'
    }
    response = app_client.post('/assistant', data=data)
    assert response.status_code == 200
    assert b"mock answer" in response.data
    assert b"Traceback" not in response.data

@patch('app.services.tracker_service.create_profile')
def test_tracker_profile_creation(mock_create_profile, app_client):
    mock_profile = MagicMock()
    mock_profile.id = 1
    mock_create_profile.return_value = mock_profile
    data = {
        'display_name': 'Test User',
        'asthma': 'on',
        'children': '',
        'cycles': '',
        'outdoor': ''
    }
    response = app_client.post('/tracker/profiles', data=data, follow_redirects=False)
    assert response.status_code == 302
    assert '/tracker/1' in response.headers['Location']

@patch('app.services.tracker_service.log_action')
def test_tracker_add_action(mock_log_action, app_client):
    data = {
        'action_type': 'bike',
        'distance': '5',
        'description': 'Cycled to work'
    }
    response = app_client.post('/tracker/1/actions', data=data, follow_redirects=False)
    assert response.status_code == 302
    assert '/tracker/1' in response.headers['Location']
    mock_log_action.assert_called_once()
