from django.test import TestCase, Client
from django.urls import reverse
from myapp.models import CustomUser

class RegistrationTest(TestCase):
    def test_registration_process(self):
        client = Client()
        url = reverse('register')
        data = {
            'username': 'testuser',
            'email': 'test@example.com',
            'password': 'testpassword123',
            'confirm_password': 'testpassword123',
            'role': 'CLIENT'
        }
        
        response = client.post(url, data)
        
        # Check redirect to login
        self.assertRedirects(response, reverse('login'))
        
        # Check user exists in DB
        user = CustomUser.objects.get(username='testuser')
        self.assertEqual(user.email, 'test@example.com')
        self.assertEqual(user.role, 'CLIENT')
        self.assertEqual(user.visible_password, 'testpassword123')
        
        # Verify user is NOT logged in
        # In Django tests, the client session is separate. 
        # But we can check if the session has a user ID
        self.assertNotIn('_auth_user_id', client.session)
