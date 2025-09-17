from django.core.management.base import BaseCommand
from donations.models import DonationItem

class Command(BaseCommand):
    help = 'Populate sample donation items data'

    def handle(self, *args, **options):
        # Clear existing items
        DonationItem.objects.all().delete()
        
        # Sample donation items
        donation_items = [
            # Clothing & Textiles
            {'name': 'Shirts & Blouses', 'category': 'clothing', 'display_order': 1, 'condition_requirements': 'Clean and in good condition'},
            {'name': 'Pants & Jeans', 'category': 'clothing', 'display_order': 2, 'condition_requirements': 'No tears or stains'},
            {'name': 'Dresses & Skirts', 'category': 'clothing', 'display_order': 3, 'condition_requirements': 'Clean and wearable'},
            {'name': 'Jackets & Coats', 'category': 'clothing', 'display_order': 4, 'condition_requirements': 'All zippers and buttons working'},
            {'name': 'Shoes & Footwear', 'category': 'clothing', 'display_order': 5, 'condition_requirements': 'Clean with good soles'},
            {'name': 'Blankets & Bedding', 'category': 'clothing', 'display_order': 6, 'condition_requirements': 'Clean and odor-free'},
            
            # Electronics
            {'name': 'Mobile Phones', 'category': 'electronics', 'display_order': 10, 'condition_requirements': 'Working condition with charger'},
            {'name': 'Laptops & Computers', 'category': 'electronics', 'display_order': 11, 'condition_requirements': 'Functional with power cord'},
            {'name': 'Tablets', 'category': 'electronics', 'display_order': 12, 'condition_requirements': 'Working touchscreen and charger'},
            {'name': 'Television Sets', 'category': 'electronics', 'display_order': 13, 'condition_requirements': 'Working display and remote'},
            {'name': 'Audio Equipment', 'category': 'electronics', 'display_order': 14, 'condition_requirements': 'Good sound quality'},
            
            # Household Items
            {'name': 'Kitchen Appliances', 'category': 'household', 'display_order': 20, 'condition_requirements': 'Clean and functional'},
            {'name': 'Dishes & Cookware', 'category': 'household', 'display_order': 21, 'condition_requirements': 'No chips or cracks'},
            {'name': 'Home Decor', 'category': 'household', 'display_order': 22, 'condition_requirements': 'Good condition'},
            {'name': 'Cleaning Supplies', 'category': 'household', 'display_order': 23, 'condition_requirements': 'Unopened or nearly full'},
            {'name': 'Linens & Towels', 'category': 'household', 'display_order': 24, 'condition_requirements': 'Clean and fresh'},
            
            # Books & Media
            {'name': 'Books', 'category': 'books', 'display_order': 30, 'condition_requirements': 'Pages intact and readable'},
            {'name': 'Magazines', 'category': 'books', 'display_order': 31, 'condition_requirements': 'Recent issues preferred'},
            {'name': 'DVDs & CDs', 'category': 'books', 'display_order': 32, 'condition_requirements': 'No scratches, playable'},
            {'name': 'Educational Materials', 'category': 'books', 'display_order': 33, 'condition_requirements': 'Current and relevant'},
            
            # Toys & Games
            {'name': 'Board Games', 'category': 'toys', 'display_order': 40, 'condition_requirements': 'All pieces included'},
            {'name': 'Puzzles', 'category': 'toys', 'display_order': 41, 'condition_requirements': 'No missing pieces'},
            {'name': 'Stuffed Animals', 'category': 'toys', 'display_order': 42, 'condition_requirements': 'Clean and huggable'},
            {'name': 'Educational Toys', 'category': 'toys', 'display_order': 43, 'condition_requirements': 'Safe and functional'},
            {'name': 'Sports Equipment', 'category': 'toys', 'display_order': 44, 'condition_requirements': 'Good working condition'},
            
            # Furniture
            {'name': 'Chairs', 'category': 'furniture', 'display_order': 50, 'condition_requirements': 'Stable and comfortable'},
            {'name': 'Tables', 'category': 'furniture', 'display_order': 51, 'condition_requirements': 'Sturdy and level'},
            {'name': 'Sofas & Couches', 'category': 'furniture', 'display_order': 52, 'condition_requirements': 'Clean and structurally sound'},
            {'name': 'Beds & Mattresses', 'category': 'furniture', 'display_order': 53, 'condition_requirements': 'Clean and comfortable'},
            {'name': 'Storage Units', 'category': 'furniture', 'display_order': 54, 'condition_requirements': 'Functional doors and drawers'},
            
            # Medical Equipment
            {'name': 'Wheelchairs', 'category': 'medical', 'display_order': 60, 'condition_requirements': 'Safe and functional'},
            {'name': 'Walking Aids', 'category': 'medical', 'display_order': 61, 'condition_requirements': 'Stable and secure'},
            {'name': 'Medical Supplies', 'category': 'medical', 'display_order': 62, 'condition_requirements': 'Unopened and unexpired'},
            {'name': 'Hospital Beds', 'category': 'medical', 'display_order': 63, 'condition_requirements': 'Fully functional'},
            
            # Food Items
            {'name': 'Canned Goods', 'category': 'food', 'display_order': 70, 'condition_requirements': 'Not expired, no dents'},
            {'name': 'Dry Goods', 'category': 'food', 'display_order': 71, 'condition_requirements': 'Sealed packages, not expired'},
            {'name': 'Baby Food', 'category': 'food', 'display_order': 72, 'condition_requirements': 'Unopened and not expired'},
            {'name': 'Non-perishable Items', 'category': 'food', 'display_order': 73, 'condition_requirements': 'Good expiration dates'},
            
            # Other
            {'name': 'Art Supplies', 'category': 'other', 'display_order': 80, 'condition_requirements': 'Usable condition'},
            {'name': 'Office Supplies', 'category': 'other', 'display_order': 81, 'condition_requirements': 'Functional'},
            {'name': 'Gardening Tools', 'category': 'other', 'display_order': 82, 'condition_requirements': 'Clean and sharp'},
            {'name': 'Pet Supplies', 'category': 'other', 'display_order': 83, 'condition_requirements': 'Clean and safe'},
        ]
        
        # Create donation items
        for item_data in donation_items:
            DonationItem.objects.create(**item_data)
        
        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully created {len(donation_items)} donation items!'
            )
        ) 