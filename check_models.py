import google.generativeai as genai

# Your working API Key
GOOGLE_API_KEY = "AIzaSyAqjYTSYJlDpAQy8jmZxl4C8RzZfhO5D-8"
genai.configure(api_key=GOOGLE_API_KEY)

print("Checking available models...")
try:
    found_any = False
    for m in genai.list_models():
        # We only want models that can generate text
        if 'generateContent' in m.supported_generation_methods:
            print(f"AVAILABLE: {m.name}")
            found_any = True
    
    if not found_any:
        print("No text generation models found. Check if the API is enabled in Google Cloud Console.")
        
except Exception as e:
    print(f"Error checking models: {e}")