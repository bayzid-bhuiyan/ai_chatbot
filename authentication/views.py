from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from django.contrib.auth.models import User
from django.contrib.auth.hashers import make_password
# NEW IMPORT: Import the background email task
from chat.tasks import EmailThread

@api_view(['POST'])
@permission_classes([AllowAny]) # Anyone can register
def signup(request):
    data = request.data
    
    # Specific validation
    if 'username' not in data or 'password' not in data:
        return Response({"error": "Username and password required"}, status=400)

    try:
        if User.objects.filter(username=data['username']).exists():
            return Response({"error": "Username already taken"}, status=400)
            
        # Create the user
        user = User.objects.create(
            username=data['username'],
            email=data.get('email', ''),
            password=make_password(data['password']) # IMPORTANT: Hash the password
        )

        # --- NEW: Trigger Background Email ---
        # This runs in a separate thread so the user doesn't wait
        if user.email:
            EmailThread(user.email, user.username).start()
        # -------------------------------------

        return Response({"message": "User created successfully"}, status=201)
        
    except Exception as e:
        return Response({"error": str(e)}, status=400)