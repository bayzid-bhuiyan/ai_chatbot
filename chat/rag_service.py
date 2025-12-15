from django.db.models import Q
from .models import KnowledgeBase

def retrieve_context(user_query):
    """
    True RAG Retrieval:
    1. Searches the 'KnowledgeBase' model for keywords.
    2. Returns raw text chunks (context) to feed into the AI (Groq).
    3. Returns None if nothing is found (triggering the AI to learn).
    """
    
    # --- Step 1: Pre-process the Query ---
    # Convert to lowercase and split into keywords
    keywords = user_query.lower().split()
    
    # Filter out common stop words to improve search quality
    stop_words = {'the', 'is', 'at', 'which', 'on', 'a', 'an', 'and', 'or', 'for', 'of', 'with', 'to', 'how', 'what', 'does'}
    clean_keywords = [word for word in keywords if word not in stop_words and len(word) > 2]

    if not clean_keywords:
        return None

    # --- Step 2: Build the Database Query ---
    # We use Q objects to search if the Title OR Content contains the keywords
    query = Q()
    for word in clean_keywords:
        query |= Q(title__icontains=word) | Q(content__icontains=word)

    # --- Step 3: Execute Search ---
    # Get the top 3 most relevant results
    results = KnowledgeBase.objects.filter(query)[:3]

    # --- Step 4: Check Results ---
    if not results.exists():
        return None

    # --- Step 5: Format Context for AI ---
    # We format this for the AI to read, NOT for the user.
    context_parts = []
    
    for item in results:
        # Format specifically so the AI understands what is data vs what is price
        price_info = f"Price: ${item.price}" if item.price else "Price: N/A"
        
        # Create a structured block
        data_block = f"Source: {item.title}\nDetails: {item.content}\n{price_info}"
        context_parts.append(data_block)

    # Join with a separator so the AI knows where one document ends and the next begins
    return "\n---\n".join(context_parts)