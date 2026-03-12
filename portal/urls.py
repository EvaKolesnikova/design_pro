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
    path('staff/dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('staff/request/<int:pk>/status/', views.update_request_status, name='request_status'),
    path('staff/category/create/', views.CategoryCreate.as_view(), name='category_create'),
    path('staff/category/<int:pk>/update/', views.CategoryUpdate.as_view(), name='category_update'),
    path('staff/category/<int:pk>/delete/', views.CategoryDelete.as_view(), name='category_delete'),
]
