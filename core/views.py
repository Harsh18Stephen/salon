from django.shortcuts import render
from services.models import Service


def home_view(request):
    featured_services = Service.objects.filter(is_active=True)[:6]
    return render(request, 'core/home.html', {
        'featured_services': featured_services,
    })


def services_view(request):
    services = Service.objects.filter(is_active=True)
    return render(request, 'core/services.html', {
        'services': services,
    })
