from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.contrib.auth import authenticate, login
from django.contrib.auth.hashers import make_password
from .models import CustomUser
import json
from django.shortcuts import render
from django.shortcuts import redirect
from django.contrib.auth import logout
from django.contrib import messages


def login_page(request):
    return render(request, 'login.html')

def register_page(request):
    return render(request, 'register.html')

def dashboard_page(request):
    return render(request, 'dashboard.html')

def logout_view(request):
    logout(request)
    return redirect('login_page')


def register_view(request):
    if request.method == "POST":
        # JSON fetch ya form dono handle kar sakte hain
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        organization_name = request.POST.get("organization_name", "")

        if not all([username, email, password]):
            return render(request, 'register.html', {'error': 'All fields are required.'})

        if CustomUser.objects.filter(username=username).exists():
            return render(request, 'register.html', {'error': 'Username already exists.'})

        user = CustomUser.objects.create(
            username=username,
            email=email,
            password=make_password(password),
            role='admin',
            organization_name=organization_name
        )

        login(request, user)  # automatically login after register
        return redirect('dashboard')  # redirect to dashboard

    return render(request, 'register.html')



# @csrf_exempt
# @require_http_methods(["POST"])
# def register(request):
#     """
#     Register a new application-level admin user.
#     """
#     try:
#         data = json.loads(request.body.decode("utf-8"))
#         username = data.get("username")
#         password = data.get("password")
#         email = data.get("email")
#         role = data.get("role", "admin")
#         organization_name = data.get("organization_name", "")

#         if not all([username, password, email]):
#             return JsonResponse({"error": "Username, password, and email are required."}, status=400)

#         if CustomUser.objects.filter(username=username).exists():
#             return JsonResponse({"error": "Username already exists."}, status=400)

#         user = CustomUser.objects.create(
#             username=username,
#             email=email,
#             password=make_password(password),
#             role=role,
#             organization_name=organization_name,
#         )

#         return JsonResponse({
#             "message": "User created successfully.",
#             "user": {
#                 "id": user.id,
#                 "username": user.username,
#                 "email": user.email,
#                 "role": user.role,
#                 "organization_name": user.organization_name
#             }
#         }, status=201)

#     except json.JSONDecodeError:
#         return JsonResponse({"error": "Invalid JSON."}, status=400)
#     except Exception as e:
#         return JsonResponse({"error": str(e)}, status=500)



def user_login(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect("dashboard")  # apni dashboard view ka name yahan likho
        else:
            messages.error(request, "Invalid username or password.")
            return redirect("login")

    return render(request, "login.html")

# @csrf_exempt
# @require_http_methods(["POST"])
# def user_login(request):
#     """
#     Login a user and start session.
#     """
#     try:
#         data = json.loads(request.body.decode("utf-8"))
#         username = data.get("username")
#         password = data.get("password")

#         if not all([username, password]):
#             return JsonResponse({"error": "Username and password are required."}, status=400)

#         user = authenticate(username=username, password=password)

#         if user is not None:
#             login(request, user)  # session-based login
#             return JsonResponse({
#                 "message": "Login successful.",
#                 "user": {
#                     "id": user.id,
#                     "username": user.username,
#                     "email": user.email,
#                     "role": user.role,
#                     "organization_name": user.organization_name
#                 }
#             })
#         else:
#             return JsonResponse({"error": "Invalid username or password."}, status=401)

#     except json.JSONDecodeError:
#         return JsonResponse({"error": "Invalid JSON."}, status=400)
#     except Exception as e:
#         return JsonResponse({"error": str(e)}, status=500)
