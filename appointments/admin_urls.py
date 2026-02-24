from django.urls import path
from . import views
from .calendar_api import calendar_api
from .cancellation import cancel_appointment_view

urlpatterns = [
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('appointments/', views.appointment_list_view, name='appointment_list'),
    path('appointments/calendar/', views.calendar_view, name='calendar'),
    path('appointments/calendar/events/', calendar_api, name='calendar_events'),
    path('appointments/<int:pk>/', views.appointment_detail_view, name='appointment_detail'),
    path('appointments/<int:pk>/cancel/', cancel_appointment_view, name='cancel_appointment'),
]
