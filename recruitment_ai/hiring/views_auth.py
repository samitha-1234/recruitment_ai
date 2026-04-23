# your_app/views_auth.py
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import user_passes_test

# ---------- Signup ----------
def signup_view(request):
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "")

        if not username or not email or not password:
            messages.error(request, "All fields are required.")
            return redirect("signup")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return redirect("signup")

        user = User.objects.create_user(username=username, email=email, password=password)
        user.is_active = False  # must be approved by staff
        user.save()
        messages.success(request, "Account created! Please wait for admin approval.")
        return redirect("login")

    return render(request, "auth/signup.html")

# ---------- Login ----------
def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")

        user = authenticate(request, username=username, password=password)
        if user is None:
            messages.error(request, "Invalid credentials.")
            return redirect("login")

        if not user.is_active:
            messages.error(request, "Your account is not activated yet.")
            return redirect("login")

        login(request, user)
        next_url = request.GET.get("next") or request.POST.get("next")
        return redirect(next_url or "home")

    return render(request, "auth/login.html")

# ---------- Logout ----------
def logout_view(request):
    logout(request)
    return redirect("login")

# ---------- Staff-only activation page (no Django admin UI) ----------
staff_required = user_passes_test(lambda u: u.is_staff, login_url="login")

@staff_required
def activate_users_view(request):
    inactive_users = User.objects.filter(is_active=False)

    if request.method == "POST":
        user_id = request.POST.get("user_id")
        try:
            u = User.objects.get(id=user_id)
            u.is_active = True
            u.save()
            messages.success(request, f"Activated user: {u.username}")
        except User.DoesNotExist:
            messages.error(request, "User not found.")
        return redirect("activate_users")

    return render(request, "auth/activate_users.html", {"inactive_users": inactive_users})
