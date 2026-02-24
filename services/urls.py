from django.urls import path
from . import views

urlpatterns = [
    path('services/', views.service_list_view, name='service_list'),
    path('services/add/', views.service_add_view, name='service_add'),
    path('services/edit/<int:pk>/', views.service_edit_view, name='service_edit'),
    path('services/toggle/<int:pk>/', views.service_toggle_view, name='service_toggle'),
]
