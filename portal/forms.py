from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
import datetime
from .models import Request, Category


class CustomUserCreationForm(UserCreationForm):
    username = forms.CharField(
        label='Имя пользователя',
        max_length=150,
        help_text='Требуется. 150 символов или меньше. Только буквы, цифры и @/./+/-/_.'
    )
    password1 = forms.CharField(
        label='Пароль',
        widget=forms.PasswordInput,
        help_text='Ваш пароль должен содержать как минимум 8 символов.'
    )
    password2 = forms.CharField(
        label='Подтверждение пароля',
        widget=forms.PasswordInput,
        help_text='Повторите пароль.'
    )

    class Meta:
        model = User
        fields = ['username', 'password1', 'password2']


class RequestForm(forms.ModelForm):
    class Meta:
        model = Request
        fields = ['category', 'title', 'description', 'room_plan']
        labels = {
            'category': 'Категория заявки',
            'title': 'Заголовок',
            'description': 'Описание помещения',
            'room_plan': 'План помещения',
        }
        help_texts = {
            'title': 'Придумайте краткий заголовок для вашей заявки',
            'description': 'Опишите параметры помещения и ваши пожелания',
            'room_plan': 'Загрузите файл с планом помещения (если есть)',
        }
        widgets = {
            'description': forms.Textarea(attrs={'rows': 5}),
        }


class RequestUpdateForm(forms.ModelForm):
    class Meta:
        model = Request
        fields = ['status']
        labels = {
            'status': 'Статус заявки',
        }