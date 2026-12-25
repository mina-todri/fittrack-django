from datetime import timedelta
from django.contrib.auth.models import User
from django.test import TestCase
from django.utils.timezone import localdate
from .models import Plan, Assignment, WorkoutLog


class TrackerTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user('coach', is_staff=True)
        self.user = User.objects.create_user('runner')
        self.plan = Plan.objects.create(name='Easy run', type='cardio', level='beginner',
                                        duration=30, description='Run at a comfortable pace.', creator=self.admin)
        today = localdate()
        self.data = dict(user=self.user.pk, plan=self.plan.pk, start_date=today, due_date=today)
        self.log = dict(date=today, duration=25, difficulty=3)

    def test_signup(self):
        data = dict(username='Sara', email='sara@example.org', role='user',
                    password1='Zk12sunnyRoad', password2='Zk12sunnyRoad')
        self.client.post('/signup/', data)
        self.assertTrue(self.client.login(username='Sara', password=data['password1']))
        self.client.logout()
        self.assertEqual(self.client.get('/check-username/', {'username': 'sARA'}).status_code, 400)
        self.client.post('/signup/', dict(data, username='sara', email='new@example.org'))
        self.client.post('/signup/', dict(data, username='other'))
        self.assertEqual(User.objects.count(), 3)

    def test_permissions(self):
        self.assertRedirects(self.client.get('/plans/'), '/login/?next=/plans/')
        self.client.force_login(self.user)
        self.client.post(f'/plans/{self.plan.pk}/delete/')
        self.client.post('/assign/', self.data)
        self.assertTrue(Plan.objects.exists())
        self.assertFalse(Assignment.objects.exists())
        self.client.force_login(self.admin)
        self.assertEqual(self.client.get('/history/').status_code, 302)

    def test_workout(self):
        self.client.force_login(self.admin)
        self.client.post('/assign/', dict(self.data, due_date=localdate()-timedelta(days=1)))
        self.assertFalse(Assignment.objects.exists())
        self.client.post('/assign/', self.data)
        self.client.post('/assign/', self.data)
        item = Assignment.objects.get()
        url = f'/workouts/{item.pk}/'
        self.client.force_login(User.objects.create_user('other'))
        self.assertEqual(self.client.post(url, self.log).status_code, 404)
        self.client.force_login(self.user)
        for days in [-1, 1]:
            self.client.post(url, dict(self.log, date=localdate()+timedelta(days=days)))
        self.client.post(url, dict(self.log, duration=0))
        self.assertFalse(WorkoutLog.objects.exists())
        self.assertRedirects(self.client.post(url, self.log), '/history/')
        self.assertEqual(self.client.post(url, self.log).status_code, 404)
        self.assertContains(self.client.get('/history/'), self.plan.name)
        self.client.force_login(self.admin)
        self.client.post('/assign/', self.data)
        self.assertEqual(Assignment.objects.count(), 2)
        self.client.post(f'/plans/{self.plan.pk}/delete/')
        self.assertFalse(WorkoutLog.objects.exists())

    def test_search(self):
        self.client.force_login(self.user)
        query = dict(ajax=1, id=self.plan.pk, name='RUN', type='cardio', level='beginner', duration=30)
        self.assertContains(self.client.get('/plans/', query), self.plan.name)
        self.assertNotContains(self.client.get('/plans/', dict(query, duration=29)), self.plan.name)
        self.assertContains(self.client.get('/plans/?ajax=1&id=-1'), 'Check the search')

