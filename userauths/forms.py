from django import forms
from .models import CustomUser, Business

class RegisterForm(forms.Form):
    business_name = forms.CharField(widget=forms.TextInput(attrs={"placeholder": "Your Store Name", "class": "block w-full rounded-lg border-0 py-3 px-4 text-gray-900 ring-1 ring-inset ring-gray-300 placeholder:text-gray-400 focus:ring-2 focus:ring-inset focus:ring-indigo-600 sm:text-sm sm:leading-6 transition-all duration-200"}), max_length=255, required=True)
    email = forms.EmailField(widget=forms.TextInput(attrs={"placeholder": "hello@yourstore.com", "class": "block w-full rounded-lg border-0 py-3 px-4 text-gray-900 ring-1 ring-inset ring-gray-300 placeholder:text-gray-400 focus:ring-2 focus:ring-inset focus:ring-indigo-600 sm:text-sm sm:leading-6 transition-all duration-200"}), required=True)
    password = forms.CharField(widget=forms.PasswordInput(attrs={"placeholder": "••••••••", "class": "block w-full rounded-lg border-0 py-3 px-4 text-gray-900 ring-1 ring-inset ring-gray-300 placeholder:text-gray-400 focus:ring-2 focus:ring-inset focus:ring-indigo-600 sm:text-sm sm:leading-6 transition-all duration-200 pr-11"}), min_length=8, required=True)
    password_confirm = forms.CharField(widget=forms.PasswordInput(attrs={"placeholder": "••••••••", "class": "block w-full rounded-lg border-0 py-3 px-4 text-gray-900 ring-1 ring-inset ring-gray-300 placeholder:text-gray-400 focus:ring-2 focus:ring-inset focus:ring-indigo-600 sm:text-sm sm:leading-6 transition-all duration-200 pr-11"}), required=True)

    def clean_email(self):
        email = self.cleaned_data.get('email')
        
        if email and CustomUser.objects.filter(email=email).exists():
            raise forms.ValidationError("This email is already in use.")
            
        return email
    
    def clean_business_name(self):
        name = self.cleaned_data.get('business_name')
        if name and Business.objects.filter(name=name).exists():
            raise forms.ValidationError("This business name is already taken.")
        return name
    
    def clean(self):
        cleaned = super().clean()
        if cleaned.get('password') != cleaned.get('password_confirm'):
            self.add_error('password_confirm', "Passwords do not match.")
        return cleaned
    
    
class StaffCreateForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput)

    class Meta:
        model = CustomUser
        fields = ["username", "email", "role", "password"]

    def save(self, commit=True, business=None):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password"])

        if business:
            user.business = business

        if commit:
            user.save()

        return user
    
    