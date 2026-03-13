from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from .models import Request, Category
from .forms import CustomUserCreationForm, CustomAuthenticationForm, RequestForm, StatusChangeForm


def main_page(request):
    completed_requests = Request.objects.filter(status='completed').order_by('-created_at')[:4]
    in_progress_count = Request.objects.filter(status='in_progress').count()
    return render(request, 'portal/main.html', {
        'completed_requests': completed_requests,
        'in_progress_count': in_progress_count,
    })


def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Регистрация успешна!')
            return redirect('dashboard')
    else:
        form = CustomUserCreationForm()
    return render(request, 'portal/register.html', {'form': form})


def user_login(request):
    if request.method == 'POST':
        form = CustomAuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Добро пожаловать, {user.username}!')
            return redirect('dashboard')
    else:
        form = CustomAuthenticationForm()
    return render(request, 'portal/login.html', {'form': form})


@login_required
def user_logout(request):
    logout(request)
    messages.info(request, 'Вы вышли из системы')
    return redirect('main')


@login_required
def dashboard(request):
    if request.user.is_staff:
        return redirect('admin_dashboard')
    requests_list = Request.objects.filter(user=request.user)
    status_filter = request.GET.get('status')
    if status_filter:
        requests_list = requests_list.filter(status=status_filter)
    return render(request, 'portal/dashboard.html', {
        'requests_list': requests_list,
        'status_filter': status_filter,
        'STATUS_CHOICES': Request.STATUS_CHOICES,
    })


@login_required
def create_request(request):
    if request.method == 'POST':
        form = RequestForm(request.POST, request.FILES)
        if form.is_valid():
            new_request = form.save(commit=False)
            new_request.user = request.user
            new_request.status = 'new'
            new_request.save()
            messages.success(request, 'Заявка успешно создана!')
            return redirect('dashboard')
    else:
        form = RequestForm()
    return render(request, 'portal/request_form.html', {'form': form})


@login_required
def delete_request(request, pk):
    req = get_object_or_404(Request, pk=pk, user=request.user)
    if not req.can_be_deleted():
        messages.error(request, 'Нельзя удалить заявку, которая уже в работе или выполнена')
        return redirect('dashboard')
    if request.method == 'POST':
        req.delete()
        messages.success(request, 'Заявка удалена')
        return redirect('dashboard')
    return render(request, 'portal/request_confirm_delete.html', {'obj': req})


def is_admin(user):
    return user.is_staff


@user_passes_test(is_admin)
def admin_dashboard(request):
    requests_list = Request.objects.all().order_by('-created_at')
    categories = Category.objects.all()
    return render(request, 'portal/admin_dashboard.html', {
        'requests_list': requests_list,
        'categories': categories,
        'STATUS_CHOICES': Request.STATUS_CHOICES,
    })


@user_passes_test(is_admin)
def change_status(request, pk):
    req = get_object_or_404(Request, pk=pk)
    if request.method == 'POST':
        form = StatusChangeForm(request.POST, request.FILES, instance=req)
        if form.is_valid():
            form.save()
            messages.success(request, f'Статус изменён на "{req.get_status_display()}"')
            return redirect('admin_dashboard')
        else:
            messages.error(request, 'Исправьте ошибки в форме')
    else:
        form = StatusChangeForm(instance=req)
    return render(request, 'portal/status_change_form.html', {'form': form, 'obj': req})


@user_passes_test(is_admin)
def category_create(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        description = request.POST.get('description', '')
        if name:
            Category.objects.create(name=name, description=description)
            messages.success(request, 'Категория создана')
            return redirect('admin_dashboard')
    return render(request, 'portal/category_form.html', {'form_type': 'create'})


@user_passes_test(is_admin)
def category_delete(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if request.method == 'POST':
        Request.objects.filter(category=category).delete()
        category.delete()
        messages.success(request, 'Категория удалена')
        return redirect('admin_dashboard')
    return render(request, 'portal/category_confirm_delete.html', {'obj': category})
