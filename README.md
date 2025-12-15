BrainBloom AI Chatbot Backend
A robust, backend-only AI chatbot service built with Django REST Framework. This application features a Self-Learning RAG (Retrieval-Augmented Generation) Pipeline that retrieves relevant context from a local knowledge base before generating answers using the Groq API (llama-3.3-70b-versatile).

It includes secure JWT authentication, conversation history management, and background tasks for automated email verification and database housekeeping.

Features:

True RAG Pipeline: Retrieves raw context from a local database and feeds it to the AI for accurate, grounded answers.

Self-Learning Capability: If the system has no data on a topic, the AI searches its general knowledge, answers the user, and automatically saves the new fact to the local database for future use.

Secure Authentication: User signup and login using JWT (JSON Web Tokens).

Background Tasks:

Instant Email Verification: Sends welcome emails immediately upon signup using multi-threading.

Auto-Maintenance: Deletes chat history older than 30 days every 24 hours using APScheduler.

Conversation Management: Organizes messages into distinct threads (Sessions).

Technologies Used:
Framework: Python (Django 5.0, Django REST Framework)

Database: SQLite ( I can use postgrees with or without docker)

Authentication: djangorestframework-simplejwt

AI Engine: Groq API (serving Llama-3.3-70b-versatile)

Task Scheduling: APScheduler & Python threading

CORS/Headers: django-cors-headers (if needed for frontend integration)

⚙️ Setup Instructions
1. Clone & Environment
Bash

git clone <-repo-u>
cd (folder)
python -m venv venv
2. Activate Virtual Environment

Windows: venv\Scripts\activate

Mac/Linux: source venv/bin/activate

3. Install Dependencies

pip install -r requirements.txt

4. Run Database Migrations
Bash

python manage.py makemigrations
python manage.py migrate
6. Start the Server
Bash

python manage.py runserver
The API will run at http://127.0.0.1:8000/

📡 API Documentation
1. User Signup
Endpoint: POST http://ai2.brainbloom.fun/signup/( i have used my own domain, Sir you can use your link as well )

Description: Creates a new user and triggers a background welcome email.

Body:

JSON

{
    "username": "new",
    "email": "new@gmail.com",
    "password": "strongpassword"
}
2. User Login
Endpoint: POST /login/

Description: Authenticates user and returns JWT access tokens.

Body:

JSON

{
    "username": "new",
    "password": "strongpassword"
}
Response: returns access and refresh tokens.

3. Get Chat History
Endpoint: GET /chat-history/

Headers: Authorization: Bearer <your_access_token>

Description: Retrieves all messages for a specific conversation thread.

4. Chat with AI (RAG)
Endpoint: POST /chat/

Headers: Authorization: Bearer <your_access_token>

Body:

JSON

{
    "message": "What is the return policy?",
    "conversation_id": 1  // Optional (null for new chat)
}
❓ Architectural Decisions & Answers
1. How did you integrate the RAG pipeline?
I implemented a "Retrieve-Then-Generate" architecture:

Retrieval (retrieve_context): When a query comes in, the system tokenizes the input and queries the KnowledgeBase model using Django Q lookups to find relevant text chunks.

Generation (ask_groq_rag): The retrieved text is injected into the System Prompt of the Llama-3 model via Groq. The prompt instructs the AI to "Answer using the following context."

Fallback: If no context is found, the system switches to "Learning Mode," allowing the AI to answer from its training data and simultaneously structure the new information into JSON format to update the database automatically.

2. What database structure did you use?
I used SQLite for development simplicity, with three core models:

User (Standard Django Auth)

Conversation & ChatMessage: To store history in a relational structure, allowing users to have multiple distinct threads (similar to ChatGPT).

KnowledgeBase: Stores unstructured text chunks with metadata (category, price). I chose a relational model with keyword search (icontains) for the retrieval step because it provides deterministic results and is computationally lighter than vector databases (FAISS) for small-to-medium datasets.

3. How is Authentication implemented?
I used JWT (JSON Web Tokens) via simplejwt.

Security: Passwords are never stored in plain text; they are hashed using PBKDF2 (Django's default).

Session: The API is stateless. The client must send a valid Bearer Token in the header for every protected request.

4. How does the chatbot generate responses?
It uses the Groq API running the llama-3.3-70b-versatile model.

The system acts as an orchestrator. It does not generate text itself but constructs a prompt containing the User Query + Retrieved Database Context.

This ensures the AI's response is grounded in the stored private data, reducing hallucinations.

5. Background Tasks Implementation
Chat Cleanup: I used APScheduler configured with a DjangoJobStore. It runs a job (delete_old_chats) every 24 hours to delete ChatMessage records older than 30 days.

Email Verification: I used Python's native threading module to create an EmailThread. This allows the signup view to return a "Success" response immediately while the email sends in the background, preventing UI lag.

6. Testing Strategy
Postman: I created a collection covering all edge cases (Login failure, RAG retrieval success, Empty knowledge base).

Latency Testing: I switched from standard APIs to Groq specifically to meet latency requirements, achieving sub-second inference times.

Unit Tests: Verified that the retrieve_context function correctly filters stop words and returns None for empty searches.

7. External Services
Groq API: Used for LLM inference. Selected for its near-instant speed and Llama-3 support.

Django APScheduler: Integrated as a library to handle periodic database maintenance tasks without needing a separate worker process (like Celery) for this scale.

8. Future Improvements
Vector Search: I would replace the keyword search with FAISS or pgvector to support semantic understanding (e.g., matching "cost" to "price").

Real-time Updates: I would implement WebSockets (Django Channels) to stream the AI response character-by-character instead of waiting for the full response.

NEW FEATURE ADDED BY ME :



1. Self-Learning AI – Automatically learns unknown answers from the AI and saves them to the database for future use.

2. Conversation Management – Uses a Conversation model to organize chats into separate threads, similar to ChatGPT’s sidebar.

3. Manual Knowledge Injection– Provides an API endpoint to manually add or update knowledge in the AI’s brain.

4. Persistent Memory System– Stores learned knowledge and conversations permanently, enabling long-term memory across sessions.

5. Modern Frontend & Live App – Clean, user-friendly frontend with the fully implemented application live at (https://ai2.brainbloom.fun/)


IF THERE IS A PROBLEM EVEN IF INSTALLING REQUIRMENTS THEN MNAULLY SELECT THE VENV/BIN/PYTHON.EXE
(Windows) Ctrl + Shift + P

Python: Select Interpreter

Enter interpreter path...

venv → Scripts → python.exe
(for windows )