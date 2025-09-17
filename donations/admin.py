from django.contrib import admin
from .models import DonationCenter, DonationItem
from django.urls import path
from django.shortcuts import render, redirect
from django.contrib import messages
from django.db import transaction
import csv
import io
import os

@admin.register(DonationItem)
class DonationItemAdmin(admin.ModelAdmin):
    """
    Admin interface for managing donation items
    """
    list_display = ('name', 'category', 'is_active', 'display_order', 'created_at')
    list_filter = ('category', 'is_active', 'created_at')
    search_fields = ('name', 'description', 'condition_requirements')
    list_editable = ('is_active', 'display_order')
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('Item Information', {
            'fields': ('name', 'category', 'description')
        }),
        ('Requirements & Display', {
            'fields': ('condition_requirements', 'is_active', 'display_order')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).order_by('display_order', 'category', 'name')

@admin.register(DonationCenter)
class DonationCenterAdmin(admin.ModelAdmin):
    """
    Admin interface for managing donation centers
    """
    list_display = ('name', 'city', 'state', 'country', 'contact_phone', 'created_at')
    list_filter = ('country', 'state', 'city', 'created_at')
    search_fields = ('name', 'city', 'state', 'zip_code', 'contact_phone')
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'address', 'google_maps_link')
        }),
        ('Location', {
            'fields': ('country', 'state', 'city', 'zip_code')
        }),
        ('Contact & Operations', {
            'fields': ('contact_phone', 'timings', 'accepted_items')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    change_list_template = 'admin/donations/donationcenter/change_list.html'

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('bulk-upload/', self.admin_site.admin_view(self.bulk_upload_view), name='donations_donationcenter_bulk_upload'),
        ]
        return custom_urls + urls

    def _parse_csv(self, file_content):
        """Parse CSV content and return list of dictionaries."""
        reader = csv.DictReader(io.StringIO(file_content))
        return [row for row in reader]

    def _parse_excel(self, file_content):
        """Parse Excel content and return list of dictionaries."""
        try:
            import openpyxl
            from openpyxl import load_workbook
            
            # Save content to temporary file-like object
            workbook = load_workbook(io.BytesIO(file_content), data_only=True)
            sheet = workbook.active
            
            # Get headers from first row
            headers = []
            for cell in sheet[1]:
                headers.append(str(cell.value or '').strip())
            
            # Get data rows
            data = []
            for row in sheet.iter_rows(min_row=2):
                row_data = {}
                for i, cell in enumerate(row):
                    if i < len(headers):
                        row_data[headers[i]] = str(cell.value or '').strip()
                data.append(row_data)
            
            return data
            
        except ImportError:
            raise Exception("openpyxl library is required for Excel file processing. Please install it with: pip install openpyxl")
        except Exception as e:
            raise Exception(f"Error parsing Excel file: {e}")

    def _get_file_extension(self, filename):
        """Get file extension from filename."""
        return os.path.splitext(filename)[1].lower()

    def bulk_upload_view(self, request):
        """Handle CSV/Excel upload to replace all DonationCenter records."""
        if request.method == 'POST':
            uploaded_file = request.FILES.get('csv_file')
            if not uploaded_file:
                messages.error(request, 'Please upload a CSV or Excel file.')
                return redirect('admin:donations_donationcenter_bulk_upload')

            try:
                file_content = uploaded_file.read()
                file_extension = self._get_file_extension(uploaded_file.name)
                
                # Parse file based on extension
                if file_extension in ['.csv']:
                    data = self._parse_csv(file_content.decode('utf-8'))
                elif file_extension in ['.xlsx', '.xls']:
                    data = self._parse_excel(file_content)
                else:
                    messages.error(request, 'Unsupported file format. Please upload a CSV (.csv) or Excel (.xlsx, .xls) file.')
                    return redirect('admin:donations_donationcenter_bulk_upload')

                if not data:
                    messages.error(request, 'No data found in the uploaded file.')
                    return redirect('admin:donations_donationcenter_bulk_upload')

                required_columns = {
                    'name', 'address', 'city', 'zip_code'
                }
                
                # Check if all required columns are present
                missing = required_columns - set([c.strip() for c in data[0].keys()])
                if missing:
                    messages.error(request, f'Missing required columns: {", ".join(sorted(missing))}')
                    return redirect('admin:donations_donationcenter_bulk_upload')

                centers = []
                for row in data:
                    centers.append(DonationCenter(
                        name=(row.get('name') or '').strip(),
                        address=(row.get('address') or '').strip(),
                        google_maps_link=(row.get('google_maps_link') or '').strip(),
                        country=(row.get('country') or '').strip(),
                        state=(row.get('state') or '').strip(),
                        city=(row.get('city') or '').strip(),
                        zip_code=(row.get('zip_code') or '').strip(),
                        timings=(row.get('timings') or '').strip(),
                        contact_phone=(row.get('contact_phone') or '').strip(),
                        accepted_items=(row.get('accepted_items') or '').strip(),
                    ))

                with transaction.atomic():
                    DonationCenter.objects.all().delete()
                    DonationCenter.objects.bulk_create(centers)

                messages.success(request, f'Successfully replaced donation centers with {len(centers)} record(s) from {uploaded_file.name}.')
                return redirect('admin:donations_donationcenter_changelist')

            except Exception as e:
                messages.error(request, f'Bulk upload failed: {e}')
                return redirect('admin:donations_donationcenter_bulk_upload')

        context = dict(
            self.admin_site.each_context(request),
            opts=self.model._meta,
        )
        return render(request, 'admin/donations/donationcenter/bulk_upload.html', context) 