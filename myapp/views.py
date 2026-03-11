from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate, get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from .models import Job, JobApplication, Staff

# ... (rest of the imports)

@login_required
def add_staff(request):
    if request.user.role != 'CLIENT' and not request.user.is_superuser:
        messages.error(request, "Only employers can add staff.")
        return redirect('index')
    
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        designation = request.POST.get('designation')
        
        if not all([name, email, phone, designation]):
            messages.error(request, "Please fill in all fields.")
            return render(request, 'client/add_staff.html')
            
        Staff.objects.create(
            client=request.user,
            name=name,
            email=email,
            phone=phone,
            designation=designation
        )
        messages.success(request, "Staff member added successfully!")
        return redirect('view_staff')
        
    return render(request, 'client/add_staff.html')

@login_required
def view_staff(request):
    if request.user.role != 'CLIENT' and not request.user.is_superuser:
        messages.error(request, "Only employers can view their staff.")
        return redirect('index')
    
    staff_members = Staff.objects.filter(client=request.user).order_by('-created_at')
    return render(request, 'client/view_staff.html', {'staff_members': staff_members})

@login_required
def edit_staff(request, staff_id):
    if request.user.role != 'CLIENT' and not request.user.is_superuser:
        messages.error(request, "Access denied.")
        return redirect('index')
    
    try:
        staff = Staff.objects.get(id=staff_id, client=request.user)
    except Staff.DoesNotExist:
        messages.error(request, "Staff member not found.")
        return redirect('view_staff')
    
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        designation = request.POST.get('designation')
        
        if not all([name, email, phone, designation]):
            messages.error(request, "Please fill in all fields.")
            return render(request, 'client/edit_staff.html', {'staff': staff})
            
        staff.name = name
        staff.email = email
        staff.phone = phone
        staff.designation = designation
        staff.save()
        
        messages.success(request, "Staff details updated successfully!")
        return redirect('view_staff')
        
    return render(request, 'client/edit_staff.html', {'staff': staff})


User = get_user_model()

def index(request):
    return render(request, 'index.html')

def about(request):
    return render(request, 'about.html')

def contact(request):
    return render(request, 'contact.html')

def register_view(request):
    return render(request, 'register.html')

def register_user_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        full_name = request.POST.get('full_name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        qualification = request.POST.get('qualification')
        skills = request.POST.get('skills')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        profile_pic = request.FILES.get('profile_pic')

        if not all([username, full_name, email, phone, password, confirm_password]):
            messages.error(request, "Please fill in all core fields.")
            return render(request, 'register_user.html')

        if password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return render(request, 'register_user.html')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return render(request, 'register_user.html')

        try:
            user = User.objects.create_user(
                username=username, 
                email=email, 
                password=password,
                role='USER',
                visible_password=password,
                full_name=full_name,
                phone=phone,
                qualification=qualification,
                skills=skills,
                profile_pic=profile_pic
            )
            messages.success(request, "Job Seeker account created successfully! Please login.")
            return redirect('login')
        except Exception as e:
            messages.error(request, f"Error: {e}")
            return render(request, 'register_user.html')

    return render(request, 'register_user.html')

def register_client_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        company_name = request.POST.get('company_name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        profile_pic = request.FILES.get('profile_pic')

        if not all([username, company_name, email, phone, address, password, confirm_password]):
            messages.error(request, "Please fill in all core fields.")
            return render(request, 'register_client.html')

        if password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return render(request, 'register_client.html')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return render(request, 'register_client.html')

        try:
            user = User.objects.create_user(
                username=username, 
                email=email, 
                password=password,
                role='CLIENT',
                visible_password=password,
                company_name=company_name,
                phone=phone,
                address=address,
                profile_pic=profile_pic
            )
            messages.success(request, "Employer account created successfully! Please login.")
            return redirect('login')
        except Exception as e:
            messages.error(request, f"Error: {e}")
            return render(request, 'register_client.html')

    return render(request, 'register_client.html')

def login_view(request):
    if request.method == 'POST':
        username_or_email = request.POST.get('username')
        password = request.POST.get('password')

        if not all([username_or_email, password]):
            messages.error(request, "Please enter both username/email and password.")
            return render(request, 'login.html')

        # Try authenticating with username
        user = authenticate(request, username=username_or_email, password=password)
        
        # If username authentication fails, try with email
        if user is None:
            try:
                user_obj = User.objects.get(email=username_or_email)
                user = authenticate(request, username=user_obj.username, password=password)
            except User.DoesNotExist:
                user = None

        if user is not None:
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            
            # Role-based redirection
            if user.role == 'ADMIN' or user.is_superuser:
                return redirect('admin_dashboard')
            elif user.role == 'CLIENT':
                return redirect('client_dashboard')
            elif user.role == 'USER':
                return redirect('user_dashboard')
            else:
                return redirect('index')
        else:
            messages.error(request, "Invalid username/email or password.")
            return render(request, 'login.html')

    return render(request, 'login.html')

@login_required
def user_dashboard(request):
    if request.user.role != 'USER' and not request.user.is_superuser:
        messages.error(request, "You do not have permission to access the user dashboard.")
        return redirect('index')
        
    user_applications = JobApplication.objects.filter(user=request.user)
    
    stats = {
        'total_applications': user_applications.count(),
        'approved_count': user_applications.filter(status='APPROVED').count(),
        'pending_count': user_applications.filter(status='PENDING').count(),
        'rejected_count': user_applications.filter(status='REJECTED').count(),
        'recent_applications': user_applications.select_related('job').order_by('-applied_at')[:5]
    }
    
    return render(request, 'user/user_dashboard.html', stats)
@login_required
def admin_dashboard(request):
    if request.user.role != 'ADMIN' and not request.user.is_superuser:
        messages.error(request, "Access denied. Admin privileges required.")
        return redirect('index')
        
    stats = {
        'total_users': User.objects.filter(role='USER').count(),
        'total_clients': User.objects.filter(role='CLIENT').count(),
        'total_all': User.objects.count(),
        'pending_jobs_count': Job.objects.filter(status='PENDING').count(),
    }
    return render(request, 'admin/admin_dashboard.html', stats)

@login_required
def admin_manage_jobs(request):
    if request.user.role != 'ADMIN' and not request.user.is_superuser:
        messages.error(request, "Access denied.")
        return redirect('index')
    
    status_filter = request.GET.get('status', 'PENDING')
    jobs = Job.objects.filter(status=status_filter).order_by('-created_at')
    
    return render(request, 'admin/admin_manage_jobs.html', {
        'jobs': jobs,
        'current_status': status_filter
    })

@login_required
def admin_approve_job(request, job_id):
    if request.user.role != 'ADMIN' and not request.user.is_superuser:
        messages.error(request, "Access denied.")
        return redirect('index')
    
    try:
        job = Job.objects.get(id=job_id)
        job.status = 'APPROVED'
        job.save()
        messages.success(request, f"Job '{job.title}' approved successfully!")
    except Job.DoesNotExist:
        messages.error(request, "Job not found.")
    
    return redirect('admin_manage_jobs')

@login_required
def admin_reject_job(request, job_id):
    if request.user.role != 'ADMIN' and not request.user.is_superuser:
        messages.error(request, "Access denied.")
        return redirect('index')
    
    try:
        job = Job.objects.get(id=job_id)
        job.status = 'REJECTED'
        job.save()
        messages.warning(request, f"Job '{job.title}' rejected.")
    except Job.DoesNotExist:
        messages.error(request, "Job not found.")
    
    return redirect('admin_manage_jobs')

@login_required
def view_users(request):
    if request.user.role != 'ADMIN' and not request.user.is_superuser:
        messages.error(request, "Access denied.")
        return redirect('index')
    
    users = User.objects.filter(role='USER').order_by('-date_joined')
    return render(request, 'admin/view_users.html', {'users': users})

@login_required
def block_user(request, user_id):
    if request.user.role != 'ADMIN' and not request.user.is_superuser:
        messages.error(request, "Access denied.")
        return redirect('index')
    
    try:
        user = User.objects.get(id=user_id, role='USER')
        user.is_active = False
        user.save()
        messages.warning(request, f"User {user.username} has been blocked.")
    except User.DoesNotExist:
        messages.error(request, "User not found.")
    
    return redirect('view_users')

@login_required
def unblock_user(request, user_id):
    if request.user.role != 'ADMIN' and not request.user.is_superuser:
        messages.error(request, "Access denied.")
        return redirect('index')
    
    try:
        user = User.objects.get(id=user_id, role='USER')
        user.is_active = True
        user.save()
        messages.success(request, f"User {user.username} has been unblocked.")
    except User.DoesNotExist:
        messages.error(request, "User not found.")
    
    return redirect('view_users')

@login_required
def view_clients(request):
    if request.user.role != 'ADMIN' and not request.user.is_superuser:
        messages.error(request, "Access denied.")
        return redirect('index')
    
    clients = User.objects.filter(role='CLIENT').order_by('-date_joined')
    return render(request, 'admin/view_clients.html', {'clients': clients})

@login_required
def block_client(request, client_id):
    if request.user.role != 'ADMIN' and not request.user.is_superuser:
        messages.error(request, "Access denied.")
        return redirect('index')
    
    try:
        client = User.objects.get(id=client_id, role='CLIENT')
        client.is_active = False
        client.save()
        messages.warning(request, f"Client {client.username} has been blocked.")
    except User.DoesNotExist:
        messages.error(request, "Client not found.")
    
    return redirect('view_clients')

@login_required
def unblock_client(request, client_id):
    if request.user.role != 'ADMIN' and not request.user.is_superuser:
        messages.error(request, "Access denied.")
        return redirect('index')
    
    try:
        client = User.objects.get(id=client_id, role='CLIENT')
        client.is_active = True
        client.save()
        messages.success(request, f"Client {client.username} has been unblocked.")
    except User.DoesNotExist:
        messages.error(request, "Client not found.")
    
    return redirect('view_clients')

@login_required
def client_dashboard(request):
    if request.user.role != 'CLIENT' and not request.user.is_superuser:
        messages.error(request, "You do not have permission to access the client dashboard.")
        return redirect('index')
    
    stats = {
        'total_jobs': Job.objects.filter(client=request.user).count(),
        'total_applications': JobApplication.objects.filter(job__client=request.user).count(),
        'total_staff': Staff.objects.filter(client=request.user).count(),
        'pending_applications': JobApplication.objects.filter(job__client=request.user, status='PENDING').count(),
    }
    return render(request, 'client/client_dashboard.html', stats)

@login_required
def add_job(request):
    if request.user.role != 'CLIENT' and not request.user.is_superuser:
        messages.error(request, "Only clients can post jobs.")
        return redirect('index')
    
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        location = request.POST.get('location')
        salary = request.POST.get('salary')
        job_type = request.POST.get('job_type')
        skills_required = request.POST.get('skills_required')
        
        if not all([title, description, location, salary, job_type, skills_required]):
            messages.error(request, "Please fill in all fields.")
            return render(request, 'client/add_job.html')
            
        Job.objects.create(
            client=request.user,
            title=title,
            description=description,
            location=location,
            salary=salary,
            job_type=job_type,
            skills_required=skills_required
        )
        messages.success(request, "Job posted successfully!")
        return redirect('client_dashboard')
        
    return render(request, 'client/add_job.html')

@login_required
def view_added_jobs(request):
    if request.user.role != 'CLIENT' and not request.user.is_superuser:
        messages.error(request, "Only clients can view their posted jobs.")
        return redirect('index')
    
    jobs = Job.objects.filter(client=request.user).order_by('-created_at')
    return render(request, 'client/view_added_jobs.html', {'jobs': jobs})

@login_required
def edit_job(request, job_id):
    try:
        job = Job.objects.get(id=job_id)
    except Job.DoesNotExist:
        messages.error(request, "Job not found.")
        return redirect('view_added_jobs')

    if job.client != request.user and not request.user.is_superuser:
        messages.error(request, "You do not have permission to edit this job.")
        return redirect('view_added_jobs')

    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        location = request.POST.get('location')
        salary = request.POST.get('salary')
        job_type = request.POST.get('job_type')
        skills_required = request.POST.get('skills_required')

        if not all([title, description, location, salary, job_type, skills_required]):
            messages.error(request, "Please fill in all fields.")
            return render(request, 'client/edit_job.html', {'job': job})

        job.title = title
        job.description = description
        job.location = location
        job.salary = salary
        job.job_type = job_type
        job.skills_required = skills_required
        job.save()

        messages.success(request, "Job updated successfully!")
        return redirect('view_added_jobs')

    return render(request, 'client/edit_job.html', {'job': job})

@login_required
def delete_job(request, job_id):
    try:
        job = Job.objects.get(id=job_id)
    except Job.DoesNotExist:
        messages.error(request, "Job not found.")
        return redirect('view_added_jobs')

    if job.client != request.user and not request.user.is_superuser:
        messages.error(request, "You do not have permission to delete this job.")
        return redirect('view_added_jobs')

    if request.method == 'POST':
        job.delete()
        messages.success(request, "Job deleted successfully!")
        return redirect('view_added_jobs')

    return render(request, 'client/confirm_delete_job.html', {'job': job})

@login_required
def view_applications(request):
    if request.user.role != 'CLIENT' and not request.user.is_superuser:
        messages.error(request, "Only employers can view job applications.")
        return redirect('index')
    
    job_id = request.GET.get('job_id')
    applications = JobApplication.objects.filter(job__client=request.user)
    selected_job = None
    
    if job_id:
        try:
            selected_job = Job.objects.get(id=job_id, client=request.user)
            applications = applications.filter(job=selected_job)
        except Job.DoesNotExist:
            messages.error(request, "Job not found or access denied.")
            return redirect('view_applications')
            
    applications = applications.order_by('-applied_at')
    return render(request, 'client/view_applications.html', {
        'applications': applications,
        'selected_job': selected_job
    })

@login_required
def application_detail(request, application_id):
    if request.user.role != 'CLIENT' and not request.user.is_superuser:
        messages.error(request, "Access denied.")
        return redirect('index')
    
    try:
        application = JobApplication.objects.get(id=application_id)
        # Check if the job belongs to the logged-in client
        if application.job.client != request.user and not request.user.is_superuser:
            messages.error(request, "You do not have permission to view this application.")
            return redirect('view_applications')
            
        return render(request, 'client/application_detail.html', {'app': application})
    except JobApplication.DoesNotExist:
        messages.error(request, "Application not found.")
        return redirect('view_applications')

@login_required
def update_application_status(request, application_id):
    if request.user.role != 'CLIENT' and not request.user.is_superuser:
        messages.error(request, "Only employers can update application status.")
        return redirect('index')
        
    try:
        application = JobApplication.objects.get(id=application_id)
        # Check if the job belongs to the logged-in client
        if application.job.client != request.user and not request.user.is_superuser:
            messages.error(request, "You do not have permission to update this application.")
            return redirect('view_applications')
            
        if request.method == 'POST':
            new_status = request.POST.get('status')
            if new_status in ['PENDING', 'IN_PROGRESS', 'SHORTLISTED', 'APPROVED', 'REJECTED']:
                application.status = new_status
                application.save()
                messages.success(request, f"Status for {application.full_name} updated to {new_status}.")
            else:
                messages.error(request, "Invalid status.")
                
        return redirect('application_detail', application_id=application_id)
        
    except JobApplication.DoesNotExist:
        messages.error(request, "Application not found.")
        return redirect('view_applications')

from django.db.models import Q

def job_list(request):
    query = request.GET.get('q')
    location = request.GET.get('l')
    
    jobs = Job.objects.filter(status='APPROVED').order_by('-created_at')
    
    if query:
        jobs = jobs.filter(Q(title__icontains=query) | Q(description__icontains=query) | Q(skills_required__icontains=query))
    
    if location:
        jobs = jobs.filter(location__icontains=location)
    
    applied_job_ids = []
    
    # Only check for applied jobs if the user is a logged-in job seeker
    if request.user.is_authenticated and request.user.role == 'USER':
        applied_job_ids = JobApplication.objects.filter(user=request.user).values_list('job_id', flat=True)
    
    return render(request, 'user/job_list.html', {
        'jobs': jobs,
        'applied_job_ids': applied_job_ids
    })

@login_required
def apply_job(request, job_id):
    if request.user.role != 'USER' and not request.user.is_superuser:
        messages.error(request, "Only job seekers can apply for jobs.")
        return redirect('index')
        
    try:
        job = Job.objects.get(id=job_id)
        
        # Prevent duplicate applications
        if JobApplication.objects.filter(job=job, user=request.user).exists():
            messages.warning(request, "You have already applied for this job.")
            return redirect('job_list')
            
        if request.method == 'POST':
            full_name = request.POST.get('full_name')
            phone = request.POST.get('phone')
            address = request.POST.get('address')
            resume = request.FILES.get('resume')
            
            if not all([full_name, phone, address, resume]):
                messages.error(request, "Please fill in all fields and upload your resume.")
                return render(request, 'user/apply_job.html', {'job': job})
            
            # Additional check for resume file type if needed
            if not resume.name.lower().endswith(('.pdf', '.doc', '.docx')):
                messages.error(request, "Please upload a PDF or DOC file.")
                return render(request, 'user/apply_job.html', {'job': job})

            JobApplication.objects.create(
                job=job, 
                user=request.user,
                full_name=full_name,
                phone=phone,
                address=address,
                resume=resume
            )
            messages.success(request, f"Successfully applied for {job.title}!")
            return redirect('my_applications')
            
        return render(request, 'user/apply_job.html', {'job': job})
        
    except Job.DoesNotExist:
        messages.error(request, "Job not found.")
        return redirect('job_list')

@login_required
def my_applications(request):
    if request.user.role != 'USER' and not request.user.is_superuser:
        messages.error(request, "Only job seekers can view their applications.")
        return redirect('index')
    
    applications = JobApplication.objects.filter(user=request.user).select_related('job').order_by('-applied_at')
    return render(request, 'user/my_applications.html', {'applications': applications})

@login_required
def profile_view(request):
    if request.user.role not in ['USER', 'CLIENT'] and not request.user.is_superuser:
        messages.error(request, "Access denied.")
        return redirect('index')
    return render(request, 'profile_view.html', {'user': request.user})

@login_required
def profile_edit(request):
    if request.user.role not in ['USER', 'CLIENT'] and not request.user.is_superuser:
        messages.error(request, "Access denied.")
        return redirect('index')
        
    if request.method == 'POST':
        full_name = request.POST.get('full_name')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        
        user = request.user
        user.full_name = full_name
        user.phone = phone
        user.address = address
        user.save()
        
        messages.success(request, "Profile updated successfully!")
        return redirect('profile_view')
        
    return render(request, 'profile_edit.html', {'user': request.user})

def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('index')
