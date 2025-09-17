from django.db import models
from django.utils import timezone
from datetime import timedelta

class ChatSession(models.Model):
    """
    Model to track chat sessions and conversation state
    """
    CONVERSATION_STATES = [
        ('greeting', 'Greeting'),
        ('waiting_location', 'Waiting for Location'),
        ('showing_results', 'Showing Results'),
        ('showing_donation_items', 'Showing Donation Items'),
        ('completed', 'Completed'),
    ]
    
    whatsapp_number = models.CharField(max_length=20, help_text="WhatsApp phone number of user")
    conversation_state = models.CharField(
        max_length=25, 
        choices=CONVERSATION_STATES, 
        default='greeting',
        help_text="Current state of the conversation"
    )
    last_search_city = models.CharField(max_length=100, blank=True, null=True)
    last_search_zip = models.CharField(max_length=20, blank=True, null=True)
    searched_cities = models.TextField(blank=True, null=True, help_text="Comma-separated list of cities searched in this session")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    expires_at = models.DateTimeField(help_text="When this session expires", null=True, blank=True)
    session_reset_count = models.IntegerField(default=0, help_text="Number of times user has reset this session")
    
    class Meta:
        verbose_name = "Chat Session"
        verbose_name_plural = "Chat Sessions"
        ordering = ['-updated_at']
    
    def __str__(self):
        return f"Chat with {self.whatsapp_number} - {self.conversation_state}"
    
    def is_expired(self):
        """Check if the session has expired"""
        if not self.expires_at:
            return False
        return timezone.now() > self.expires_at
    
    def extend_session(self, minutes=15):
        """Extend session expiration time to 15 minutes"""
        self.expires_at = timezone.now() + timedelta(minutes=minutes)
        self.updated_at = timezone.now()
        self.save()
    
    def reset_session(self):
        """Reset session to initial state"""
        self.conversation_state = 'greeting'
        self.last_search_city = None
        self.last_search_zip = None
        self.session_reset_count += 1
        self.extend_session(minutes=15)  # Reset with 15-minute expiration
        self.save()
    
    def add_searched_city(self, city):
        """Add a city to the searched cities list for analytics"""
        if not city:
            return
        
        if self.searched_cities:
            cities = [c.strip() for c in self.searched_cities.split(',')]
            if city not in cities:
                cities.append(city)
                self.searched_cities = ', '.join(cities)
        else:
            self.searched_cities = city
        self.save()
    
    def get_time_until_expiry(self):
        """Get time remaining until session expires"""
        if not self.expires_at:
            return None
        remaining = self.expires_at - timezone.now()
        return remaining if remaining.total_seconds() > 0 else timedelta(0)
    
    @classmethod
    def create_new_session(cls, whatsapp_number):
        """Create a new session with 15-minute expiration"""
        session = cls.objects.create(
            whatsapp_number=whatsapp_number,
            conversation_state='greeting',
            expires_at=timezone.now() + timedelta(minutes=15)
        )
        return session

class ChatMessage(models.Model):
    """
    Model to store chat messages for history tracking
    """
    MESSAGE_TYPES = [
        ('user', 'User Message'),
        ('bot', 'Bot Response'),
    ]
    
    session = models.ForeignKey(ChatSession, on_delete=models.CASCADE, related_name='messages')
    message_type = models.CharField(max_length=10, choices=MESSAGE_TYPES)
    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Chat Message"
        verbose_name_plural = "Chat Messages"
        ordering = ['timestamp']
    
    def __str__(self):
        return f"{self.message_type}: {self.content[:50]}..." 