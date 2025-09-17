from django.core.management.base import BaseCommand
from django.conf import settings
import os
from datetime import datetime

try:
    import openpyxl
    from openpyxl import Workbook
except ImportError:
    openpyxl = None


class Command(BaseCommand):
    help = 'Generate a sample Excel (.xlsx) file with 15 donation center entries for bulk upload testing.'

    def add_arguments(self, parser):
        parser.add_argument('--output', type=str, default='sample_donation_centers.xlsx', help='Output filename (default: sample_donation_centers.xlsx)')

    def handle(self, *args, **options):
        if openpyxl is None:
            self.stderr.write(self.style.ERROR('openpyxl is required. Install it with: pip install openpyxl'))
            return

        filename = options['output']
        output_path = os.path.abspath(filename)

        wb = Workbook()
        ws = wb.active
        ws.title = 'DonationCenters'

        # Headers (match bulk upload expected columns)
        headers = [
            'name', 'address', 'city', 'zip_code',
            'country', 'google_maps_link', 'timings', 'contact_phone', 'accepted_items'
        ]
        ws.append(headers)

        cities = [
            ('New York', '10001', 'USA'),
            ('Los Angeles', '90210', 'USA'),
            ('Chicago', '60601', 'USA'),
            ('Houston', '77002', 'USA'),
            ('Phoenix', '85001', 'USA'),
            ('Philadelphia', '19103', 'USA'),
            ('San Antonio', '78205', 'USA'),
            ('San Diego', '92101', 'USA'),
            ('Dallas', '75201', 'USA'),
            ('San Jose', '95110', 'USA'),
            ('Austin', '78701', 'USA'),
            ('Jacksonville', '32202', 'USA'),
            ('Fort Worth', '76102', 'USA'),
            ('Columbus', '43215', 'USA'),
            ('Charlotte', '28202', 'USA'),
        ]

        for idx, (city, zip_code, country) in enumerate(cities, start=1):
            name = f"Sample Donation Center {idx}"
            address = f"{100 + idx} Main Street"
            google_maps_link = "https://maps.google.com"
            timings = "Mon-Fri: 9AM-5PM"
            contact_phone = f"+1-555-010{idx:02d}"
            accepted_items = "Clothes, Books, Toys"

            ws.append([
                name,
                address,
                city,
                zip_code,
                country,
                google_maps_link,
                timings,
                contact_phone,
                accepted_items,
            ])

        try:
            wb.save(output_path)
            self.stdout.write(self.style.SUCCESS(f'Sample Excel file generated: {output_path}'))
        except Exception as e:
            self.stderr.write(self.style.ERROR(f'Failed to save Excel file: {e}')) 