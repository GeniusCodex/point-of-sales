from django.contrib import admin
from posapp.models import Product, Sale, SaleItem, Category, StockLog

# Register your models here.
admin.site.register(Product)
admin.site.register(Sale)
admin.site.register(SaleItem)
admin.site.register(Category)
admin.site.register(StockLog)


