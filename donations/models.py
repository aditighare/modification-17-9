from django.db import models

class DonationCenter(models.Model):
    """
    Model representing a donation center with all necessary information
    for users to find and contact donation centers.
    """
    # Mandatory fields
    name = models.CharField(max_length=200, help_text="Name of the donation center")
    address = models.TextField(help_text="Physical address of the donation center")
    city = models.CharField(max_length=100, help_text="City where the center is located")
    state = models.CharField(max_length=100, blank=True, null=True, help_text="State/Province where the center is located")
    zip_code = models.CharField(max_length=20, help_text="ZIP/Postal code")
    
    # Optional fields
    google_maps_link = models.URLField(blank=True, null=True, help_text="Google Maps link for navigation")
    country = models.CharField(max_length=100, blank=True, null=True, help_text="Country where the center is located")
    timings = models.CharField(max_length=200, blank=True, null=True, help_text="Operating hours of the donation center")
    contact_phone = models.CharField(max_length=20, blank=True, null=True, help_text="Contact phone number")
    accepted_items = models.TextField(blank=True, null=True, help_text="List of items accepted for donation")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Donation Center"
        verbose_name_plural = "Donation Centers"
        ordering = ['city', 'name']
        
    def __str__(self):
        return f"{self.name} - {self.city}, {self.state or ''}{', ' + self.country if self.country else ''}"
    
    def get_formatted_address(self):
        """Return formatted address for display"""
        state_part = f", {self.state}" if self.state else ""
        country_part = f", {self.country}" if self.country else ""
        return f"{self.address}, {self.city}{state_part}, {self.zip_code}{country_part}"


class DonationItem(models.Model):
    """
    Model representing items that can be donated
    """
    CATEGORY_CHOICES = [
        ('clothing', 'Clothing & Textiles'),
        ('electronics', 'Electronics'),
        ('household', 'Household Items'),
        ('books', 'Books & Media'),
        ('toys', 'Toys & Games'),
        ('furniture', 'Furniture'),
        ('medical', 'Medical Equipment'),
        ('food', 'Food Items'),
        ('other', 'Other'),
    ]
    
    name = models.CharField(max_length=200, help_text="Name of the donation item")
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='other', help_text="Category of the item")
    description = models.TextField(blank=True, null=True, help_text="Description of the item")
    condition_requirements = models.TextField(blank=True, null=True, help_text="Required condition for donation (e.g., 'Must be in good working condition')")
    is_active = models.BooleanField(default=True, help_text="Whether this item is currently accepted for donation")
    display_order = models.IntegerField(default=0, help_text="Order to display items (lower numbers first)")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Donation Item"
        verbose_name_plural = "Donation Items"
        ordering = ['display_order', 'category', 'name']
    
    def __str__(self):
        return f"{self.name} ({self.get_category_display()})" 