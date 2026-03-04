from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.core.mail import send_mail
from django.conf import settings
from .models import ProposalResponse, ProposalAnalytics, NotificationLog
import json
import random
from datetime import datetime
import user_agents
import requests
from twilio.rest import Client
from django.core.files.storage import FileSystemStorage
import os

def index(request):
    """Landing page"""
    return render(request, 'proposal_app/index.html')

def animation_view(request):
    crush_name = request.GET.get('name', 'My Love')
    personal_message = request.GET.get('message', 'Will you be my Independence Day gift?')
    animation_style = request.GET.get('style', 'romantic')
    audio_url = request.GET.get('audio_url', '')  # optional
    # For uploaded files in preview, you'd need to handle file uploads separately
    return render(request, 'proposal_app/animation.html', {
        'crush_name': crush_name,
        'personal_message': personal_message,
        'animation_style': animation_style,
        'audio_url': audio_url,
        'unique_id': ''
    })

@csrf_exempt
def generate_proposal_link(request):
    if request.method == 'POST':
        # Handle form data with file
        name = request.POST.get('name', 'My Love')
        email = request.POST.get('email', '')
        message = request.POST.get('message', 'Will you be my Independence Day gift?')
        style = request.POST.get('style', 'romantic')
        music_source = request.POST.get('musicSource', 'upload')
        audio_link = request.POST.get('audioLink', '')
        
        # Create proposal
        proposal = ProposalResponse.objects.create(
            crush_name=name,
            crush_email=email,
            personal_message=message,
            animation_style=style,
            audio_url=audio_link if music_source == 'link' else ''
        )
        
        # Handle file upload if present
        if music_source == 'upload' and 'audioFile' in request.FILES:
            audio_file = request.FILES['audioFile']
            
            # Validate file type
            if not audio_file.name.endswith('.mp3'):
                return JsonResponse({'error': 'Please upload an MP3 file'}, status=400)
            
            # Save file
            fs = FileSystemStorage()
            filename = fs.save(f'proposal_audio/{proposal.unique_id}_{audio_file.name}', audio_file)
            proposal.audio_file = filename
            proposal.save()
        
        link = f"/proposal/{proposal.unique_id}/"
        return JsonResponse({'link': link, 'unique_id': str(proposal.unique_id)})
    
    return JsonResponse({'error': 'Invalid method'}, status=400)

def proposal_view(request, unique_id):
    """Display proposal animation and track views"""
    proposal = get_object_or_404(ProposalResponse, unique_id=unique_id)
    
    # Track view
    proposal.viewed_count += 1
    if not proposal.viewed_at:
        proposal.viewed_at = datetime.now()
    proposal.save()
    
    # Get client info
    ip = get_client_ip(request)
    ua_string = request.META.get('HTTP_USER_AGENT', '')
    user_agent = user_agents.parse(ua_string)
    
    # Create analytics
    ProposalAnalytics.objects.create(
        response=proposal,
        device_type='mobile' if user_agent.is_mobile else 'tablet' if user_agent.is_tablet else 'desktop',
        browser=user_agent.browser.family or 'Unknown',
        os=user_agent.os.family or 'Unknown'
    )
    
    return render(request, 'proposal_app/animation.html', {
        'crush_name': proposal.crush_name,
        'unique_id': str(unique_id),
        'personal_message': proposal.personal_message,
        'animation_style': proposal.animation_style
    })

@csrf_exempt
def handle_response(request):
    """Legacy response handler (without UUID)"""
    if request.method == 'POST':
        data = json.loads(request.body)
        response = data.get('response')
        # For legacy, just return a message
        if response == 'yes':
            message = "🎉 Yɛɛ! You made my Ghana Independence Day special! Medaase! 🇬🇭"
        else:
            message = "😢 Dabi? Think again... The Black Star shines for us!"
        return JsonResponse({'status': 'success', 'message': message})
    return JsonResponse({'error': 'Invalid request'}, status=400)

@csrf_exempt
def handle_response_uuid(request, unique_id):
    """Handle response with UUID tracking"""
    if request.method == 'POST':
        proposal = get_object_or_404(ProposalResponse, unique_id=unique_id)
        data = json.loads(request.body)
        
        response = data.get('response')
        custom_message = data.get('message', '')
        time_spent = data.get('time_spent', 0)
        
        proposal.response = response
        proposal.response_time = datetime.now()
        proposal.custom_message = custom_message
        proposal.ip_address = get_client_ip(request)
        proposal.user_agent = request.META.get('HTTP_USER_AGENT', '')
        proposal.save()
        
        # Update analytics
        analytics = proposal.analytics.first()
        if analytics:
            analytics.time_spent_seconds = time_spent
            analytics.save()
        
        # Send notifications
        send_notification(proposal)
        
        # Response message
        if response == 'yes':
            message = "🎉 Yɛɛ! She said YES! 🇬🇭❤️"
        elif response == 'no':
            message = "😢 Not yet! But don't lose hope!"
        else:
            message = "🤔 Maybe means there's hope!"
        
        return JsonResponse({'status': 'success', 'message': message})
    return JsonResponse({'error': 'Invalid'}, status=400)

@csrf_exempt
def track_interaction(request, unique_id):
    """Track button hovers, etc."""
    if request.method == 'POST':
        proposal = get_object_or_404(ProposalResponse, unique_id=unique_id)
        data = json.loads(request.body)
        analytics = proposal.analytics.first()
        if analytics:
            if data.get('hovered'):
                current = analytics.buttons_hovered or []
                current.append({'button': data['hovered'], 'time': datetime.now().isoformat()})
                analytics.buttons_hovered = current
                analytics.save()
        return JsonResponse({'status': 'logged'})
    return JsonResponse({'error': 'Invalid'}, status=400)

def get_proposal_status(request, unique_id):
    """Check proposal status"""
    proposal = get_object_or_404(ProposalResponse, unique_id=unique_id)
    return JsonResponse({
        'viewed': proposal.viewed_at is not None,
        'viewed_count': proposal.viewed_count,
        'responded': proposal.response != 'pending',
        'response': proposal.response if proposal.response != 'pending' else None,
        'response_time': proposal.response_time,
    })

def success(request):
    """Success page"""
    return render(request, 'proposal_app/success.html')

def get_client_ip(request):
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip

# Notification helpers
def send_notification(proposal):
    """Send notifications via email, Telegram, and WhatsApp"""
    # 1. Email
    if settings.EMAIL_HOST_USER:
        subject = f"💌 Proposal Update: {proposal.crush_name} responded!"
        message = f"""
🎉 PROPOSAL RESPONSE 🎉

Crush: {proposal.crush_name}
Response: {proposal.get_response_display()}
Time: {proposal.response_time}
Message: {proposal.custom_message or 'No message'}
        """
        try:
            send_mail(subject, message, settings.EMAIL_HOST_USER, [settings.YOUR_EMAIL])
            NotificationLog.objects.create(response=proposal, notification_type='email', status='success')
        except Exception as e:
            NotificationLog.objects.create(response=proposal, notification_type='email', status='failed', error_message=str(e))

    # 2. Telegram
    if hasattr(settings, 'TELEGRAM_BOT_TOKEN') and settings.TELEGRAM_BOT_TOKEN:
        try:
            telegram_msg = f"🎉 *Proposal Update*\n\n*{proposal.crush_name}* said: *{proposal.get_response_display()}*\n💬 {proposal.custom_message or ''}"
            url = f"https://api.telegram.org/bot{settings.TELEGRAM_BOT_TOKEN}/sendMessage"
            payload = {
                'chat_id': settings.TELEGRAM_CHAT_ID,
                'text': telegram_msg,
                'parse_mode': 'Markdown'
            }
            response = requests.post(url, json=payload)
            if response.status_code == 200:
                NotificationLog.objects.create(response=proposal, notification_type='telegram', status='success')
            else:
                NotificationLog.objects.create(response=proposal, notification_type='telegram', status='failed', error_message=response.text)
        except Exception as e:
            NotificationLog.objects.create(response=proposal, notification_type='telegram', status='failed', error_message=str(e))

    # 3. WhatsApp (Twilio)
    if hasattr(settings, 'TWILIO_ACCOUNT_SID') and settings.TWILIO_ACCOUNT_SID:
        try:
            client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
            whatsapp_msg = f"🎉 *Proposal Update*\n{proposal.crush_name} said: {proposal.get_response_display()}\n💬 {proposal.custom_message or ''}"
            message = client.messages.create(
                body=whatsapp_msg,
                from_=settings.TWILIO_WHATSAPP_NUMBER,
                to=settings.YOUR_WHATSAPP_NUMBER
            )
            NotificationLog.objects.create(response=proposal, notification_type='whatsapp', status='success')
        except Exception as e:
            NotificationLog.objects.create(response=proposal, notification_type='whatsapp', status='failed', error_message=str(e))

@csrf_exempt
def send_message(request, unique_id):
    """Receive a custom message from the crush"""
    if request.method == 'POST':
        try:
            proposal = ProposalResponse.objects.get(unique_id=unique_id)
            data = json.loads(request.body)
            message = data.get('message', '').strip()

            if not message:
                return JsonResponse({'status': 'error', 'message': 'Message cannot be empty'}, status=400)
            
            # Save the message
            proposal.custom_message = message
            proposal.save()
            
            # Trigger notification (optional)
            send_message_notification(proposal, message)
            
            return JsonResponse({'status': 'success', 'message': 'Message sent!'})
        except ProposalResponse.DoesNotExist:
            return JsonResponse({'status': 'error', 'message': 'Invalid link'}, status=404)
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=500)
    return JsonResponse({'status': 'error', 'message': 'Invalid method'}, status=400)

            


def send_message_notification(proposal, message):
    """Send notification via email, WhatsApp, and Telegram when crush sends a message"""
    
    # Common subject/body
    subject = f"💌 New message from {proposal.crush_name}!"
    body = f"""
    {proposal.crush_name} just sent you a message:
    
    "{message}"
    
    View details in the admin panel.
    """
    
    # 1. EMAIL NOTIFICATION
    if settings.EMAIL_HOST_USER:
        try:
            send_mail(
                subject,
                body,
                settings.EMAIL_HOST_USER,
                [settings.YOUR_EMAIL],
                fail_silently=False,
            )
            # Log success if you have NotificationLog model
            # NotificationLog.objects.create(response=proposal, notification_type='email_message', status='success')
        except Exception as e:
            print(f"Email notification failed: {e}")
            # NotificationLog.objects.create(response=proposal, notification_type='email_message', status='failed', error_message=str(e))
    
    # 2. WHATSAPP NOTIFICATION (Twilio)
    if hasattr(settings, 'TWILIO_ACCOUNT_SID') and settings.TWILIO_ACCOUNT_SID:
        try:
            client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
            whatsapp_body = f"💌 New message from {proposal.crush_name}:\n\n\"{message}\""
            message = client.messages.create(
                body=whatsapp_body,
                from_=settings.TWILIO_WHATSAPP_NUMBER,
                to=settings.YOUR_WHATSAPP_NUMBER
            )
            # Log success
        except Exception as e:
            print(f"WhatsApp notification failed: {e}")
    
    # 3. TELEGRAM NOTIFICATION
    if hasattr(settings, 'TELEGRAM_BOT_TOKEN') and settings.TELEGRAM_BOT_TOKEN:
        try:
            telegram_msg = f"💌 *New message from {proposal.crush_name}*\n\n{message}"
            url = f"https://api.telegram.org/bot{settings.TELEGRAM_BOT_TOKEN}/sendMessage"
            payload = {
                'chat_id': settings.TELEGRAM_CHAT_ID,
                'text': telegram_msg,
                'parse_mode': 'Markdown'
            }
            response = requests.post(url, json=payload)
            if response.status_code != 200:
                print(f"Telegram failed: {response.text}")
        except Exception as e:
            print(f"Telegram notification failed: {e}")