from django.urls import path
from . import views

urlpatterns = [
    path('customers/', views.customer_list_view, name='customer_list'),
    path('customers/<int:pk>/', views.customer_detail_view, name='customer_detail'),
]
