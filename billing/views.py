from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django import forms
from .models import Invoice


class PaymentForm(forms.Form):
    payment_mode = forms.ChoiceField(
        choices=Invoice.PaymentMode.choices,
        label="Payment Method"
    )


@login_required
def invoice_list_view(request):
    invoices = Invoice.objects.select_related(
        'appointment__customer', 'appointment__service'
    ).all()
    return render(request, 'billing/invoice_list.html', {'invoices': invoices})


@login_required
def invoice_detail_view(request, pk):
    invoice = get_object_or_404(
        Invoice.objects.select_related(
            'appointment__customer', 'appointment__service'
        ),
        pk=pk
    )
    return render(request, 'billing/invoice_detail.html', {'invoice': invoice})


@login_required
def invoice_pay_view(request, pk):
    invoice = get_object_or_404(Invoice, pk=pk)

    if invoice.payment_status == Invoice.PaymentStatus.PAID:
        messages.info(request, "This invoice is already paid.")
        return redirect('invoice_detail', pk=pk)

    form = PaymentForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        invoice.mark_paid(mode=form.cleaned_data['payment_mode'])
        messages.success(request, f"Payment of ₹{invoice.final_amount} recorded successfully.")
        return redirect('invoice_detail', pk=pk)

    return render(request, 'billing/invoice_pay.html', {
        'invoice': invoice,
        'form': form,
    })
