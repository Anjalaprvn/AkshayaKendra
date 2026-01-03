from django.core.management.base import BaseCommand
from django.db import connection
from django.apps import apps


class Command(BaseCommand):
    help = 'Clear all data from the database while preserving schema'

    def add_arguments(self, parser):
        parser.add_argument(
            '--confirm',
            action='store_true',
            help='Confirm that you want to delete all data',
        )

    def handle(self, *args, **options):
        if not options['confirm']:
            self.stdout.write(
                self.style.WARNING(
                    'This will DELETE ALL DATA from the database!\n'
                    'Run with --confirm flag to proceed: python manage.py clear_database --confirm'
                )
            )
            return

        self.stdout.write(self.style.WARNING('Starting database clear operation...'))

        # Disable foreign key checks temporarily
        with connection.cursor() as cursor:
            cursor.execute('SET FOREIGN_KEY_CHECKS = 0;')

        deleted_count = 0
        
        # Get all models from all apps
        all_models = apps.get_models()
        
        # Define the order to delete (dependencies first)
        # This helps avoid foreign key issues
        model_order = [
            'RequestDocuments',
            'OutputDocument',
            'AcceptedService',
            'RequestedService',
            'RequiredDocument',
            'Service',
            'Payment',
            'Feedback',
            'Document',
            'Staff',
            'User',
        ]
        
        # Delete in specified order first
        for model_name in model_order:
            for model in all_models:
                if model.__name__ == model_name:
                    count = model.objects.count()
                    if count > 0:
                        model.objects.all().delete()
                        deleted_count += count
                        self.stdout.write(
                            self.style.SUCCESS(f'Deleted {count} records from {model.__name__}')
                        )
                    break
        
        # Delete from any remaining models not in the specified order
        for model in all_models:
            if model.__name__ not in model_order:
                # Skip Django's internal models
                if model._meta.app_label not in ['contenttypes', 'auth', 'admin', 'sessions']:
                    count = model.objects.count()
                    if count > 0:
                        try:
                            model.objects.all().delete()
                            deleted_count += count
                            self.stdout.write(
                                self.style.SUCCESS(f'Deleted {count} records from {model.__name__}')
                            )
                        except Exception as e:
                            self.stdout.write(
                                self.style.ERROR(f'Error deleting from {model.__name__}: {str(e)}')
                            )

        # Re-enable foreign key checks
        with connection.cursor() as cursor:
            cursor.execute('SET FOREIGN_KEY_CHECKS = 1;')

        self.stdout.write(
            self.style.SUCCESS(
                f'\n✓ Database cleared successfully!\n'
                f'Total records deleted: {deleted_count}'
            )
        )
