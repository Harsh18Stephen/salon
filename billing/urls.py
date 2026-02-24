from django.urls import path
from . import views
from .pdf_generator import download_invoice_pdf

urlpatterns = [
    path('invoices/', views.invoice_list_view, name='invoice_list'),
    path('invoices/<int:pk>/', views.invoice_detail_view, name='invoice_detail'),
    path('invoices/<int:pk>/pay/', views.invoice_pay_view, name='invoice_pay'),
    path('invoices/<int:pk>/pdf/', download_invoice_pdf, name='invoice_pdf'),
]
