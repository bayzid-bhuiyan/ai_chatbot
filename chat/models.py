from django.db import models
from django.contrib.auth.models import User

# 1. Stores the list of conversations (visible in Sidebar)
class Conversation(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="conversations")
    title = models.CharField(max_length=255, default="New Conversation")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.title}"

# 2. Stores the actual messages inside a conversation
class ChatMessage(models.Model):
    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name="messages")
    prompt = models.TextField()   # What the user said
    response = models.TextField() # What the AI replied
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.conversation.id}: {self.timestamp}"

# 3. The AI's Knowledge Base (Products OR General Info)
class KnowledgeBase(models.Model):
    CATEGORY_CHOICES = [
        ('product', 'Product'),       # For items with prices
        ('general', 'General Info'),  # For policies, summaries, docs
    ]
    
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='general')
    title = models.CharField(max_length=255)  # e.g. "iPhone 15" or "Return Policy"
    content = models.TextField()             # The description or summary
    price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True) # Only used if category is 'product'
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"[{self.category.upper()}] {self.title}"