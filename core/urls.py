from django.contrib import admin
from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView
from authentication.views import signup
from chat import views as chat_views 
from django.views.generic import TemplateView

urlpatterns = [
    path('admin/', admin.site.urls),

    # --- Frontend HTML Routes ---
    path('', TemplateView.as_view(template_name='login.html'), name='login_page'),
    path('register-page/', TemplateView.as_view(template_name='signup.html'), name='signup_page'),
    path('chat-ui/', TemplateView.as_view(template_name='chat.html'), name='chat_page'),

    # --- Auth API Routes ---
    path('signup/', signup, name='signup_api'),
    path('login/', TokenObtainPairView.as_view(), name='login_api'),

    # --- Chat API Routes ---
    path('conversations/', chat_views.get_user_conversations), 
    path('chat-history/', chat_views.get_chat_history),       
    path('chat/', chat_views.chat_with_ai),                   
    
    # --- Knowledge Base API Routes ---
    path('chat/knowledge-base/', chat_views.get_knowledge_base),      
    path('chat/knowledge-base/manual-add/', chat_views.add_knowledge_manual), 
]