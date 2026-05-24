from django.urls import path
from . import views

urlpatterns = [
    # Ommaviy sahifalar
    path('', views.home, name='home'),
    path('post/<int:pk>/', views.post_detail, name='post-detail'),
    path('category/<slug:slug>/', views.category_view, name='category'),
    path('search/', views.search_view, name='search'),
    path('employees/', views.employees_view, name='employees'),

    # Auth
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register_view, name='register'),

    # Admin panel (custom)
    path('panel/', views.panel_dashboard, name='panel-dashboard'),
    path('panel/posts/', views.panel_posts, name='panel-posts'),
    path('panel/post/new/', views.panel_post_create, name='panel-post-create'),
    path('panel/post/<int:pk>/edit/', views.panel_post_edit, name='panel-post-edit'),
    path('panel/post/<int:pk>/delete/', views.panel_post_delete, name='panel-post-delete'),
    path('panel/employees/', views.panel_employees, name='panel-employees'),
    path('panel/employee/new/', views.panel_employee_create, name='panel-employee-create'),
    path('panel/employee/<int:pk>/edit/', views.panel_employee_edit, name='panel-employee-edit'),
    path('panel/employee/<int:pk>/delete/', views.panel_employee_delete, name='panel-employee-delete'),
    path('panel/categories/', views.panel_categories, name='panel-categories'),
    path('panel/category/new/', views.panel_category_create, name='panel-category-create'),
    path('panel/category/<int:pk>/delete/', views.panel_category_delete, name='panel-category-delete'),

    # Telegram
    path('telegram/webhook/', views.telegram_webhook, name='telegram-webhook'),
]
