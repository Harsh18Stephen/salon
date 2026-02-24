from django.urls import path
from . import views

urlpatterns = [
    path('book/', views.booking_view, name='book'),
    path('book/slots/', views.available_slots_api, name='available_slots'),
    path('booking/success/', views.booking_success_view, name='booking_success'),

    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('appointments/', views.appointment_list_view, name='appointment_list'),
    path('appointments/<int:pk>/', views.appointment_detail_view, name='appointment_detail'),
]
