from django.urls import path 
from userauths import views

app_name = "userauths"

urlpatterns = [
    path("", views.index, name="index"),
    path("login/", views.LoginViewTemp, name="login"),
    path("logout/", views.LogoutView, name="logout"),
    path("register/", views.RegisterView, name="register"),
    
]