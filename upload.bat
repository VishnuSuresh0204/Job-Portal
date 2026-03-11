git init

git add myapp/models.py myapp/migrations/
git commit -m "Model creation and migration for specialized user roles"

git add myapp/views.py
git commit -m "Creating the functions: registration views for Job Seekers and Employers"

git add job_portal/urls.py
git commit -m "Path: URL routing for specialized registration"

git add templates/register_user.html templates/register_client.html
git commit -m "Pages implementing: user and client registration templates"

git add templates/register.html
git commit -m "Connection: updated main registration hub for role selection"

git add .
git commit -m "Initial commit of remaining Job Portal project files"

git branch -M main
git remote add origin https://github.com/VishnuSuresh0204/Job-Portal.git
git push -u origin main
