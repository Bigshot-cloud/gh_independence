from django.contrib import admin
from django.utils.html import format_html
from .models import ProposalResponse, ProposalAnalytics, NotificationLog

class ProposalAnalyticsInline(admin.TabularInline):
    model = ProposalAnalytics
    extra = 0
    readonly_fields = ['timestamp', 'device_type', 'browser', 'os', 'time_spent_seconds', 'buttons_hovered']

class NotificationLogInline(admin.TabularInline):
    model = NotificationLog
    extra = 0
    readonly_fields = ['notification_type', 'sent_at', 'status', 'error_message']

class ProposalAnalyticsInline(admin.TabularInline):
    model = ProposalAnalytics
    extra = 0
    readonly_fields = ['timestamp', 'device_type', 'browser', 'os', 'time_spent_seconds', 'buttons_hovered']

class NotificationLogInline(admin.TabularInline):
    model = NotificationLog
    extra = 0
    readonly_fields = ['notification_type', 'sent_at', 'status', 'error_message']

@admin.register(ProposalResponse)
class ProposalResponseAdmin(admin.ModelAdmin):
    list_display = ['crush_name', 'custom_message', 'response_colored', 'created_at', 'response_time', 'viewed_count']
    list_filter = ['response', 'created_at', 'response_time']
    search_fields = ['crush_name', 'crush_email', 'ip_address']
    readonly_fields = ['unique_id', 'created_at', 'response_time', 'viewed_at', 'ip_address', 'user_agent']
    inlines = [ProposalAnalyticsInline, NotificationLogInline]
    
    fieldsets = (
        ('Crush Information', {
            'fields': ('unique_id', 'crush_name', 'crush_email', 'crush_phone')
        }),
        ('Proposal Content', {  # <-- NEW SECTION
            'fields': ('personal_message', 'animation_style', 'audio_file', 'audio_url'),
            'description': 'Customize the message and animation she will see'
        }),
        ('Response Details', {
            'fields': ('response', 'response_time', 'custom_message', 'mood_at_time')
        }),
        ('Tracking Information', {
            'fields': ('viewed_at', 'viewed_count', 'ip_address', 'user_agent', 'location')
        }),
        ('Metadata', {
            'fields': ('created_at',)
        }),
    )
    
    def response_colored(self, obj):
        colors = {
            'yes': 'green',
            'no': 'red',
            'maybe': 'orange',
            'pending': 'gray'
        }
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            colors.get(obj.response, 'black'),
            obj.get_response_display()
        )
    response_colored.short_description = 'Response'

@admin.register(ProposalAnalytics)
class ProposalAnalyticsAdmin(admin.ModelAdmin):
    list_display = ['response', 'device_type', 'browser', 'time_spent_seconds', 'timestamp']
    list_filter = ['device_type', 'browser', 'os', 'timestamp']
    readonly_fields = ['timestamp']

@admin.register(NotificationLog)
class NotificationLogAdmin(admin.ModelAdmin):
    list_display = ['response', 'notification_type', 'status', 'sent_at']
    list_filter = ['notification_type', 'status', 'sent_at']
    readonly_fields = ['sent_at']