from django.shortcuts import render, get_object_or_404, redirect
from .models import Product, SaleItem, Sale, Category, StockLog
from .utils import get_current_sale, role_required
from django.views.decorators.http import require_POST
from django.db import transaction
from django.http import HttpResponse
from django.urls import reverse
from django.db.models import Q, F, Sum, Count
from django.utils import timezone
from datetime import date
from django.db.models.functions import TruncDate
from datetime import timedelta
from userauths.forms import RegisterForm, StaffCreateForm
from userauths.models import CustomUser, Business
from django.contrib import messages
from posapp.forms import ProductForm
from django.contrib.auth.decorators import login_required
import json






# Create your views here.



# view for cashier dashboard
@login_required
@role_required(['cashier'])
def cashier_dashboard(request):
    #products = Product.objects.all()
    products = Product.objects.filter(business=request.user.business)
    #sale = get_current_sale(request)
    query = request.GET.get("q", "")
    category_id = request.GET.get("category")
    
    if query:
        products = products.filter(
            Q(name__icontains=query) #|
            #Q(barcode__icontains=query)
        )
        
    if category_id:
        products = products.filter(category_id=category_id)

    
    categories = Category.objects.all()
    

    products = products.order_by("name")
    if request.htmx:
        return render(request, "posapp/partials/product_grid.html", {
            "products": products
        })
    
    
    context = {
        "products":products,
        #"sale": sale,
        "query": query,
        "categories": categories

    }
    
    return render(request, "posapp/cashier_dashboard.html", context)


# view for manager dashboard
@login_required
@role_required(['manager'])
def manager_dashboard(request):
    today = timezone.now().date()
    
    total_sales_today = Sale.objects.filter(
        business=request.user.business,
        created_at__date=today,
        is_active=False
    ).count()
    
    total_low_stock = Product.objects.filter(business=request.user.business, stock__lte=F("low_stock_threshold")).count()
    

    revenue_today = Sale.objects.filter(
        business=request.user.business,
        created_at__date=today,
        is_active=False
    ).aggregate(
        total=Sum("total")
    )["total"] or 0
    
    start_date = today - timedelta(days=6)

    # Get sales grouped by date
    sales = (
        Sale.objects
        .filter(
            business=request.user.business,
            created_at__date__gte=start_date,
            is_active=False
        )
        .annotate(date=TruncDate("created_at"))
        .values("date")
        .annotate(total=Sum("total"))
    )

    # Convert to dictionary {date: total}
    sales_dict = {sale["date"]: sale["total"] for sale in sales}

    labels = []
    data = []

    # Force exactly 7 days
    for i in range(7):
        day = start_date + timedelta(days=i)
        labels.append(day.strftime("%a"))  # Mon, Tue, Wed
        data.append(float(sales_dict.get(day, 0)))
        
    
    cashier_performance = (
        Sale.objects
        .filter(
            business=request.user.business,
            created_at__date=today,
            is_active=False
        )
        .values(
            "cashier__username"
        )
        .annotate(
            revenue=Sum("total"),
            orders=Count("id")
        )
        .order_by("-revenue")
    )
    
    top_products = (
        SaleItem.objects
        .filter(
            sale__business=request.user.business,
            sale__created_at__date=today,
            sale__is_active=False
        )
        .values("product__name")
        .annotate(
            total_sold=Sum("quantity"),
            total_price=Sum("product__price") * Sum("quantity") 
        )
        .order_by("-total_sold")[:5]
    )

    logs = StockLog.objects.all().order_by("-created_at")
    
    context = {
        'total_sales_today': total_sales_today,
        'revenue_today': revenue_today,
        'total_low_stock': total_low_stock,
        'cashier_performance': cashier_performance,
        'logs': logs,
        'top_products': top_products,
        "labels": json.dumps(labels),
        "data": json.dumps(data),
    }
    return render(request, "posapp/manager_dashboard.html", context)


# views for admin dashboard
@login_required
@role_required(['admin'])
def admin_dashboard(request):
    today = timezone.now().date()
    now = timezone.now()
    revenue = Sale.objects.filter(business=request.user.business, created_at__month=now.month, is_active=False).aggregate(total=Sum("total"))["total"] or 0
    total_users = CustomUser.objects.all().count()
    total_managers = CustomUser.objects.filter(role="manager").count()
    total_cashiers = CustomUser.objects.filter(role="cashier").count()


    context = {
        'revenue': revenue,
        'total_users': total_users,
        'total_managers': total_managers,
        'total_cashiers': total_cashiers,
        
    }
    return render(request, "posapp/admin_dashboard.html", context)

# views for adding of products
@login_required
@role_required(['manager', 'admin'])
def add_product(request):
    form = ProductForm()
    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save(commit=False)
            product.business = request.user.business
            product.save()
            
            """add_product = Product.objects.create(
                business=request.user.business,
                name = form.cleaned_data['product_name'],
                barcode = form.cleaned_data['barcode'],
                category = form.cleaned_data['category'],
                price = form.cleaned_data['price'],
                stock = form.cleaned_data['stock'],
                low_stock_threshold = form.cleaned_data['low_stock_threshold'],
                image = form.cleaned_data.get('image'),
                description = form.cleaned_data['description']
            )
            add_product.save()"""
            return redirect("posapp:product_management")
            
    context = {
        'form': form
    }
    return render(request, "posapp/add_product.html", context)


# views for editing/updating of products
@login_required
@role_required(['manager', 'admin'])
def update_product(request, p_id):
    product = Product.objects.get(id=p_id)
    form = ProductForm(instance=product)
    
    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            """product = form.save(commit=False)
            product.business = request.user.business
            product.save()"""
    
    context = {
        'form': form
    }
    return render(request, "posapp/update_product.html", context)

# views for deleting products
@login_required
@role_required(['manager', 'admin'])
def delete_product(request, p_id):
    product = Product.objects.get(id=p_id)
    product.delete()
    return redirect("posapp:product_management")


# views for admin and manager product management
@login_required
@role_required(['manager', 'admin'])
def product_management(request):
    products = Product.objects.filter(business=request.user.business)
    query = request.GET.get("q", "")
    if query:
        products = products.filter(
            Q(name__icontains=query) #|
            #Q(barcode__icontains=query)
        )
    
    products = products.order_by("name")
    if request.htmx:
        return render(request, "posapp/partials/product_management_table.html", {
            "products": products
        })
    
    context = {
        'products':products,
        'query': query,
    }
    return render(request, "posapp/product_management.html", context)


# view for cashier to add to cart
@login_required
@role_required(['cashier'])
def add_to_cart(request, product_id):
    sale = get_current_sale(request)
    product = get_object_or_404(Product, id=product_id)

    item, created = SaleItem.objects.get_or_create(
        sale=sale,
        product=product,
        defaults={"quantity": 1}
    )

    if not created:
        if item.quantity < product.stock:
            item.quantity += 1
            item.save()
        else:
            return HttpResponse("Out of stock", status=400)
        
    sale.refresh_totals()

    return render(request, "posapp/partials/cart.html", {"sale": sale})


# view for cashier to update cart
@login_required
@role_required(['cashier'])
def cart_update(request, item_id):
    sale = get_current_sale(request)
    item = get_object_or_404(SaleItem, id=item_id, sale=sale)

    action = request.POST.get("action")

    if action == "increase":
        item.quantity += 1
    elif action == "decrease" and item.quantity > 1:
        item.quantity -= 1

    item.save()
    sale.refresh_totals()

    return render(request, "posapp/partials/cart.html", {"sale": sale})


# view for cashier to remove item for cart 
@login_required
@role_required(['cashier'])
@require_POST
def cart_remove(request, item_id):
    sale = get_current_sale(request)

    item = get_object_or_404(
        SaleItem,
        id=item_id,
        sale=sale
    )

    item.delete()
    sale.refresh_totals()
    return render(
        request,
        "posapp/partials/cart.html",
        {"sale": sale}
    )


# view for checkout
@login_required
@role_required(['cashier'])     
@require_POST
@transaction.atomic
def checkout(request, method):
    sale = get_current_sale(request)

    if not sale.items.exists():
        return HttpResponse(status=400)

    for item in sale.items.select_related("product"):
        if item.quantity > item.product.stock:
            return HttpResponse("Insufficient stock", status=400)

    # Reduce stock
    for item in sale.items.select_related("product"):
        product = item.product
        product.stock -= item.quantity
        product.save(update_fields=["stock"])
        
        StockLog.objects.create(
        product=product,
        quantity=item.quantity,
        change_type="out",
        created_by=request.user,
        note=f"Product sold • #INV-{sale.id}"
        )
    
    # Lock sale
    sale.is_active = False
    sale.payment_method = method
    sale.save(update_fields=["is_active", "payment_method"])

    

    # Clear session
    request.session.pop("sale_id", None)

    response = HttpResponse()
    response["HX-Redirect"] = reverse("posapp:receipt", args=[sale.id])
    return response

# view for receipt
@login_required
@role_required(['manager', 'admin', 'cashier'])
def receipt(request, sale_id):
    sale = get_object_or_404(
        Sale.objects.prefetch_related("items__product"),
        id=sale_id
    )
    return render(request, "posapp/receipt.html", {"sale": sale})


# view to list all users in the business
@login_required
@role_required(['manager', 'admin'])
def users_roles(request):
    staff = CustomUser.objects.filter(business=request.user.business).exclude(role='admin')
    context = {
        'staff': staff
    }
    return render(request, "posapp/users_roles.html", context)


# view for admin to create users
@login_required
@role_required(['admin'])
def add_users(request):
    form = StaffCreateForm(request.POST or None)
    if request.method == "POST":
        if form.is_valid():

            user = form.save(business=request.user.business)

            messages.success(request, "Staff account created.")
            return redirect("posapp:manager_dashboard")

    context = {
        'form': form,
    }
    return render(request, "posapp/add_users.html", context)

# view for all stock
@login_required
@role_required(['manager', 'admin'])
def stock(request):
    products = Product.objects.filter(business=request.user.business)
    query = request.GET.get("q", "")
    if query:
        products = products.filter(
            Q(name__icontains=query) #|
            #Q(barcode__icontains=query)
        )

    products = products.order_by("name")
    if request.htmx:
        return render(request, "posapp/partials/stock_product_grid.html", {
            "products": products
        })
        
    context = {
        'products': products,
        'query': query,
    }
    return render(request, "posapp/stock.html", context)

# views to add to stock for both admin and manager
@login_required
@role_required(['manager', 'admin'])
def add_stock(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    request.session["product_id"] = product_id
    return render(request, "posapp/partials/stock_cart.html", {"product": product})


# view to save stock added
@login_required
@role_required(['manager', 'admin'])
def save_stock(request):
    if request.method == "POST":
        product_id = request.POST.get("product_id")
        quantity = int(request.POST.get("quantity"))
        if quantity <= 0:
            messages.error(request, "Invalid quantity.")
            return redirect("posapp:stock")

        product = Product.objects.get(id=product_id)

        product.stock += quantity
        product.save()
        
        
        # loging stock 
        StockLog.objects.create(
            product=product,
            quantity=quantity,
            change_type="in",
            created_by=request.user,
            note="Manual stock addition"
        )


        messages.success(request, "Stock updated successfully.")

    return redirect("posapp:stock")


# view for all inventory
@login_required
@role_required(['manager', 'admin'])
def view_inventory(request):
    products = Product.objects.filter(business=request.user.business)
    query = request.GET.get("q", "")
    if query:
        products = products.filter(
            Q(name__icontains=query) #|
            #Q(barcode__icontains=query)
        )
    
    products = products.order_by("name")
    if request.htmx:
        return render(request, "posapp/partials/product_table.html", {
            "products": products
        })
    
    context ={
        'products': products,
        'query': query
    }
    
    return render(request, "posapp/view_inventory.html", context) 

# view for all sales/ orders
@login_required
@role_required(['manager', 'admin'])
def view_orders(request):
    orders = (
        Sale.objects
        .filter(is_active=False, business=request.user.business,)
        .order_by("-created_at")
    )
    
    context = {
        'orders': orders
    }
    
    return render(request, "posapp/view_orders.html", context)


# view for all reports admin view
@login_required
@role_required(['manager', 'admin'])
def view_reports(request):
    today = timezone.now().date()
    start_of_month = today.replace(day=1)

    top_products = (
        SaleItem.objects
        .filter(
            sale__business=request.user.business,
            sale__created_at__date__gte=start_of_month,
            sale__created_at__date__lte=today,
            sale__is_active=False
        )
        .values("product__name")
        .annotate(
            total_sold=Sum("quantity"),
            total_price=Sum(F("quantity") * F("product__price"))

        )
        .order_by("-total_sold")[:5]
    )
    
    
    cashier_performance = (
        Sale.objects
        .filter(
            business=request.user.business,
            created_at__date__gte=start_of_month,
            created_at__date__lte=today,
            is_active=False
        )
        .values(
            "cashier__username"
        )
        .annotate(
            revenue=Sum("total"),
            orders=Count("id")
        )
        .order_by("-revenue")
    )
    
    
    # Daily revenue aggregation
    daily_sales = (
        Sale.objects
        .filter(
            created_at__date__gte=start_of_month,
            created_at__date__lte=today,
            is_active=False,
            business=request.user.business,
        )
        .annotate(date=TruncDate("created_at"))
        .values("date")
        .annotate(total=Sum("total"))
        .order_by("date")
    )
    
    # Convert queryset to dictionary for easy lookup
    sales_dict = {
        item["date"]: float(item["total"])
        for item in daily_sales
    }


    labels = []
    data = []

    # Loop through every day of the month
    current_day = start_of_month
    while current_day <= today:
        labels.append(current_day.strftime("%b %d"))
        data.append(sales_dict.get(current_day, 0))  # default = 0
        current_day += timedelta(days=1)

    """for day in daily_sales:
        labels.append(day["date"].strftime("%b %d"))
        data.append(float(day["total"]))"""

    context = {
        "labels": json.dumps(labels),
        "data": json.dumps(data),
        "top_products":top_products,
        "cashier_performance":cashier_performance,
    }
    
    return render(request, "posapp/view_reports.html", context)


# view for all branches
def branches(request):
    
    return render(request, "posapp/branches.html")


# view for low stock dashboard
def low_stock_dashboard(request):
    products = (
        Product.objects
        .filter(business=request.user.business, stock__lte=F("low_stock_threshold"))
        .order_by("stock")
    )

    return render(request, "posapp/low_stock.html", {
        "products": products
    })


# view for all category
@login_required
@role_required(['manager', 'admin'])    
def category(request):
    categories = Category.objects.all()
    
    context = {
        "categories": categories
    }
    return render(request, "posapp/category.html", context)

# view to add category 
@login_required
@role_required(['manager', 'admin'])
def add_category(request):
    if request.method == "POST":
        category_name = request.POST.get('category-name')
        add_category = Category.objects.create(
            name=category_name,
            
        )
        add_category.save()
        return redirect("posapp:category")
    
    return render(request, "posapp/add_category.html")