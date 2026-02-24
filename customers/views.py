from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Customer


@login_required
def customer_list_view(request):
    query = request.GET.get('q', '')
    customers = Customer.objects.all()
    if query:
        customers = customers.filter(
            name__icontains=query
        ) | customers.filter(phone__icontains=query)
    return render(request, 'customers/customer_list.html', {
        'customers': customers,
        'query': query,
    })


@login_required
def customer_detail_view(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    appointments = customer.appointments.select_related('service').order_by('-date')
    return render(request, 'customers/customer_detail.html', {
        'customer': customer,
        'appointments': appointments,
    })
