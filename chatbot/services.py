import re
import requests
import hashlib
import hmac
import base64
from django.conf import settings
from django.db.models import Q
from twilio.rest import Client
from twilio.request_validator import RequestValidator
from .models import ChatSession, ChatMessage
from donations.models import DonationCenter, DonationItem

class ChatbotService:
    """
    Service class to handle chatbot conversation logic
    """
    
    def __init__(self):
        from . import messages as MSG
        self.greeting_message = MSG.GREETING
    
    def process_message(self, whatsapp_number, user_message):
        """
        Process incoming message and return appropriate response
        """
        # Check for reset commands first
        if self._is_reset_command(user_message):
            return self._handle_reset_command(whatsapp_number, user_message)
        
        # Check for donation items request
        if self._is_donation_items_request(user_message):
            return self._handle_donation_items_request(whatsapp_number, user_message)
        
        # Get the most recent existing session (avoid MultipleObjectsReturned)
        session = ChatSession.objects.filter(whatsapp_number=whatsapp_number).order_by('-updated_at', '-created_at').first()
        
        # Check if session is expired or doesn't exist
        if not session or session.is_expired():
            if session and session.is_expired():
                # Inform user about expiration and create new session
                session = ChatSession.create_new_session(whatsapp_number)
                
                # Save user message
                ChatMessage.objects.create(
                    session=session,
                    message_type='user',
                    content=user_message
                )
                
                response = self._handle_expired_session(session, user_message)
            else:
                # Create new session
                session = ChatSession.create_new_session(whatsapp_number)
                
                # Save user message
                ChatMessage.objects.create(
                    session=session,
                    message_type='user',
                    content=user_message
                )
                
                response = self._handle_greeting(session, user_message)
        else:
            # Extend existing session activity
            session.extend_session(minutes=15)
            
            # Save user message
            ChatMessage.objects.create(
                session=session,
                message_type='user',
                content=user_message
            )
            
            # Process based on current state
            if session.conversation_state == 'greeting':
                response = self._handle_greeting(session, user_message)
            elif session.conversation_state == 'waiting_location':
                response = self._handle_location_input(session, user_message)
            elif session.conversation_state == 'showing_donation_items':
                response = self._handle_after_donation_items(session, user_message)
            else:
                response = self._handle_location_input(session, user_message)
        
        # Save bot response
        ChatMessage.objects.create(
            session=session,
            message_type='bot',
            content=response
        )
        
        return response
    
    def _is_donation_items_request(self, message):
        """Check if message is requesting donation items list"""
        donation_keywords = [
            'donation items', 'items list', 'what can i donate', 'donate items',
            'donation list', 'items', 'what items', 'donation item'
        ]
        message_lower = message.lower().strip()
        return any(keyword in message_lower for keyword in donation_keywords)
    
    def _handle_donation_items_request(self, whatsapp_number, user_message):
        """Handle donation items list request"""
        # Get or create session
        session = ChatSession.objects.filter(whatsapp_number=whatsapp_number).order_by('-updated_at', '-created_at').first()
        
        if not session or session.is_expired():
            session = ChatSession.create_new_session(whatsapp_number)
        else:
            session.extend_session(minutes=15)
        
        # Update conversation state
        session.conversation_state = 'showing_donation_items'
        session.save()
        
        # Save user message
        ChatMessage.objects.create(
            session=session,
            message_type='user',
            content=user_message
        )
        
        # Get donation items
        donation_items = DonationItem.objects.filter(is_active=True).order_by('display_order', 'category', 'name')
        
        from . import messages as MSG
        response = MSG.DONATION_ITEMS_REQUEST
        
        # Group items by category
        current_category = None
        category_icons = {
            'clothing': '👕',
            'electronics': '📱',
            'household': '🏠',
            'books': '📚',
            'toys': '🧸',
            'furniture': '🪑',
            'medical': '🏥',
            'food': '🥫',
            'other': '📦',
        }
        
        for item in donation_items:
            if item.category != current_category:
                current_category = item.category
                category_name = item.get_category_display()
                icon = category_icons.get(item.category, '📦')
                response += f"\n{icon} **{category_name}:**\n"
            
            response += f"• {item.name}"
            if item.condition_requirements:
                response += f" ({item.condition_requirements})"
            response += "\n"
        
        response += MSG.DONATION_ITEMS_FOOTER
        
        # Save bot response
        ChatMessage.objects.create(
            session=session,
            message_type='bot',
            content=response
        )
        
        return response
    
    def _handle_after_donation_items(self, session, user_message):
        """Handle user input after showing donation items"""
        # Check if they want to search for locations
        if self._seems_like_location(user_message):
            return self._handle_location_input(session, user_message)
        
        # Check if they want donation items again
        if self._is_donation_items_request(user_message):
            return self._handle_donation_items_request(session.whatsapp_number, user_message)
        
        # Default to location search
        return self._handle_location_input(session, user_message)
    
    def _seems_like_location(self, message):
        """Check if message seems like a location query"""
        # Check for ZIP code
        if re.search(r'\b\d{5,10}\b', message):
            return True
        
        # Check for common location words
        location_words = ['city', 'zip', 'near', 'in', 'around', 'find', 'center', 'centers']
        message_lower = message.lower()
        
        # If it contains location words or is a simple word that could be a city
        if any(word in message_lower for word in location_words):
            return True
        
        # If it's a short phrase without special characters, might be a city
        clean_message = re.sub(r'[^\w\s]', '', message).strip()
        if len(clean_message.split()) <= 3 and len(clean_message) > 2:
            return True
        
        return False

    def _handle_greeting(self, session, user_message):
        """
        Handle initial greeting - always greet first regardless of user message
        """
        # Always greet the user first, regardless of what they sent
        # This ensures every user gets a proper welcome and instructions
        session.conversation_state = 'waiting_location'
        session.save()
        return self.greeting_message
    
    def _handle_location_input(self, session, user_message):
        """
        Handle location input and search for donation centers
        """
        response = self._extract_location(session, user_message)
        
        # If we successfully found donation centers, update conversation state
        if "🎉 Great! I found" in response:
            session.conversation_state = 'showing_results'
            session.save()
        
        return response
    
    def _extract_location(self, session, message):
        """
        Extract city, state, country, or ZIP code from message and search for donation centers
        """
        message = message.strip()
        
        # Check if it's a ZIP code (numbers only, 5-10 digits)
        zip_match = re.search(r'\b\d{5,10}\b', message)
        if zip_match:
            zip_code = zip_match.group()
            return self._search_donation_centers(zip_code=zip_code)
        
        # Clean the message by removing common words
        clean_message = re.sub(r'\b(city|state|country|in|near|around|find|donation|center|centers)\b', '', message, flags=re.IGNORECASE)
        clean_message = re.sub(r'[^\w\s]', '', clean_message).strip()
        
        if clean_message:
            # First try to search by state or country (for count queries)
            state_results = self._search_donation_centers(state=clean_message)
            if "There are" in state_results and "collection centers in the state of" in state_results:
                return state_results
                
            country_results = self._search_donation_centers(country=clean_message)
            if "There are" in country_results and "collection centers in" in country_results:
                return country_results
            
            # If not state/country count, search by city and track for analytics
            self._track_city_search(session, clean_message)
            return self._search_donation_centers(city=clean_message)
        
        from . import messages as MSG
        return MSG.UNKNOWN_LOCATION
    
    def _track_city_search(self, session, city):
        """Track city searches for analytics"""
        try:
            if session and city:
                session.add_searched_city(city)
        except:
            pass  # Don't fail if analytics tracking fails

    def _search_donation_centers(self, city=None, state=None, country=None, zip_code=None):
        """
        Search for donation centers based on city, state, country, or ZIP code
        """
        # Build query
        query = Q()
        if city:
            query |= Q(city__icontains=city)
        if state:
            query |= Q(state__icontains=state)
        if country:
            query |= Q(country__icontains=country)
        if zip_code:
            query |= Q(zip_code__icontains=zip_code)
        
        donation_centers = DonationCenter.objects.filter(query)
        
        # Handle state-only queries (return count message)
        if state and not city and not zip_code and not country:
            count = donation_centers.count()
            if count == 0:
                from . import messages as MSG
                return MSG.NO_RESULTS
            return f"There are {count} collection centers in the state of {state}. Please search by City or Zip to find a location closest to you."
        
        # Handle country-only queries (return count message)
        if country and not city and not zip_code and not state:
            count = donation_centers.count()
            if count == 0:
                from . import messages as MSG
                return MSG.NO_RESULTS
            return f"There are {count} collection centers in {country}. Please search by City or Zip to find a location closest to you."
        
        # Limit to 5 results for detailed listings
        donation_centers = donation_centers[:5]
        
        if not donation_centers.exists():
            from . import messages as MSG
            return MSG.NO_RESULTS
        
        # Format results for city/zip queries
        from . import messages as MSG
        response = MSG.RESULTS_HEADER.format(count=donation_centers.count())
        
        for i, center in enumerate(donation_centers, 1):
            # Format: Name + ji, Address, Phone, Clickable Google Maps link
            response += f"{i}. {center.name} ji\n"
            response += f"{center.get_formatted_address()}\n"
            if center.contact_phone:
                response += f"Ph: {center.contact_phone}\n"
            if center.google_maps_link:
                response += f"Click <{center.google_maps_link}>\n\n"
            else:
                response += "\n"
        
        from . import messages as MSG
        response += MSG.RESULTS_FOOTER
        
        return response
    
    def _is_reset_command(self, message):
        """Check if message is a reset command"""
        reset_commands = [
            'reset', 'restart', 'start over', 'new session', 'begin again',
            'clear', 'fresh start', '/reset', '/restart', '/start'
        ]
        message_lower = message.lower().strip()
        return any(cmd in message_lower for cmd in reset_commands)
    
    def _handle_reset_command(self, whatsapp_number, user_message):
        """Handle manual session reset command"""
        try:
            session = ChatSession.objects.get(whatsapp_number=whatsapp_number)
            old_reset_count = session.session_reset_count
            session.reset_session()
            
            # Save user message
            ChatMessage.objects.create(
                session=session,
                message_type='user',
                content=user_message
            )
            
            from . import messages as MSG
            response = MSG.RESET_RESPONSE_EXISTING.format(
                reset_count=session.session_reset_count,
                old_reset_count=old_reset_count,
            )
            
        except ChatSession.DoesNotExist:
            # Create new session if none exists
            session = ChatSession.create_new_session(whatsapp_number)
            
            # Save user message
            ChatMessage.objects.create(
                session=session,
                message_type='user',
                content=user_message
            )
            
            from . import messages as MSG
            response = MSG.RESET_RESPONSE_NEW
        
        # Save bot response
        ChatMessage.objects.create(
            session=session,
            message_type='bot',
            content=response
        )
        
        return response
    
    def _handle_expired_session(self, session, user_message):
        """Handle when user's session has expired"""
        time_expired = "some time ago"  # Could calculate exact time if needed
        
        from . import messages as MSG
        response = MSG.SESSION_EXPIRED.format(time_expired=time_expired)
        
        return response

class WhatsAppService:
    """
    Service class to handle Twilio WhatsApp API integration
    """
    
    def __init__(self):
        self.account_sid = settings.TWILIO_ACCOUNT_SID
        self.auth_token = settings.TWILIO_AUTH_TOKEN
        self.whatsapp_from = settings.TWILIO_WHATSAPP_FROM
        self.client = Client(self.account_sid, self.auth_token)
        self.validator = RequestValidator(self.auth_token)
    
    def send_message(self, to_number, message):
        """
        Send message via Twilio WhatsApp API
        """
        try:
            # Ensure phone number is in correct format
            if not to_number.startswith('whatsapp:'):
                # Add country code if not present
                if not to_number.startswith('+'):
                    to_number = f'+{to_number}'
                to_number = f'whatsapp:{to_number}'
            
            # Send message using Twilio
            message_instance = self.client.messages.create(
                from_=self.whatsapp_from,
                body=message,
                to=to_number
            )
            
            return {
                'success': True,
                'message_sid': message_instance.sid,
                'status': message_instance.status
            }
            
        except Exception as e:
            print(f"Error sending Twilio WhatsApp message: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def send_template_message(self, to_number, content_sid, content_variables=None):
        """
        Send template message via Twilio WhatsApp API
        """
        try:
            # Ensure phone number is in correct format
            if not to_number.startswith('whatsapp:'):
                if not to_number.startswith('+'):
                    to_number = f'+{to_number}'
                to_number = f'whatsapp:{to_number}'
            
            message_data = {
                'from_': self.whatsapp_from,
                'content_sid': content_sid,
                'to': to_number
            }
            
            if content_variables:
                message_data['content_variables'] = content_variables
            
            message_instance = self.client.messages.create(**message_data)
            
            return {
                'success': True,
                'message_sid': message_instance.sid,
                'status': message_instance.status
            }
            
        except Exception as e:
            print(f"Error sending Twilio template message: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def validate_webhook(self, url, post_data, signature):
        """
        Validate Twilio webhook signature
        """
        try:
            return self.validator.validate(url, post_data, signature)
        except Exception as e:
            print(f"Error validating Twilio webhook: {e}")
            return False
    
    def verify_webhook(self, auth_token=None):
        """
        Simple webhook verification for Twilio (optional)
        """
        if auth_token and auth_token == settings.TWILIO_WEBHOOK_AUTH_TOKEN:
            return True
        return True  # Twilio handles verification differently than Meta 