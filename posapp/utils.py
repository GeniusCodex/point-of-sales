from .models import Sale, Product
from django.core.exceptions import PermissionDenied

def get_current_sale(request):
    sale_id = request.session.get("sale_id")

    if sale_id:
        try:
            return Sale.objects.get(id=sale_id, is_active=True)
        except Sale.DoesNotExist:
            pass

    sale = Sale.objects.create(business=request.user.business, cashier=request.user, is_active=True)
    request.session["sale_id"] = sale.id
    return sale


def role_required(allowed_roles):
    def decorator(view_func):
        def wrapper(request, *args, **kwargs):
            if not hasattr(request.user, 'role'):
                raise PermissionDenied
            
            if request.user.role not in allowed_roles:
                raise PermissionDenied
            
            return view_func(request, *args, **kwargs)
        
        return wrapper
    return decorator

