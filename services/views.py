from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django import forms
from .models import Service


class ServiceForm(forms.ModelForm):
    class Meta:
        model = Service
        fields = ['name', 'description', 'duration_minutes', 'price', 'is_active']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }


@login_required
def service_list_view(request):
    if not request.user.has_perm('services.view_service'):
        messages.error(request, "Access denied.")
        return redirect('dashboard')

    services = Service.objects.all()
    return render(request, 'services/service_list.html', {'services': services})


@login_required
def service_add_view(request):
    if not request.user.has_perm('services.add_service'):
        messages.error(request, "Only owners can add services.")
        return redirect('service_list')

    form = ServiceForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, "Service added successfully.")
        return redirect('service_list')

    return render(request, 'services/service_form.html', {'form': form, 'action': 'Add'})


@login_required
def service_edit_view(request, pk):
    if not request.user.has_perm('services.change_service'):
        messages.error(request, "Only owners can edit services.")
        return redirect('service_list')

    service = get_object_or_404(Service, pk=pk)
    form = ServiceForm(request.POST or None, instance=service)
    if form.is_valid():
        form.save()
        messages.success(request, f"'{service.name}' updated.")
        return redirect('service_list')

    return render(request, 'services/service_form.html', {
        'form': form,
        'service': service,
        'action': 'Edit'
    })


@login_required
def service_toggle_view(request, pk):
    if not request.user.has_perm('services.change_service'):
        messages.error(request, "Only owners can do this.")
        return redirect('service_list')

    service = get_object_or_404(Service, pk=pk)
    service.is_active = not service.is_active
    service.save(update_fields=['is_active'])
    status = "activated" if service.is_active else "deactivated"
    messages.success(request, f"'{service.name}' {status}.")
    return redirect('service_list')
