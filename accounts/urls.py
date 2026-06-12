from django.urls import path
from . import views

urlpatterns = [
    path("register/", views.register_view, name="register"),
    path("login/", views.user_login, name="login"),
    path("login_page/", views.login_page, name="login_page"),  # HTML page
    path("dashboard/", views.dashboard_page, name="dashboard"),  
    path("logout/", views.logout_view, name="logout"),  
    path("register_page/", views.register_page, name="register_page"),  # HTML page

]
