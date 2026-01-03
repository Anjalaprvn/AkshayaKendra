from django.core.management.base import BaseCommand
from django.utils import timezone
from login.models import Login
from staff.models import Staff


class Command(BaseCommand):
    help = 'Create default admin user with username "admin" and password "admin"'

    def handle(self, *args, **options):
        # Check if admin user already exists
        admin_login = Login.objects.filter(username='admin', type='admin').first()
        
        if admin_login:
            self.stdout.write(
                self.style.WARNING('Admin user already exists!')
            )
            # Display admin details
            staff = Staff.objects.filter(staff_id=admin_login.u_id).first()
            if staff:
                self.stdout.write(
                    self.style.SUCCESS(
                        f'Username: admin\n'
                        f'Password: admin\n'
                        f'Name: {staff.firstname} {staff.lastname}\n'
                        f'Email: {staff.email}'
                    )
                )
            return

        # Create admin staff record
        admin_staff = Staff.objects.create(
            firstname='Admin',
            lastname='User',
            qualification='System Administrator',
            gender='Other',
            email='admin@akshaya.com',
            joining_date=timezone.now(),
            dob=timezone.now().replace(year=1990),
            mobile='0000000000'
        )

        # Create admin login record
        admin_login = Login.objects.create(
            username='admin',
            password='admin',
            type='admin',
            u_id=str(admin_staff.staff_id)
        )

        self.stdout.write(
            self.style.SUCCESS(
                '\n✓ Default admin user created successfully!\n\n'
                '━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n'
                '  Username: admin\n'
                '  Password: admin\n'
                '  Type: admin\n'
                '━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n'
            )
        )
