"""
python manage.py seed_demo

Creates superuser 'owner', staff user 'staff', and sample services.
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User, Group, Permission
from django.contrib.contenttypes.models import ContentType
from services.models import Service


SAMPLE_SERVICES = [
    {"name": "Haircut & Style",       "duration_minutes": 45, "price": 599,  "description": "Precision cut and blowout finish."},
    {"name": "Hair Colour",           "duration_minutes": 90, "price": 1999, "description": "Full head colour with premium products."},
    {"name": "Highlights",            "duration_minutes": 120,"price": 2999, "description": "Balayage or foil highlights."},
    {"name": "Keratin Treatment",     "duration_minutes": 180,"price": 4999, "description": "Smoothing and frizz control treatment."},
    {"name": "Hair Spa",              "duration_minutes": 60, "price": 999,  "description": "Deep conditioning and scalp massage."},
    {"name": "Classic Facial",        "duration_minutes": 60, "price": 1499, "description": "Cleanse, exfoliate, and hydrate."},
    {"name": "Bridal Makeup",         "duration_minutes": 120,"price": 8999, "description": "Full bridal look with trial session."},
    {"name": "Threading (Full Face)", "duration_minutes": 30, "price": 299,  "description": "Brows, upper lip, and full face."},
    {"name": "Waxing (Full Arms)",    "duration_minutes": 30, "price": 499,  "description": "Full arm waxing with soothing lotion."},
    {"name": "Manicure",              "duration_minutes": 45, "price": 699,  "description": "Classic manicure with nail shaping."},
    {"name": "Pedicure",              "duration_minutes": 60, "price": 899,  "description": "Relaxing foot soak and care."},
    {"name": "Head Massage",          "duration_minutes": 30, "price": 499,  "description": "Stress-relief scalp and shoulder massage."},
]


class Command(BaseCommand):
    help = 'Seed demo data for development'

    def handle(self, *args, **kwargs):
        # Owner (superuser)
        if not User.objects.filter(username='owner').exists():
            User.objects.create_superuser('owner', 'owner@lumina.com', 'owner123')
            self.stdout.write(self.style.SUCCESS('Created superuser: owner / owner123'))

        # Staff group with limited permissions
        staff_group, _ = Group.objects.get_or_create(name='Staff')
        staff_perms = ['view_appointment', 'change_appointment', 'view_customer', 'view_invoice', 'change_invoice']
        for app_label, codename in [('appointments', 'view_appointment'), ('appointments', 'change_appointment'),
                                     ('customers', 'view_customer'), ('billing', 'view_invoice'), ('billing', 'change_invoice')]:
            try:
                perm = Permission.objects.get(codename=codename)
                staff_group.permissions.add(perm)
            except Permission.DoesNotExist:
                pass

        if not User.objects.filter(username='staff').exists():
            staff_user = User.objects.create_user('staff', 'staff@lumina.com', 'staff123')
            staff_user.groups.add(staff_group)
            self.stdout.write(self.style.SUCCESS('Created staff user: staff / staff123'))

        # Services
        created = 0
        for svc in SAMPLE_SERVICES:
            _, new = Service.objects.get_or_create(name=svc['name'], defaults=svc)
            if new:
                created += 1
        self.stdout.write(self.style.SUCCESS(f'Created {created} services'))

        self.stdout.write(self.style.SUCCESS('\nDemo data ready!'))
        self.stdout.write('  Owner login: owner / owner123')
        self.stdout.write('  Staff login: staff / staff123')
