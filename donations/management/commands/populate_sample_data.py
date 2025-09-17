from django.core.management.base import BaseCommand
from donations.models import DonationCenter

class Command(BaseCommand):
    help = 'Populate database with sample donation center data'

    def handle(self, *args, **options):
        # Clear existing data
        DonationCenter.objects.all().delete()
        
        sample_data = [
            {
                'name': 'City Mission Center',
                'address': '123 Main Street',
                'google_maps_link': 'https://maps.google.com/?q=123+Main+Street+New+York',
                'country': 'USA',
                'city': 'New York',
                'zip_code': '10001',
                'timings': 'Mon-Fri: 9AM-5PM, Sat: 10AM-3PM',
                'contact_phone': '+1-212-555-0101',
                'accepted_items': 'Clothes, Food, Books, Electronics, Household items'
            },
            {
                'name': 'Hope & Love Foundation',
                'address': '456 Oak Avenue',
                'google_maps_link': 'https://maps.google.com/?q=456+Oak+Avenue+Los+Angeles',
                'country': 'USA',
                'city': 'Los Angeles',
                'zip_code': '90210',
                'timings': 'Mon-Sun: 8AM-6PM',
                'contact_phone': '+1-310-555-0102',
                'accepted_items': 'Clothes, Toys, Food, Medical supplies, Blankets'
            },
            {
                'name': 'Community Care Center',
                'address': '789 Pine Street',
                'google_maps_link': 'https://maps.google.com/?q=789+Pine+Street+Chicago',
                'country': 'USA',
                'city': 'Chicago',
                'zip_code': '60601',
                'timings': 'Tue-Sat: 10AM-4PM',
                'contact_phone': '+1-312-555-0103',
                'accepted_items': 'Clothes, Books, Furniture, Kitchen items'
            },
            {
                'name': 'Helping Hands Charity',
                'address': '321 Elm Drive',
                'google_maps_link': 'https://maps.google.com/?q=321+Elm+Drive+Houston',
                'country': 'USA',
                'city': 'Houston',
                'zip_code': '77001',
                'timings': 'Mon-Fri: 9AM-6PM',
                'contact_phone': '+1-713-555-0104',
                'accepted_items': 'Clothes, Food, School supplies, Sports equipment'
            },
            {
                'name': 'Phoenix Rising Center',
                'address': '654 Maple Lane',
                'google_maps_link': 'https://maps.google.com/?q=654+Maple+Lane+Phoenix',
                'country': 'USA',
                'city': 'Phoenix',
                'zip_code': '85001',
                'timings': 'Mon-Sat: 8AM-5PM',
                'contact_phone': '+1-602-555-0105',
                'accepted_items': 'Clothes, Electronics, Books, Home appliances'
            },
            {
                'name': 'Sunshine Donations',
                'address': '987 Cedar Road',
                'google_maps_link': 'https://maps.google.com/?q=987+Cedar+Road+Miami',
                'country': 'USA',
                'city': 'Miami',
                'zip_code': '33101',
                'timings': 'Daily: 9AM-7PM',
                'contact_phone': '+1-305-555-0106',
                'accepted_items': 'Clothes, Food, Beach items, Sports gear, Books'
            },
            {
                'name': 'Golden Gate Giving',
                'address': '159 Bay Street',
                'google_maps_link': 'https://maps.google.com/?q=159+Bay+Street+San+Francisco',
                'country': 'USA',
                'city': 'San Francisco',
                'zip_code': '94101',
                'timings': 'Mon-Fri: 10AM-6PM, Sat: 9AM-4PM',
                'contact_phone': '+1-415-555-0107',
                'accepted_items': 'Clothes, Tech gadgets, Books, Art supplies'
            },
            {
                'name': 'Liberty Bell Foundation',
                'address': '753 Independence Avenue',
                'google_maps_link': 'https://maps.google.com/?q=753+Independence+Avenue+Philadelphia',
                'country': 'USA',
                'city': 'Philadelphia',
                'zip_code': '19101',
                'timings': 'Tue-Sun: 9AM-5PM',
                'contact_phone': '+1-215-555-0108',
                'accepted_items': 'Clothes, Food, Historical books, Educational materials'
            },
            {
                'name': 'Desert Hearts Charity',
                'address': '852 Cactus Boulevard',
                'google_maps_link': 'https://maps.google.com/?q=852+Cactus+Boulevard+Las+Vegas',
                'country': 'USA',
                'city': 'Las Vegas',
                'zip_code': '89101',
                'timings': 'Mon-Sat: 9AM-8PM',
                'contact_phone': '+1-702-555-0109',
                'accepted_items': 'Clothes, Entertainment items, Books, Electronics'
            },
            {
                'name': 'Music City Mission',
                'address': '741 Broadway Street',
                'google_maps_link': 'https://maps.google.com/?q=741+Broadway+Street+Nashville',
                'country': 'USA',
                'city': 'Nashville',
                'zip_code': '37201',
                'timings': 'Mon-Fri: 8AM-6PM, Sat: 10AM-4PM',
                'contact_phone': '+1-615-555-0110',
                'accepted_items': 'Clothes, Musical instruments, Books, Audio equipment'
            },
            {
                'name': 'Emerald City Donations',
                'address': '963 Pike Place',
                'google_maps_link': 'https://maps.google.com/?q=963+Pike+Place+Seattle',
                'country': 'USA',
                'city': 'Seattle',
                'zip_code': '98101',
                'timings': 'Daily: 8AM-9PM',
                'contact_phone': '+1-206-555-0111',
                'accepted_items': 'Clothes, Coffee items, Books, Outdoor gear'
            },
            {
                'name': 'Lone Star Helpers',
                'address': '147 Ranch Road',
                'google_maps_link': 'https://maps.google.com/?q=147+Ranch+Road+Dallas',
                'country': 'USA',
                'city': 'Dallas',
                'zip_code': '75201',
                'timings': 'Mon-Sat: 9AM-6PM',
                'contact_phone': '+1-214-555-0112',
                'accepted_items': 'Clothes, Western wear, Books, Tools'
            },
            {
                'name': 'Rocky Mountain Relief',
                'address': '258 Mountain View Drive',
                'google_maps_link': 'https://maps.google.com/?q=258+Mountain+View+Drive+Denver',
                'country': 'USA',
                'city': 'Denver',
                'zip_code': '80201',
                'timings': 'Mon-Fri: 9AM-5PM, Sat: 10AM-3PM',
                'contact_phone': '+1-303-555-0113',
                'accepted_items': 'Clothes, Outdoor equipment, Books, Winter gear'
            },
            {
                'name': 'Motor City Giving',
                'address': '369 Auto Boulevard',
                'google_maps_link': 'https://maps.google.com/?q=369+Auto+Boulevard+Detroit',
                'country': 'USA',
                'city': 'Detroit',
                'zip_code': '48201',
                'timings': 'Tue-Sat: 10AM-5PM',
                'contact_phone': '+1-313-555-0114',
                'accepted_items': 'Clothes, Auto parts, Books, Tools, Electronics'
            },
            {
                'name': 'Steel City Support',
                'address': '951 Bridge Street',
                'google_maps_link': 'https://maps.google.com/?q=951+Bridge+Street+Pittsburgh',
                'country': 'USA',
                'city': 'Pittsburgh',
                'zip_code': '15201',
                'timings': 'Mon-Fri: 8AM-6PM',
                'contact_phone': '+1-412-555-0115',
                'accepted_items': 'Clothes, Industrial items, Books, Safety equipment'
            },
            {
                'name': 'Hub City Helpers',
                'address': '753 University Avenue',
                'google_maps_link': 'https://maps.google.com/?q=753+University+Avenue+Boston',
                'country': 'USA',
                'city': 'Boston',
                'zip_code': '02101',
                'timings': 'Mon-Sat: 9AM-7PM',
                'contact_phone': '+1-617-555-0116',
                'accepted_items': 'Clothes, Academic books, Electronics, School supplies'
            },
            {
                'name': 'Ocean Breeze Foundation',
                'address': '456 Coastal Highway',
                'google_maps_link': 'https://maps.google.com/?q=456+Coastal+Highway+San+Diego',
                'country': 'USA',
                'city': 'San Diego',
                'zip_code': '92101',
                'timings': 'Daily: 7AM-8PM',
                'contact_phone': '+1-619-555-0117',
                'accepted_items': 'Clothes, Beach items, Books, Surfing equipment'
            },
            {
                'name': 'Capital Care Center',
                'address': '789 Monument Circle',
                'google_maps_link': 'https://maps.google.com/?q=789+Monument+Circle+Washington+DC',
                'country': 'USA',
                'city': 'Washington DC',
                'zip_code': '20001',
                'timings': 'Mon-Fri: 9AM-6PM, Sat: 10AM-4PM',
                'contact_phone': '+1-202-555-0118',
                'accepted_items': 'Clothes, Political books, Electronics, Office supplies'
            },
            {
                'name': 'Sunshine State Donations',
                'address': '852 Orange Grove Lane',
                'google_maps_link': 'https://maps.google.com/?q=852+Orange+Grove+Lane+Orlando',
                'country': 'USA',
                'city': 'Orlando',
                'zip_code': '32801',
                'timings': 'Mon-Sun: 8AM-9PM',
                'contact_phone': '+1-407-555-0119',
                'accepted_items': 'Clothes, Theme park items, Books, Family games'
            },
            {
                'name': 'Twin Cities Charity',
                'address': '147 Lake Street',
                'google_maps_link': 'https://maps.google.com/?q=147+Lake+Street+Minneapolis',
                'country': 'USA',
                'city': 'Minneapolis',
                'zip_code': '55401',
                'timings': 'Mon-Sat: 9AM-6PM',
                'contact_phone': '+1-612-555-0120',
                'accepted_items': 'Clothes, Winter items, Books, Sports equipment'
            }
        ]
        
        created_count = 0
        for data in sample_data:
            donation_center = DonationCenter.objects.create(**data)
            created_count += 1
            
        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully created {created_count} donation centers!'
            )
        ) 