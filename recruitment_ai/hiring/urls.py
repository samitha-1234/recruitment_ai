from django.urls import path
from . import views
from . import views_auth

urlpatterns = [
    path("", views.home, name="home"),
    path("job/new/", views.job_create, name="job_create"),

    # 🔹 Add job edit to allow recruiter to change threshold
    path("job/<int:job_id>/edit/", views.job_edit, name="job_edit"),

    path("match/", views.match_run, name="match_run"),
    path("match/<int:job_id>/results/", views.match_results, name="match_results"),

    path("job/<int:job_id>/upload_resume/", views.upload_resume, name="upload_resume"),
    path("candidate/new/", views.upload_resume_general, name="candidate_new"),

    # 🔹 Add reprocess endpoint for refining old resumes
    path("job/<int:job_id>/reprocess/", views.reprocess_matches, name="reprocess_matches"),


    path("signup/", views_auth.signup_view, name="signup"),
    path("login/", views_auth.login_view, name="login"),
    path("logout/", views_auth.logout_view, name="logout"),
    path("activate-users/", views_auth.activate_users_view, name="activate_users"), 
] 



