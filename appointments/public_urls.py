from django.urls import path
from . import views

urlpatterns = [
    path('book/', views.booking_view, name='book'),
    path('book/slots/', views.available_slots_api, name='available_slots'),
    path('booking/success/', views.booking_success_view, name='booking_success'),
]
