from django.core.management.base import BaseCommand
from login.models import Login
from staff.models import Staff


class Command(BaseCommand):
    help = 'Remove admin staff details from staff table while keeping login credentials'

    def handle(self, *args, **options):
        # Find the admin login record
        admin_login = Login.objects.filter(username='admin', type='admin').first()
        
        if not admin_login:
            self.stdout.write(
                self.style.WARNING('No admin login found!')
            )
            return
        
        # Find and delete the staff record
        staff_id = admin_login.u_id
        if staff_id:
            staff_deleted = Staff.objects.filter(staff_id=staff_id).delete()
            
            if staff_deleted[0] > 0:
                self.stdout.write(
                    self.style.SUCCESS(
                        f'\n✓ Admin staff record deleted successfully!\n'
                        f'  Staff ID: {staff_id}\n'
                        f'  Records deleted: {staff_deleted[0]}\n\n'
                        f'Note: Admin login credentials (username: admin) are still active.'
                    )
                )
            else:
                self.stdout.write(
                    self.style.WARNING('No staff record found for admin user.')
                )
        else:
            self.stdout.write(
                self.style.WARNING('Admin login exists but has no associated staff ID.')
            )
