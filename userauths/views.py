from django.shortcuts import render, redirect
from userauths.models import CustomUser, Business
#from userauths.forms import UserRegisterForm
from userauths.forms import RegisterForm
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.db import IntegrityError, transaction 


# view for homepage 
def index(request):
    return render(request, "userauths/index.html")

def RegisterView(request):
    form = RegisterForm(request.POST or None)
    
    if request.method == 'POST':
        if form.is_valid():
            try:
                with transaction.atomic():
                    business = Business.objects.create(name=form.cleaned_data['business_name'])

                    user = CustomUser.objects.create_user(
                        username=form.cleaned_data['business_name'],
                        email=form.cleaned_data['email'],
                        password=form.cleaned_data['password'],
                    )
                    user.role = 'admin'
                    user.business = business
                    user.save()

                login(request, user)
                messages.success(request, "Account created successfully!")
                
                if request.user.role == "admin":
                    return redirect("posapp:admin_dashboard")

                elif request.user.role == "manager":
                    return redirect("posapp:manager_dashboard")

                elif request.user.role == "cashier":
                    return redirect("posapp:cashier_dashboard")
                

            except Exception as e:
                messages.error(request, str(e))
                
               
    else:
        form = RegisterForm()

    return render(request, "userauths/register.html", {"form": form})


def LoginViewTemp(request):
    if request.user.is_authenticated:
        messages.warning(request, "You are already logged in")
        
        if request.user.role == "admin":
            return redirect("posapp:admin_dashboard")

        elif request.user.role == "manager":
            return redirect("posapp:manager_dashboard")

        elif request.user.role == "cashier":
            return redirect("posapp:cashier_dashboard")
    
    if request.method == "POST":
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        user = authenticate(request, email=email, password=password)

        if user is not None:
            login(request, user)
            messages.success(request, "You are logged in")
            if user.role == "admin":
                return redirect("posapp:admin_dashboard")

            elif user.role == "manager":
                return redirect("posapp:manager_dashboard")

            elif user.role == "cashier":
                return redirect("posapp:cashier_dashboard")  # POS screen

            # fallback
            #return redirect("userauths:index")
        else:
            messages.error(request, "Email or password is incorrect")
            return redirect("userauths:login")
    
    return render(request, "userauths/login.html")

def LogoutView(request):
    logout(request)
    messages.success(request, "You have been logged out")
    return redirect("userauths:login")