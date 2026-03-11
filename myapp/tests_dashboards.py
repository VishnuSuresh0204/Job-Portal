from django.test import TestCase, Client
from django.urls import reverse
from myapp.models import CustomUser

class DashboardTest(TestCase):
    def setUp(self):
        self.user_pass = 'pass123'
        self.user_obj = CustomUser.objects.create_user(username='user1', password=self.user_pass, role='USER')
        self.client_obj = CustomUser.objects.create_user(username='client1', password=self.user_pass, role='CLIENT')

    def test_login_redirect_user(self):
        client = Client()
        response = client.post(reverse('login'), {'username': 'user1', 'password': self.user_pass})
        self.assertRedirects(response, reverse('user_dashboard'))

    def test_login_redirect_client(self):
        client = Client()
        response = client.post(reverse('login'), {'username': 'client1', 'password': self.user_pass})
        self.assertRedirects(response, reverse('client_dashboard'))

    def test_unauthorized_dashboard_access(self):
        client = Client()
        client.login(username='user1', password=self.user_pass)
        response = client.get(reverse('client_dashboard'))
        self.assertRedirects(response, reverse('index'))
        
        # Verify message
        messages = list(response.wsgi_request._messages)
        self.assertEqual(str(messages[0]), "You do not have permission to access the client dashboard.")
