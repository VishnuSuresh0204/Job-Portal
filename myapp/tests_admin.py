from django.test import TestCase, Client
from django.urls import reverse
from myapp.models import CustomUser

class AdminDashboardTest(TestCase):
    def setUp(self):
        self.passw = 'admin123'
        self.admin_user = CustomUser.objects.create_user(username='admin_test', password=self.passw, role='ADMIN')
        self.regular_user = CustomUser.objects.create_user(username='user_test', password=self.passw, role='USER')
        self.client_user = CustomUser.objects.create_user(username='client_test', password=self.passw, role='CLIENT')

    def test_admin_login_redirect(self):
        client = Client()
        response = client.post(reverse('login'), {'username': 'admin_test', 'password': self.passw})
        self.assertRedirects(response, reverse('admin_dashboard'))

    def test_admin_dashboard_access_denied_for_user(self):
        client = Client()
        client.login(username='user_test', password=self.passw)
        response = client.get(reverse('admin_dashboard'))
        self.assertRedirects(response, reverse('index'))
        
    def test_admin_dashboard_stats(self):
        client = Client()
        client.login(username='admin_test', password=self.passw)
        response = client.get(reverse('admin_dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Total Job Seekers")
        # In this setup: 1 USER, 1 CLIENT, 1 ADMIN. Total = 3.
        self.assertEqual(response.context['total_users'], 1)
        self.assertEqual(response.context['total_clients'], 1)
        self.assertEqual(response.context['total_all'], 3)
