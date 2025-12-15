from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .models import ChatMessage, Conversation, KnowledgeBase
from .serializers import ChatMessageSerializer, ConversationSerializer

# IMPORT THE NEW SERVICES
from .groq_service import ask_groq_rag
from .rag_service import retrieve_context

# 1. Get list of all conversations for the Sidebar
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_user_conversations(request):
    try:
        conversations = Conversation.objects.filter(user=request.user).order_by('-created_at')
        serializer = ConversationSerializer(conversations, many=True)
        return Response(serializer.data)
    except Exception as e:
        return Response({"error": str(e)}, status=500)

# 2. Get messages for a SPECIFIC conversation
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_chat_history(request):
    conversation_id = request.query_params.get('conversation_id')
    
    if not conversation_id:
        return Response([])

    try:
        conversation = Conversation.objects.get(id=conversation_id, user=request.user)
    except Conversation.DoesNotExist:
        return Response({"error": "Conversation not found"}, status=404)

    messages = conversation.messages.all().order_by('timestamp')
    serializer = ChatMessageSerializer(messages, many=True)
    return Response(serializer.data)

# 3. Chat with AI (True RAG + Self-Learning System)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def chat_with_ai(request):
    user_query = request.data.get('message')
    conversation_id = request.data.get('conversation_id')

    if not user_query:
        return Response({"error": "Message required"}, status=400)

    # --- A. Manage Conversation ID ---
    if conversation_id:
        try:
            conversation = Conversation.objects.get(id=conversation_id, user=request.user)
        except Conversation.DoesNotExist:
            return Response({"error": "Conversation not found"}, status=404)
    else:
        # Create a title from the first few words
        title = " ".join(user_query.split()[:5])
        conversation = Conversation.objects.create(user=request.user, title=title)

    # --- B. The Core Logic (True RAG Pipeline) ---
    
    # 1. Retrieve Context (Search DB)
    context_text = retrieve_context(user_query)
    
    # 2. Generate Answer (Ask Groq)
    ai_result = ask_groq_rag(user_query, context=context_text)
    
    final_answer = ai_result.get('answer')
    source = ai_result.get('source')

    # 3. Auto-Save Logic (Only if it learned something new in "Learning Mode")
    if source == 'groq (learned)' and ai_result.get('db_entry'):
        db_data = ai_result.get('db_entry')
        if db_data:
            try:
                KnowledgeBase.objects.create(
                    category=db_data.get('category', 'general'),
                    title=db_data.get('title', 'Auto-Learned'),
                    content=db_data.get('content', final_answer),
                    price=db_data.get('price')
                )
                print(f" -> [LEARNED] Saved: {db_data.get('title')}")
            except Exception as e:
                print(f" -> [ERROR] Save failed: {e}")

    # --- C. Save Chat History ---
    msg = ChatMessage.objects.create(
        conversation=conversation,
        prompt=user_query,
        response=final_answer
    )

    # --- D. Return Response ---
    return Response({
        "response": final_answer,
        "conversation_id": conversation.id,
        "conversation_title": conversation.title,
        "timestamp": msg.timestamp,
        "source": source 
    })

# 4. Get All Knowledge Base Entries (For the Button)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_knowledge_base(request):
    try:
        # Fetch all knowledge, sorted by 'updated_at' (newest first)
        kb_entries = KnowledgeBase.objects.all().order_by('-updated_at').values()
        return Response(list(kb_entries))
    except Exception as e:
        print(f"Error fetching Knowledge Base: {e}")
        return Response({"error": str(e)}, status=500)

# 5. NEW: Manual Add Knowledge (Direct Input)
@api_view(['POST'])
@permission_classes([IsAuthenticated]) 
def add_knowledge_manual(request):
    try:
        data = request.data
        title = data.get('title')
        content = data.get('content')
        category = data.get('category', 'general')
        
        # --- FIX STARTS HERE ---
        # Handle empty price safely. If price is "", set it to None.
        price = data.get('price')
        if price == "":
            price = None
        # --- FIX ENDS HERE ---

        if not title or not content:
            return Response({"error": "Title and Content are required"}, status=400)

        # Create the entry directly
        KnowledgeBase.objects.create(
            title=title,
            content=content,
            category=category,
            price=price
        )
        return Response({"message": "Successfully added to Knowledge Base!"})
        
    except Exception as e:
        return Response({"error": str(e)}, status=500)