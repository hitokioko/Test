from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken,AccessToken
from .models import Course, User, BuyCours
# Create your views here.

def main_page(request):
    username = None
    user = None                         
    token = request.COOKIES.get("access")
    if token:
        try:
            decoded = AccessToken(token)
            user = User.objects.get(id=decoded["user_id"])
            username = user.username
        except Exception:
            pass

    courses = Course.objects.all()

    user_courses = []
    bought_ids = []
    if user is not None:
        user_courses = BuyCours.objects.filter(user=user).select_related("course")
        bought_ids = list(user_courses.values_list("course_id", flat=True))

    return render(request, "app/main.html", {
        "courses": courses,
        "username": username,
        "user_courses": user_courses,  
        "bought_ids": bought_ids,      
    })

def login_page(request):
    if request.method == 'POST':
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)
        refresh = RefreshToken.for_user(user)

        response = redirect('main_page')

        response.set_cookie("access", str(refresh.access_token), httponly=True)
        return response
    return render(request, "app/login.html")

def register_page(request):
    if request.method == 'POST':
        username = request.POST.get("username")
        password = request.POST.get("password")
        User.objects.create_user(username=username, password=password)
        return redirect('login_page')
    return render(request, "app/register.html")

def buy_course(request, pk):
    course = get_object_or_404(Course, pk=pk)

    token = request.COOKIES.get("access")
    if not token:
        return redirect("login_page")

    try:
        decoded = AccessToken(token)
        user = User.objects.get(id=decoded["user_id"])
    except Exception:
        return redirect("login_page")

    if BuyCours.objects.filter(user=user, course=course).exists():
        return redirect("main_page")

    BuyCours.objects.create(user=user, course=course)
        
    return redirect("main_page")

def cancel_purchase(request, pk):

    course = get_object_or_404(Course, pk=pk)

    token = request.COOKIES.get("access")
    if not token:
        return redirect("login_page")

    try:
        decoded = AccessToken(token)
        user_id = decoded["user_id"]
        user = User.objects.get(id=user_id)
    except Exception:
        return redirect("login_page")

    BuyCours.objects.filter(user=user, course=course).delete()
    return redirect("main_page")