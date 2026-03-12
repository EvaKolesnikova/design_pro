from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required, user_passes_test
from django.views.generic.edit import CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from .models import Request, Category
from .forms import CustomUserCreationForm, RequestForm, RequestUpdateForm


def main_page(request):
    return render(request, 'portal/main.html')

def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('dashboard')
    else:
        form = CustomUserCreationForm()
    return render(request, 'portal/register.html', {'form': form})


def user_login(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('dashboard')
    else:
        form = AuthenticationForm()
    return render(request, 'portal/login.html', {'form': form})


def user_logout(request):
    logout(request)
    return redirect('main')


@login_required
def dashboard(request):
    if request.user.is_staff:
        return redirect('admin_dashboard')
    requests_list = Request.objects.filter(user=request.user)
    return render(request, 'portal/dashboard.html', {'requests_list': requests_list})


@login_required
def create_request(request):
    if request.method == 'POST':
        form = RequestForm(request.POST, request.FILES)
        if form.is_valid():
            new_request = form.save(commit=False)
            new_request.user = request.user
            new_request.save()
            return redirect('dashboard')
    else:
        form = RequestForm()
    return render(request, 'portal/request_form.html', {'form': form})


@login_required
def delete_request(request, pk):
    req = get_object_or_404(Request, pk=pk, user=request.user)
    if request.method == 'POST':
        req.delete()
        return redirect('dashboard')
    return render(request, 'portal/request_confirm_delete.html', {'obj': req})  # ← ← ← ИСПРАВЛЕНО


def is_admin(user):
    return user.is_staff


@user_passes_test(is_admin)
def admin_dashboard(request):
    requests_list = Request.objects.all()
    categories = Category.objects.all()
    return render(request, 'portal/admin_dashboard.html', {
        'requests_list': requests_list,
        'categories': categories
    })


@user_passes_test(is_admin)
def update_request_status(request, pk):
    req = get_object_or_404(Request, pk=pk)
    if request.method == 'POST':
        form = RequestUpdateForm(request.POST, instance=req)
        if form.is_valid():
            form.save()
            return redirect('admin_dashboard')
    else:
        form = RequestUpdateForm(instance=req)
    return render(request, 'portal/request_status_form.html', {'form': form, 'obj': req})  # ← ← ← ИСПРАВЛЕНО


class CategoryCreate(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    model = Category
    fields = ['name', 'description']
    success_url = reverse_lazy('admin_dashboard')

    def test_func(self):
        return self.request.user.is_staff


class CategoryUpdate(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Category
    fields = ['name', 'description']
    success_url = reverse_lazy('admin_dashboard')

    def test_func(self):
        return self.request.user.is_staff


class CategoryDelete(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Category
    success_url = reverse_lazy('admin_dashboard')

    def test_func(self):
        return self.request.user.is_staff
