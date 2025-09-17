from django.contrib import admin
from django.utils import timezone
from datetime import timedelta
from django.db.models import Count
from django.contrib import messages
from django.urls import path
from django.shortcuts import render
from django.db import connection
from .models import ChatSession, ChatMessage

class ChatMessageInline(admin.TabularInline):
    model = ChatMessage
    readonly_fields = ('timestamp', 'message_type', 'content')
    extra = 0
    max_num = 10  # Limit displayed messages for performance

@admin.register(ChatSession)
class ChatSessionAdmin(admin.ModelAdmin):
    """
    Admin interface for managing chat sessions with manual cleanup controls and analytics
    """
    list_display = ('whatsapp_number', 'conversation_state', 'created_at', 'expires_at', 'session_reset_count', 'days_old', 'message_count')
    list_filter = ('conversation_state', 'created_at', 'expires_at')
    search_fields = ('whatsapp_number',)
    readonly_fields = ('created_at', 'updated_at', 'session_reset_count', 'days_old', 'message_count')
    inlines = [ChatMessageInline]
    
    actions = [
        'reset_selected_sessions', 
        'extend_selected_sessions', 
        'delete_sessions_older_than_1_day',
        'delete_sessions_older_than_2_days',
        'delete_sessions_older_than_1_week',
        'delete_expired_sessions',
        'delete_inactive_sessions'
    ]
    
    change_list_template = 'admin/chatbot/chatsession/change_list.html'
    
    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('analytics/', self.admin_site.admin_view(self.analytics_view), name='chatbot_chatsession_analytics'),
        ]
        return custom_urls + urls
    
    def analytics_view(self, request):
        """Display analytics dashboard"""
        # Total unique users (based on unique whatsapp numbers)
        total_users = ChatSession.objects.values('whatsapp_number').distinct().count()
        
        # Total sessions
        total_sessions = ChatSession.objects.count()
        
        # Active sessions (not expired)
        active_sessions = ChatSession.objects.filter(expires_at__gt=timezone.now()).count()
        
        # Top 3 most searched cities
        top_cities = self._get_top_searched_cities()
        
        # Recent activity (last 7 days)
        week_ago = timezone.now() - timedelta(days=7)
        recent_sessions = ChatSession.objects.filter(created_at__gte=week_ago).count()
        recent_users = ChatSession.objects.filter(created_at__gte=week_ago).values('whatsapp_number').distinct().count()
        
        context = {
            'title': 'Chatbot Analytics',
            'opts': self.model._meta,
            'has_view_permission': True,
            'analytics': {
                'total_users': total_users,
                'total_sessions': total_sessions,
                'active_sessions': active_sessions,
                'top_cities': top_cities,
                'recent_sessions': recent_sessions,
                'recent_users': recent_users,
            }
        }
        
        return render(request, 'admin/chatbot/chatsession/analytics.html', context)
    
    def _get_top_searched_cities(self):
        """Get top 3 most searched cities from all sessions, filtering out non-city terms"""
        # Get all searched cities from all sessions
        sessions_with_cities = ChatSession.objects.exclude(searched_cities__isnull=True).exclude(searched_cities='')
        
        city_counts = {}
        # Terms to filter out (not actual cities)
        excluded_terms = {
            'ping', 'items', 'item', 'donation', 'list', 'help', 'hi', 'hello', 'test', 
            'reset', 'restart', 'start', 'menu', 'back', 'yes', 'no', 'ok', 'okay',
            'what', 'can', 'donate', 'where', 'how', 'when', 'why', 'search',
            'find', 'center', 'centers', 'location', 'place', 'near', 'around',
            'thanks', 'thank', 'you', 'please', 'sorry', 'excuse', 'me'
        }
        
        for session in sessions_with_cities:
            if session.searched_cities:
                cities = [city.strip() for city in session.searched_cities.split(',')]
                for city in cities:
                    if city:  # Skip empty cities
                        city_lower = city.lower().strip()
                        # Filter out excluded terms and very short terms (likely not cities)
                        if (city_lower not in excluded_terms and 
                            len(city_lower) > 2 and 
                            not city_lower.isdigit() and  # Skip pure numbers
                            not any(char in city_lower for char in ['@', '#', '$', '%', '&', '*']) and  # Skip special chars
                            city_lower.replace(' ', '').isalpha()):  # Only letters and spaces
                            city_counts[city_lower] = city_counts.get(city_lower, 0) + 1
        
        # Sort by count and get top 3
        top_cities = sorted(city_counts.items(), key=lambda x: x[1], reverse=True)[:3]
        
        # Format for display (capitalize first letter of each word)
        formatted_cities = []
        for city, count in top_cities:
            formatted_city = ' '.join(word.capitalize() for word in city.split())
            formatted_cities.append({'name': formatted_city, 'count': count})
        
        return formatted_cities
    
    def get_queryset(self, request):
        """Optimize queryset with message counts"""
        return super().get_queryset(request).annotate(
            total_messages=Count('messages')
        )
    
    def days_old(self, obj):
        """Calculate how many days old the session is"""
        delta = timezone.now() - obj.created_at
        return f"{delta.days} days"
    days_old.short_description = 'Age'
    
    def message_count(self, obj):
        """Show number of messages in session"""
        if hasattr(obj, 'total_messages'):
            return obj.total_messages
        return obj.messages.count()
    message_count.short_description = 'Messages'
    message_count.admin_order_field = 'total_messages'
    
    def reset_selected_sessions(self, request, queryset):
        """Reset selected sessions to greeting state"""
        count = 0
        for session in queryset:
            if hasattr(session, 'reset_session'):
                session.reset_session()
            else:
                session.conversation_state = 'greeting'
                session.last_search_city = None
                session.last_search_zip = None
                session.extend_session(minutes=15)
            count += 1
        
        self.message_user(request, f"♻️ Successfully reset {count} session(s).", messages.SUCCESS)
    reset_selected_sessions.short_description = "♻️ Reset selected sessions"

    def extend_selected_sessions(self, request, queryset):
        """Extend selected sessions by 15 minutes"""
        count = 0
        for session in queryset:
            if hasattr(session, 'extend_session'):
                session.extend_session(minutes=15)
                count += 1
        
        self.message_user(request, f"⏱️ Successfully extended {count} session(s) by 15 minutes.", messages.SUCCESS)
    extend_selected_sessions.short_description = "⏱️ Extend selected sessions by 15 minutes"
    
    def delete_sessions_older_than_1_day(self, request, queryset):
        """Delete sessions older than 1 day - works on filtered queryset"""
        cutoff_date = timezone.now() - timedelta(days=1)
        # Filter the current queryset to only include old sessions
        old_sessions = queryset.filter(created_at__lt=cutoff_date)
        count = old_sessions.count()
        
        if count > 0:
            # Get message count before deletion
            message_count = ChatMessage.objects.filter(session__in=old_sessions).count()
            old_sessions.delete()
            self.message_user(request, f"🗑️ Successfully deleted {count} session(s) and {message_count} message(s) older than 1 day.", messages.SUCCESS)
        else:
            self.message_user(request, "No sessions older than 1 day found in current selection.", messages.INFO)
    delete_sessions_older_than_1_day.short_description = "🗑️ Delete sessions older than 1 day"
    
    def delete_sessions_older_than_2_days(self, request, queryset):
        """Delete sessions older than 2 days - works on filtered queryset"""
        cutoff_date = timezone.now() - timedelta(days=2)
        # Filter the current queryset to only include old sessions
        old_sessions = queryset.filter(created_at__lt=cutoff_date)
        count = old_sessions.count()
        
        if count > 0:
            # Get message count before deletion
            message_count = ChatMessage.objects.filter(session__in=old_sessions).count()
            old_sessions.delete()
            self.message_user(request, f"🗑️ Successfully deleted {count} session(s) and {message_count} message(s) older than 2 days.", messages.SUCCESS)
        else:
            self.message_user(request, "No sessions older than 2 days found in current selection.", messages.INFO)
    delete_sessions_older_than_2_days.short_description = "🗑️ Delete sessions older than 2 days"
    
    def delete_sessions_older_than_1_week(self, request, queryset):
        """Delete sessions older than 1 week - works on filtered queryset"""
        cutoff_date = timezone.now() - timedelta(weeks=1)
        # Filter the current queryset to only include old sessions
        old_sessions = queryset.filter(created_at__lt=cutoff_date)
        count = old_sessions.count()
        
        if count > 0:
            # Get message count before deletion
            message_count = ChatMessage.objects.filter(session__in=old_sessions).count()
            old_sessions.delete()
            self.message_user(request, f"🗑️ Successfully deleted {count} session(s) and {message_count} message(s) older than 1 week.", messages.SUCCESS)
        else:
            self.message_user(request, "No sessions older than 1 week found in current selection.", messages.INFO)
    delete_sessions_older_than_1_week.short_description = "🗑️ Delete sessions older than 1 week"
    
    def delete_expired_sessions(self, request, queryset):
        """Delete expired sessions - works on filtered queryset"""
        # Filter the current queryset to only include expired sessions
        expired_sessions = queryset.filter(expires_at__lt=timezone.now())
        count = expired_sessions.count()
        
        if count > 0:
            # Get message count before deletion
            message_count = ChatMessage.objects.filter(session__in=expired_sessions).count()
            expired_sessions.delete()
            self.message_user(request, f"⏰ Successfully deleted {count} expired session(s) and {message_count} message(s).", messages.SUCCESS)
        else:
            self.message_user(request, "No expired sessions found in current selection.", messages.INFO)
    delete_expired_sessions.short_description = "⏰ Delete expired sessions"
    
    def delete_inactive_sessions(self, request, queryset):
        """Delete sessions with no messages - works on filtered queryset"""
        # Filter the current queryset to only include inactive sessions
        inactive_sessions = queryset.annotate(msg_count=Count('messages')).filter(msg_count=0)
        count = inactive_sessions.count()
        
        if count > 0:
            inactive_sessions.delete()
            self.message_user(request, f"💤 Successfully deleted {count} inactive session(s) with no messages.", messages.SUCCESS)
        else:
            self.message_user(request, "No inactive sessions found in current selection.", messages.INFO)
    delete_inactive_sessions.short_description = "💤 Delete inactive sessions"

@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    """
    Admin interface for chat messages with manual cleanup controls
    """
    list_display = ('session_user', 'message_type', 'content_preview', 'timestamp', 'days_old')
    list_filter = ('message_type', 'timestamp', 'session__conversation_state')
    search_fields = ('content', 'session__whatsapp_number')
    readonly_fields = ('session', 'message_type', 'content', 'timestamp', 'days_old')
    
    actions = [
        'delete_messages_older_than_1_day',
        'delete_messages_older_than_2_days', 
        'delete_messages_older_than_1_week',
        'delete_user_messages',
        'delete_bot_messages'
    ]
    
    def session_user(self, obj):
        """Show the session user for easier identification"""
        return obj.session.whatsapp_number
    session_user.short_description = 'Session User'
    session_user.admin_order_field = 'session__whatsapp_number'
    
    def days_old(self, obj):
        """Calculate how many days old the message is"""
        delta = timezone.now() - obj.timestamp
        return f"{delta.days} days"
    days_old.short_description = 'Age'

    def content_preview(self, obj):
        """Show preview of message content"""
        return obj.content[:100] + "..." if len(obj.content) > 100 else obj.content
    content_preview.short_description = 'Content Preview'
    
    def delete_messages_older_than_1_day(self, request, queryset):
        """Delete messages older than 1 day - works on filtered queryset"""
        cutoff_date = timezone.now() - timedelta(days=1)
        # Filter the current queryset to only include old messages
        old_messages = queryset.filter(timestamp__lt=cutoff_date)
        count = old_messages.count()
        
        if count > 0:
            old_messages.delete()
            self.message_user(request, f"🗑️ Successfully deleted {count} message(s) older than 1 day.", messages.SUCCESS)
        else:
            self.message_user(request, "No messages older than 1 day found in current selection.", messages.INFO)
    delete_messages_older_than_1_day.short_description = "🗑️ Delete messages older than 1 day"
    
    def delete_messages_older_than_2_days(self, request, queryset):
        """Delete messages older than 2 days - works on filtered queryset"""
        cutoff_date = timezone.now() - timedelta(days=2)
        # Filter the current queryset to only include old messages
        old_messages = queryset.filter(timestamp__lt=cutoff_date)
        count = old_messages.count()
        
        if count > 0:
            old_messages.delete()
            self.message_user(request, f"🗑️ Successfully deleted {count} message(s) older than 2 days.", messages.SUCCESS)
        else:
            self.message_user(request, "No messages older than 2 days found in current selection.", messages.INFO)
    delete_messages_older_than_2_days.short_description = "🗑️ Delete messages older than 2 days"
    
    def delete_messages_older_than_1_week(self, request, queryset):
        """Delete messages older than 1 week - works on filtered queryset"""
        cutoff_date = timezone.now() - timedelta(weeks=1)
        # Filter the current queryset to only include old messages
        old_messages = queryset.filter(timestamp__lt=cutoff_date)
        count = old_messages.count()
        
        if count > 0:
            old_messages.delete()
            self.message_user(request, f"🗑️ Successfully deleted {count} message(s) older than 1 week.", messages.SUCCESS)
        else:
            self.message_user(request, "No messages older than 1 week found in current selection.", messages.INFO)
    delete_messages_older_than_1_week.short_description = "🗑️ Delete messages older than 1 week"
    
    def delete_user_messages(self, request, queryset):
        """Delete user messages - works on filtered queryset"""
        # Filter the current queryset to only include user messages
        user_messages = queryset.filter(message_type='user')
        count = user_messages.count()
        
        if count > 0:
            user_messages.delete()
            self.message_user(request, f"👤 Successfully deleted {count} user message(s).", messages.SUCCESS)
        else:
            self.message_user(request, "No user messages found in current selection.", messages.INFO)
    delete_user_messages.short_description = "👤 Delete user messages"
    
    def delete_bot_messages(self, request, queryset):
        """Delete bot messages - works on filtered queryset"""
        # Filter the current queryset to only include bot messages
        bot_messages = queryset.filter(message_type='bot')
        count = bot_messages.count()
        
        if count > 0:
            bot_messages.delete()
            self.message_user(request, f"🤖 Successfully deleted {count} bot message(s).", messages.SUCCESS)
        else:
            self.message_user(request, "No bot messages found in current selection.", messages.INFO)
    delete_bot_messages.short_description = "🤖 Delete bot messages"
    
    def has_add_permission(self, request):
        """Disable adding messages manually"""
        return False 