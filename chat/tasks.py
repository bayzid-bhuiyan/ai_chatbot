from apscheduler.schedulers.background import BackgroundScheduler
from django_apscheduler.jobstores import DjangoJobStore
from django.utils import timezone
from datetime import timedelta
from .models import ChatMessage
import sys

# --- NEW IMPORTS FOR EMAIL ---
from django.core.mail import send_mail
from django.conf import settings
import threading

def delete_old_chats():
    """
    Scheduled Task: Deletes chat history older than 30 days.
    """
    cutoff_date = timezone.now() - timedelta(days=30)
    deleted_count, _ = ChatMessage.objects.filter(timestamp__lt=cutoff_date).delete()
    print(f"🧹 Maintenance: Deleted {deleted_count} old chat messages.")

def start_scheduler():
    """
    Starts the APScheduler to run background maintenance tasks.
    """
    scheduler = BackgroundScheduler()
    scheduler.add_jobstore(DjangoJobStore(), "default")
    
    # Run every 24 hours
    scheduler.add_job(delete_old_chats, 'interval', hours=24, id='clean_chats', replace_existing=True)
    
    try:
        scheduler.start()
        print("🕒 Background Scheduler Started...")
    except Exception as e:
        print(f"Scheduler failed to start: {e}")

# --- NEW BACKGROUND TASK: EMAIL SENDER ---
class EmailThread(threading.Thread):
    """
    Background Task: Sends an email in a separate thread 
    so the user doesn't have to wait for it to send.
    """
    def __init__(self, email, username):
        self.email = email
        self.username = username
        threading.Thread.__init__(self)

    def run(self):
        subject = "Welcome to Nexus AI!"
        message = f"Hi {self.username},\n\nYour account has been successfully created.\nStart chatting now!"
        email_from = settings.EMAIL_HOST_USER
        
        try:
            send_mail(subject, message, email_from, [self.email])
            print(f" -> [EMAIL] Sent verification to {self.email}")
        except Exception as e:
            print(f" -> [EMAIL ERROR] Could not send email: {e}")