from django.contrib import admin
from django.urls import path
from myapp import views

urlpatterns = [
    path('admin/', admin.site.urls),

    # Pages
    path('', views.index, name='index'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),

    # Auth
    path('register/', views.register_view, name='register'),
    path('register/user/', views.register_user_view, name='register_user'),
    path('register/client/', views.register_client_view, name='register_client'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Dashboards
    path('dashboard/user/', views.user_dashboard, name='user_dashboard'),
    path('dashboard/client/', views.client_dashboard, name='client_dashboard'),
    path('dashboard/admin/', views.admin_dashboard, name='admin_dashboard'),
    path('dashboard/admin/users/', views.view_users, name='view_users'),
    path('dashboard/admin/user/block/<int:user_id>/', views.block_user, name='block_user'),
    path('dashboard/admin/user/unblock/<int:user_id>/', views.unblock_user, name='unblock_user'),
    path('dashboard/admin/clients/', views.view_clients, name='view_clients'),
    path('dashboard/admin/client/block/<int:client_id>/', views.block_client, name='block_client'),
    path('dashboard/admin/client/unblock/<int:client_id>/', views.unblock_client, name='unblock_client'),
    path('dashboard/admin/jobs/', views.admin_manage_jobs, name='admin_manage_jobs'),
    path('dashboard/admin/job/approve/<int:job_id>/', views.admin_approve_job, name='admin_approve_job'),
    path('dashboard/admin/job/reject/<int:job_id>/', views.admin_reject_job, name='admin_reject_job'),

    # Client Job Management
    path('job/add/', views.add_job, name='add_job'),
    path('job/added/', views.view_added_jobs, name='view_added_jobs'),
    path('job/edit/<int:job_id>/', views.edit_job, name='edit_job'),
    path('job/delete/<int:job_id>/', views.delete_job, name='delete_job'),
    path('job/applications/', views.view_applications, name='view_applications'),
    path('job/application/detail/<int:application_id>/', views.application_detail, name='application_detail'),
    path('job/application/update-status/<int:application_id>/', views.update_application_status, name='update_application_status'),

    # Staff Management
    path('staff/add/', views.add_staff, name='add_staff'),
    path('staff/view/', views.view_staff, name='view_staff'),
    path('staff/edit/<int:staff_id>/', views.edit_staff, name='edit_staff'),


    # User Job Interaction
    path('jobs/', views.job_list, name='job_list'),
    path('job/apply/<int:job_id>/', views.apply_job, name='apply_job'),
    path('my-applications/', views.my_applications, name='my_applications'),

    # Profile
    path('profile/', views.profile_view, name='profile_view'),
    path('profile/edit/', views.profile_edit, name='profile_edit'),
]

from django.conf import settings
from django.conf.urls.static import static

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
