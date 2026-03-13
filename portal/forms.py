from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User
from .models import Request
from .validators import validate_cyrillic_name, validate_latin_login


class CustomUserCreationForm(UserCreationForm):
    full_name = forms.CharField(
        label='ФИО',
        max_length=150,
        validators=[validate_cyrillic_name]
    )
    username = forms.CharField(
        label='Логин',
        max_length=150,
        validators=[validate_latin_login]
    )
    email = forms.EmailField(label='Email')
    password1 = forms.CharField(label='Пароль', widget=forms.PasswordInput)
    password2 = forms.CharField(label='Подтверждение пароля', widget=forms.PasswordInput)
    consent = forms.BooleanField(
        label='Согласие на обработку персональных данных',
        required=True,
        error_messages={'required': 'Необходимо согласие на обработку данных'}
    )

    class Meta:
        model = User
        fields = ['full_name', 'username', 'email', 'password1', 'password2', 'consent']

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        full_name = self.cleaned_data['full_name'].strip()
        parts = full_name.split(maxsplit=2)
        if len(parts) >= 2:
            user.first_name = parts[0]
            user.last_name = ' '.join(parts[1:])
        if commit:
            user.save()
        return user

class CustomAuthenticationForm(AuthenticationForm):
    username = forms.CharField(label='Логин')
    password = forms.CharField(label='Пароль', widget=forms.PasswordInput)

    error_messages = {
        'invalid_login': 'Неверный логин или пароль',
        'inactive': 'Аккаунт не активен',
    }


class RequestForm(forms.ModelForm):
    class Meta:
        model = Request
        fields = ['category', 'title', 'description', 'room_plan']
        labels = {
            'category': 'Категория',
            'title': 'Название',
            'description': 'Описание',
            'room_plan': 'План помещения',
        }
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
        }

    def clean_room_plan(self):
        file = self.cleaned_data.get('room_plan')
        if file:
            ext = file.name.split('.')[-1].lower()
            if ext not in ['jpg', 'jpeg', 'png', 'bmp']:
                raise forms.ValidationError('Допустимые форматы: jpg, jpeg, png, bmp')
        return file


class StatusChangeForm(forms.ModelForm):
    class Meta:
        model = Request
        fields = ['status', 'design_image', 'admin_comment']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk and self.instance.status == 'completed':
            self.fields['status'].disabled = True
            self.fields['design_image'].disabled = True
            self.fields['admin_comment'].disabled = True

    def clean_admin_comment(self):
        admin_comment = self.cleaned_data.get('admin_comment')
        status = self.cleaned_data.get('status')
        instance = self.instance

        if instance.status == 'new' and status == 'in_progress':
            if not admin_comment or admin_comment.strip() == '':
                raise forms.ValidationError('Для статуса "Принято в работу" необходим комментарий')

        return admin_comment

    def clean_design_image(self):
        design_image = self.cleaned_data.get('design_image')
        status = self.cleaned_data.get('status')
        instance = self.instance

        if status == 'completed':
            if not design_image and not instance.design_image:
                raise forms.ValidationError('Для статуса "Выполнено" необходимо прикрепить изображение дизайна')

        return design_image

    def clean(self):
        cleaned_data = super().clean()
        status = cleaned_data.get('status')
        instance = self.instance

        if instance.pk and instance.status == 'completed':
            if status != instance.status:
                raise forms.ValidationError('Нельзя изменить статус выполненной заявки')

        if instance.pk and instance.status == 'in_progress':
            if status == 'new':
                raise forms.ValidationError('Нельзя изменить статус с "Принято в работу" на "Новая"')

        if instance.pk and instance.status == 'completed':
            if status != 'completed':
                raise forms.ValidationError('Нельзя изменить статус выполненной заявки')

        return cleaned_data
