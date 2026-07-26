from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Task


class TaskViewsTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username='tester',
            password='secret123',
        )

    def test_home_page_is_available_for_visitors(self):
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Список задач')

    def test_authenticated_user_can_create_task(self):
        self.client.login(username='tester', password='secret123')
        response = self.client.post(
            reverse('task_create'),
            {'title': 'Написать отчет', 'description': 'Завершить итоговый проект', 'completed': False},
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Task.objects.filter(title='Написать отчет', user=self.user).exists())

    def test_registration_page_has_correct_labels(self):
        response = self.client.get(reverse('register'))
        self.assertContains(response, 'Имя пользователя')
        self.assertContains(response, 'Пароль')
        self.assertContains(response, 'Подтверждение пароля')

    def test_registration_validation_messages_are_displayed(self):
        response = self.client.post(
            reverse('register'),
            {'username': 'admin', 'password1': '1234567', 'password2': '1234567'},
        )
        self.assertContains(response, 'Этот пароль слишком короткий')
        self.assertContains(response, 'Этот пароль слишком распространён')

    def test_login_page_has_correct_labels(self):
        response = self.client.get(reverse('login'))
        self.assertContains(response, 'Имя пользователя')
        self.assertContains(response, 'Пароль')

    def test_logout_redirects_and_logs_user_out(self):
        self.client.login(username='tester', password='secret123')
        response = self.client.get(reverse('logout'))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(response.wsgi_request.user.is_authenticated)
