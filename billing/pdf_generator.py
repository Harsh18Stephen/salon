from django.http import HttpResponse, Http404
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_RIGHT, TA_CENTER, TA_LEFT
from io import BytesIO
from .models import Invoice


# ── BRAND COLOURS ─────────────────────────────────────────────────────────────
GOLD   = colors.HexColor('#c9a96e')
DARK   = colors.HexColor('#1a1a2e')
MUTED  = colors.HexColor('#7a7a8c')
WHITE  = colors.white
BLACK  = colors.HexColor('#2d2d2d')
GREEN  = colors.HexColor('#2d8653')
LIGHT  = colors.HexColor('#f8f5f0')


def generate_invoice_pdf(invoice: Invoice) -> BytesIO:
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=20*mm,
        leftMargin=20*mm,
        topMargin=15*mm,
        bottomMargin=15*mm,
    )

    styles = getSampleStyleSheet()

    # Custom styles
    style_salon_name = ParagraphStyle('SalonName', fontSize=24, textColor=GOLD,
                                       fontName='Helvetica-Bold', spaceAfter=2)
    style_tagline    = ParagraphStyle('Tagline', fontSize=9, textColor=MUTED,
                                       fontName='Helvetica', spaceAfter=0)
    style_invoice_no = ParagraphStyle('InvoiceNo', fontSize=20, textColor=DARK,
                                       fontName='Helvetica-Bold', alignment=TA_RIGHT)
    style_label      = ParagraphStyle('Label', fontSize=8, textColor=MUTED,
                                       fontName='Helvetica', spaceAfter=1)
    style_value      = ParagraphStyle('Value', fontSize=10, textColor=BLACK,
                                       fontName='Helvetica-Bold', spaceAfter=4)
    style_normal     = ParagraphStyle('Normal2', fontSize=9, textColor=BLACK,
                                       fontName='Helvetica', leading=14)
    style_total      = ParagraphStyle('Total', fontSize=14, textColor=GOLD,
                                       fontName='Helvetica-Bold', alignment=TA_RIGHT)
    style_footer     = ParagraphStyle('Footer', fontSize=8, textColor=MUTED,
                                       fontName='Helvetica', alignment=TA_CENTER)
    style_paid_badge = ParagraphStyle('PaidBadge', fontSize=11, textColor=GREEN,
                                       fontName='Helvetica-Bold', alignment=TA_RIGHT)

    appt = invoice.appointment
    customer = appt.customer
    story = []

    # ── HEADER ────────────────────────────────────────────────────────────────
    header_data = [
        [
            Paragraph('✦ Lumina', style_salon_name),
            Paragraph(f'INVOICE', style_invoice_no),
        ],
        [
            Paragraph('Premium Beauty & Wellness', style_tagline),
            Paragraph(f'<font color="#7a7a8c" size="9">INV-{invoice.pk:04d}</font>', 
                     ParagraphStyle('sub', fontSize=9, textColor=MUTED, alignment=TA_RIGHT)),
        ],
    ]
    header_table = Table(header_data, colWidths=[90*mm, 80*mm])
    header_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
    ]))
    story.append(header_table)
    story.append(Spacer(1, 3*mm))
    story.append(HRFlowable(width="100%", thickness=2, color=GOLD, spaceAfter=5*mm))

    # ── BILL TO / INVOICE DETAILS ──────────────────────────────────────────────
    bill_data = [
        [
            [
                Paragraph('BILL TO', style_label),
                Paragraph(customer.name, style_value),
                Paragraph(customer.phone, style_normal),
                Paragraph(customer.email or '', style_normal),
            ],
            [
                Paragraph('DATE', style_label),
                Paragraph(invoice.created_at.strftime('%d %B %Y'), style_value),
                Spacer(1, 4*mm),
                Paragraph('APPOINTMENT', style_label),
                Paragraph(appt.date.strftime('%d %B %Y'), style_value),
                Paragraph(f"{appt.start_time.strftime('%I:%M %p')} – {appt.end_time.strftime('%I:%M %p')}", style_normal),
            ],
            [
                Paragraph('PAYMENT STATUS', style_label),
                Paragraph(
                    '● PAID' if invoice.payment_status == 'paid' else '● PENDING',
                    ParagraphStyle('status', fontSize=11, fontName='Helvetica-Bold',
                                   textColor=GREEN if invoice.payment_status == 'paid' else colors.HexColor('#e67e22'))
                ),
                Spacer(1, 4*mm),
                Paragraph('PAYMENT METHOD', style_label),
                Paragraph(invoice.get_payment_mode_display() or '—', style_value),
            ],
        ]
    ]
    bill_table = Table(bill_data, colWidths=[60*mm, 65*mm, 45*mm])
    bill_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('BACKGROUND', (0, 0), (-1, -1), LIGHT),
        ('ROUNDEDCORNERS', [6]),
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#e8e0d5')),
        ('LEFTPADDING', (0, 0), (-1, -1), 6*mm),
        ('RIGHTPADDING', (0, 0), (-1, -1), 4*mm),
        ('TOPPADDING', (0, 0), (-1, -1), 5*mm),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5*mm),
        ('LINEAFTER', (0, 0), (1, 0), 0.5, colors.HexColor('#e8e0d5')),
    ]))
    story.append(bill_table)
    story.append(Spacer(1, 8*mm))

    # ── LINE ITEMS TABLE ───────────────────────────────────────────────────────
    item_header = ['SERVICE', 'DURATION', 'QTY', 'UNIT PRICE', 'TOTAL']
    item_row = [
        appt.service.name,
        appt.service.formatted_duration,
        '1',
        f'Rs. {appt.service.price:,.2f}',
        f'Rs. {appt.service.price:,.2f}',
    ]

    items_table = Table(
        [item_header, item_row],
        colWidths=[65*mm, 30*mm, 15*mm, 35*mm, 25*mm]
    )
    items_table.setStyle(TableStyle([
        # Header row
        ('BACKGROUND', (0, 0), (-1, 0), DARK),
        ('TEXTCOLOR', (0, 0), (-1, 0), GOLD),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 8),
        ('TOPPADDING', (0, 0), (-1, 0), 4*mm),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 4*mm),
        ('LEFTPADDING', (0, 0), (-1, 0), 4*mm),
        # Data row
        ('FONTNAME', (0, 1), (-1, 1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, 1), 10),
        ('TOPPADDING', (0, 1), (-1, 1), 4*mm),
        ('BOTTOMPADDING', (0, 1), (-1, 1), 4*mm),
        ('LEFTPADDING', (0, 1), (-1, 1), 4*mm),
        ('BACKGROUND', (0, 1), (-1, 1), WHITE),
        # Alignment
        ('ALIGN', (2, 0), (-1, -1), 'RIGHT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        # Border
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#e8e0d5')),
        ('LINEBELOW', (0, 0), (-1, 0), 0, WHITE),
    ]))
    story.append(items_table)
    story.append(Spacer(1, 4*mm))

    # ── TOTALS ─────────────────────────────────────────────────────────────────
    totals_data = []
    totals_data.append(['', 'Subtotal', f'Rs. {invoice.amount:,.2f}'])
    if invoice.discount:
        totals_data.append(['', 'Discount', f'- Rs. {invoice.discount:,.2f}'])
    totals_data.append(['', 'TOTAL DUE', f'Rs. {invoice.final_amount:,.2f}'])

    totals_table = Table(totals_data, colWidths=[100*mm, 40*mm, 30*mm])
    totals_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -2), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -2), 9),
        ('TEXTCOLOR', (0, 0), (-1, -2), MUTED),
        ('ALIGN', (1, 0), (-1, -1), 'RIGHT'),
        ('TOPPADDING', (0, 0), (-1, -1), 2),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
        # Total row
        ('FONTNAME', (1, -1), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (1, -1), (-1, -1), 13),
        ('TEXTCOLOR', (1, -1), (-1, -1), GOLD),
        ('TOPPADDING', (0, -1), (-1, -1), 4),
        ('LINEABOVE', (1, -1), (-1, -1), 1, GOLD),
    ]))
    story.append(totals_table)
    story.append(Spacer(1, 10*mm))

    # ── NOTES ──────────────────────────────────────────────────────────────────
    if invoice.notes:
        story.append(Paragraph('Notes', style_label))
        story.append(Paragraph(invoice.notes, style_normal))
        story.append(Spacer(1, 6*mm))

    # ── FOOTER ─────────────────────────────────────────────────────────────────
    story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor('#e8e0d5'), spaceAfter=4*mm))
    story.append(Paragraph(
        'Thank you for choosing Lumina Salon  •  lumina.salon  •  +91 98765 43210',
        style_footer
    ))

    doc.build(story)
    buffer.seek(0)
    return buffer


@login_required
def download_invoice_pdf(request, pk):
    invoice = get_object_or_404(
        Invoice.objects.select_related(
            'appointment__customer',
            'appointment__service',
        ),
        pk=pk
    )
    buffer = generate_invoice_pdf(invoice)
    filename = f"Lumina_Invoice_{invoice.pk:04d}_{invoice.appointment.customer.name.replace(' ', '_')}.pdf"
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    return response
