from django.urls import path
from . import views

urlpatterns = [
    path('', views.main_page, name='main'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('request/create/', views.create_request, name='request_create'),
    path('request/<int:pk>/delete/', views.delete_request, name='request_delete'),
    path('admin/dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin/request/<int:pk>/status/', views.change_status, name='change_status'),
    path('admin/category/create/', views.category_create, name='category_create'),
    path('admin/category/<int:pk>/delete/', views.category_delete, name='category_delete'),
]