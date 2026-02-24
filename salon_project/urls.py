from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('django-admin/', admin.site.urls),
    path('', include('core.urls')),
    path('', include('accounts.urls')),
    path('', include('appointments.public_urls')),

    path('admin/', include('appointments.admin_urls')),
    path('admin/', include('services.urls')),
    path('admin/', include('customers.urls')),
    path('admin/', include('billing.urls')),
] 
+ static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
