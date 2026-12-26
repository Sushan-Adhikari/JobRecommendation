import os
import sys
from pathlib import Path

import pytest

os.environ['DATABASE_URL'] = 'sqlite://'  # in memory, never the real database
sys.path.insert(0, str(Path(__file__).parent.parent))
from app import WEIGHTS, app, calculate_accommodations_match, calculate_hours_compatibility, calculate_location_similarity, calculate_work_mode_compatibility, web_link  # noqa: E402
from database import Job, User, db  # noqa: E402
from reset_db import reset  # noqa: E402


@pytest.fixture
def accounts():
    with app.app_context():
        yield reset(demo=True)
        db.session.remove()


@pytest.fixture
def client(accounts):
    return app.test_client()


def login(client, name, password):
    return client.post('/login', data={'username': name, 'password': password})


def register(client, **fields):
    return client.post('/register', data={'username': 'new', 'email': 'new@example.com', 'password': 'a long one', **fields})


def test_a_new_user_can_register_log_in_and_get_matches(client):
    register(client)
    assert login(client, 'new', 'wrong').status_code == 200  # the form again
    assert client.get('/dashboard').status_code == 302
    login(client, 'new', 'a long one')
    assert client.get('/').location.endswith('/dashboard')
    client.post('/profile', data={'location': 'Kathmandu, Bagmati, Nepal', 'hours_per_week': '30', 'hybrid_preference': 'on',
                                  'educational_background': 'Python and SQL'})
    matches = client.get('/api/matches').json['matches']
    assert matches[0]['role_name'] == 'Python developer'
    scores = [m['compatibility_score'] for m in matches]
    assert scores == sorted(scores, reverse=True) and all(0 <= s <= 1 for s in scores)
    for page in ('/dashboard', '/profile', '/job_recommendations', '/all_jobs', '/job_compatibility/demo1'):
        assert client.get(page).status_code == 200, page


def test_nobody_can_register_as_administrator(client):
    register(client, account_type='admin')
    assert User.query.filter_by(username='new').first() is None


def test_the_admin_pages_are_only_for_administrators(client, accounts):
    assert client.get('/admin/user/').status_code == 302
    login(client, 'seeker', accounts['seeker'])
    assert client.get('/admin/user/').status_code == 302
    login(client, 'admin', accounts['admin'])
    assert client.get('/admin/').status_code == 200
    assert client.get('/admin/user/').status_code == 200


def test_personal_data_is_not_public(client):
    for path in ('/api/users/1', '/api/matches/1', '/api/compatibility/1/demo1', '/debug_auth'):
        assert client.get(path).status_code == 404, path
    assert client.get('/api/current_user').status_code in (302, 401)
    assert b'password' not in client.get('/api/jobs').data


def test_a_company_can_only_change_its_own_jobs(client):
    register(client, account_type='company')
    login(client, 'new', 'a long one')
    client.post('/company_profile', data={'company_name': 'Other', 'industry': 'Food'})
    client.post('/delete_job/demo1')
    client.post('/edit_job/demo1', data={'role_name': 'Changed'})
    assert db.session.get(Job, 'demo1').role_name == 'Python developer'
    client.post('/add_job', data={'role_name': 'Cook', 'weekly_hours': '20', 'application_link': 'javascript:alert(1)'})
    job = Job.query.filter_by(role_name='Cook').one()
    assert job.company_name == 'Other' and job.application_link is None
    client.post(f'/delete_job/{job.id}')
    assert Job.query.filter_by(role_name='Cook').first() is None


def test_the_five_factors():
    assert sum(WEIGHTS.values()) == pytest.approx(1)
    assert calculate_location_similarity('Kathmandu, Bagmati, Nepal', 'Lalitpur, Bagmati, Nepal') == pytest.approx(2 / 3)
    assert calculate_location_similarity(None, 'Nepal') == 0.5
    assert [calculate_hours_compatibility(40, h) for h in (40, 35, 20)] == [1, 0.5, 0]
    assert calculate_work_mode_compatibility([True, False, False], 'remote') == 1
    assert calculate_work_mode_compatibility([True, False, False], 'in-person') == 0.2
    assert calculate_accommodations_match(['Flexible hours', 'ramp'], ['flexible hours']) == 0.5


def test_links():
    assert web_link(' https://example.com/apply ') == 'https://example.com/apply'
    assert web_link('javascript:alert(1)') is None and web_link(None) is None
