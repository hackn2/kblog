from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Post, Comment, Employee, Category, Position


class RegisterForm(UserCreationForm):
    first_name = forms.CharField(max_length=50, required=True, label='Ism')
    last_name = forms.CharField(max_length=50, required=True, label='Familiya')
    email = forms.EmailField(required=False, label='Email')

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'auth-input'


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ['title', 'content', 'category', 'image', 'is_published']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'ap-form-control', 'placeholder': 'Post sarlavhasi...'}),
            'content': forms.Textarea(attrs={'class': 'ap-form-control', 'rows': 12, 'placeholder': 'Post matni...'}),
            'category': forms.Select(attrs={'class': 'ap-form-control'}),
            'is_published': forms.CheckboxInput(),
        }


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['name', 'body']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Ismingiz...'}),
            'body': forms.Textarea(attrs={'class': 'form-input', 'rows': 4, 'placeholder': 'Izohingiz...'}),
        }


class EmployeeForm(forms.ModelForm):
    class Meta:
        model = Employee
        fields = ['user', 'full_name', 'position', 'phone', 'telegram_id', 'bio', 'avatar', 'is_active']
        widgets = {
            'user': forms.Select(attrs={'class': 'ap-form-control'}),
            'full_name': forms.TextInput(attrs={'class': 'ap-form-control', 'placeholder': 'Ism Familiya Sharif'}),
            'position': forms.Select(attrs={'class': 'ap-form-control'}),
            'phone': forms.TextInput(attrs={'class': 'ap-form-control', 'placeholder': '+998 90 123 45 67'}),
            'telegram_id': forms.TextInput(attrs={'class': 'ap-form-control', 'placeholder': 'username (@ siz)'}),
            'bio': forms.Textarea(attrs={'class': 'ap-form-control', 'rows': 3, 'placeholder': 'Qisqacha...'}),
            'is_active': forms.CheckboxInput(),
        }


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name', 'slug', 'icon']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'ap-form-control', 'placeholder': 'Kategoriya nomi'}),
            'slug': forms.TextInput(attrs={'class': 'ap-form-control', 'placeholder': 'kategoriya-nomi', 'id': 'slug-input'}),
            'icon': forms.TextInput(attrs={'class': 'ap-form-control', 'placeholder': '📁', 'style': 'font-size:1.4rem;text-align:center'}),
        }
