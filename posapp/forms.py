from django import forms
from .models import Product, Category

class ProductForm(forms.ModelForm):
    name = forms.CharField(widget=forms.TextInput(attrs={"placeholder": "e.g. Coca-Cola 500ml", "class": "w-full rounded-xl border border-gray-300 px-4 py-3 focus:border-indigo-500 focus:ring-2 focus:ring-indigo-200"}), max_length=255, required=True)
    barcode = forms.CharField(widget=forms.TextInput(attrs={"placeholder": "e.g. COLA-500 or 5449000000996", "class": "w-full rounded-xl border border-gray-300 px-4 py-3 focus:border-indigo-500 focus:ring-2 focus:ring-indigo-200"}), max_length=255)
    category = forms.ModelChoiceField(
        queryset=Category.objects.all(),
        empty_label="Select Category",
        widget=forms.Select(
            attrs={
                "class": "w-full rounded-xl border border-gray-300 px-4 py-3 focus:border-indigo-500 focus:ring-2 focus:ring-indigo-200"
            }
        ), required=True
    )
    
    price = forms.DecimalField(
    max_digits=10,
    decimal_places=2,
    widget=forms.NumberInput(
        attrs={
            "placeholder": "Enter price (e.g. 1500)",
            "class": "w-full rounded-xl border border-gray-300 px-4 py-3 focus:border-indigo-500 focus:ring-2 focus:ring-indigo-200",
            "step": "0.01"
        }
    ), required=True
)
    stock = forms.IntegerField(
    min_value=0,
    widget=forms.NumberInput(
        attrs={
            "placeholder": "Enter stock quantity",
            "class": "w-full rounded-xl border border-gray-300 px-4 py-3 focus:border-indigo-500 focus:ring-2 focus:ring-indigo-200",
            "step": "1"
        }
    ), required=True
)
    
    low_stock_threshold = forms.IntegerField(
        min_value=0,
        initial=5,
        widget=forms.NumberInput(
            attrs={
                "placeholder": "Low stock alert level",
                "class": "w-full rounded-xl border border-gray-300 px-4 py-3"
            }
        )
    )
    image = forms.ImageField(
            required=True,
            widget=forms.ClearableFileInput(
                attrs={
                    "class": "hidden",
                    "accept": "image/*"
                }
            )
        )
    
    description = forms.CharField(widget=forms.Textarea(
        attrs={
                "placeholder": "e.g. 500ml plastic bottle, carbonated soft drink, best before 12 months from production...",
                "class": "w-full rounded-2xl border border-gray-300 px-4 py-3 focus:border-indigo-500 focus:ring-2 focus:ring-indigo-200 resize-none",
                "rows": 4
            }
    ), required=False)
    
    class Meta:
      model = Product
      fields = ['name', 'barcode', 'category', 'price', 'stock', 'low_stock_threshold', 'image', 'description']  
    