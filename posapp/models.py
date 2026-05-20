from django.db import models
from userauths.models import Business, CustomUser

# Create your models here.

# models for product category
class Category(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


# models for product
class Product(models.Model):
    name = models.CharField(max_length=200)
    business = models.ForeignKey(Business, on_delete=models.CASCADE)
    barcode = models.CharField(max_length=50, unique=True, null=True, blank=True)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True,
        blank=True,
        related_name="products"
    )
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.IntegerField()
    low_stock_threshold = models.IntegerField(default=5)
    image = models.ImageField(upload_to='products/', null=True, blank=True, default='products/default.png')
    description = models.TextField(null=True, blank=True)
    
    def is_low_stock(self):
        return self.stock <= self.low_stock_threshold

    def __str__(self):
        return self.name


# models for sale    
class Sale(models.Model):
    PAYMENT_CHOICES = [
        ("cash", "Cash"),
        ("card", "Card / POS"),
        ("transfer", "Transfer"),
    ]
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    business = models.ForeignKey(Business, on_delete=models.CASCADE)
    cashier = models.ForeignKey(
        CustomUser,
        on_delete=models.SET_NULL,
        null=True,
        related_name="sales"
    )
    
    subtotal = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )
    total = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )
    
    payment_method = models.CharField(
        max_length=20,
        choices=PAYMENT_CHOICES,
        blank=True,
        null=True
    )

    def refresh_totals(self):
        subtotal = sum(
            item.line_total 
            for item in self.items.select_related("product")
        )

        self.subtotal = subtotal
        self.total = subtotal  # for now (no discount yet)

        self.save(update_fields=["subtotal", "total"])
    
    def __str__(self):
        return f'{self.id}'


# mode for each sale item
class SaleItem(models.Model):
    sale = models.ForeignKey(Sale, related_name="items", on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField(default=1)
    
    @property
    def line_total(self):
        return self.quantity * self.product.price
    
    def __str__(self):
        return f'{self.product} - {self.quantity}'
    
# model for stock activity  
class StockLog(models.Model):

    CHANGE_TYPE = (
        ("in", "Stock In"),
        ("out", "Stock Out"),
    )

    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.IntegerField()  # + or -
    change_type = models.CharField(max_length=10, choices=CHANGE_TYPE)

    created_at = models.DateTimeField(auto_now_add=True)

    note = models.CharField(max_length=255, blank=True, null=True)

    created_by = models.ForeignKey(
        CustomUser,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    def __str__(self):
        return f"{self.product.name} ({self.quantity})"
    
