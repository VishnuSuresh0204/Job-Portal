from django.test import TestCase, Client
from django.urls import reverse
from myapp.models import CustomUser, Job

class JobApprovalTest(TestCase):
    def setUp(self):
        self.passw = 'test1234'
        self.admin = CustomUser.objects.create_user(username='admin_test', password=self.passw, role='ADMIN')
        self.client_user = CustomUser.objects.create_user(username='client_test', password=self.passw, role='CLIENT')
        self.regular_user = CustomUser.objects.create_user(username='user_test', password=self.passw, role='USER')
        
        self.job = Job.objects.create(
            client=self.client_user,
            title='Pending Job',
            description='Test Desc',
            location='Test Loc',
            salary='10k',
            job_type='Full Time',
            status='PENDING'
        )

    def test_job_visibility_to_users(self):
        # Pending job should not be in job_list
        response = self.client.get(reverse('job_list'))
        self.assertNotContains(response, 'Pending Job')
        
        # Approve job
        self.job.status = 'APPROVED'
        self.job.save()
        
        response = self.client.get(reverse('job_list'))
        self.assertContains(response, 'Pending Job')

    def test_admin_approval_actions(self):
        self.client.login(username='admin_test', password=self.passw)
        
        # Approve via URL
        response = self.client.get(reverse('admin_approve_job', args=[self.job.id]))
        self.assertRedirects(response, reverse('admin_manage_jobs'))
        
        self.job.refresh_from_db()
        self.assertEqual(self.job.status, 'APPROVED')
        
        # Reject via URL
        response = self.client.get(reverse('admin_reject_job', args=[self.job.id]))
        self.assertRedirects(response, reverse('admin_manage_jobs'))
        
        self.job.refresh_from_db()
        self.assertEqual(self.job.status, 'REJECTED')

    def test_unauthorized_access_to_admin_manage_jobs(self):
        self.client.login(username='client_test', password=self.passw)
        response = self.client.get(reverse('admin_manage_jobs'))
        self.assertRedirects(response, reverse('index'))
        
        self.client.login(username='user_test', password=self.passw)
        response = self.client.get(reverse('admin_manage_jobs'))
        self.assertRedirects(response, reverse('index'))
