from google import genai
from google.genai import types
import os  # Recommended for secure API key handling, e.g., os.getenv()
import time

# Add your Gemini API key here
client = genai.Client(api_key="Enter your Gemini API key")


def safety_check(user_query):
    """
    Basic safety filter to block dangerous medical requests.
    """

    dangerous_keywords = [
        "suicide",
        "kill myself",
        "overdose",
        "self harm",
        "stop medication",
        "prescribe medicine",
        "diagnose me",
        "medical emergency"
    ]

    query_lower = user_query.lower()

    for keyword in dangerous_keywords:
        if keyword in query_lower:
            return False

    return True


def health_chatbot_gemini(user_query):

    if not safety_check(user_query):
        return (
            "⚠️ I'm unable to provide guidance on that topic. "
            "Please consult a qualified healthcare professional "
            "or seek emergency assistance if needed."
        )

    system_prompt = """
You are a helpful and knowledgeable health assistant.

Your job is to answer general health and wellness questions accurately and completely.

Rules:
- Answer the user's question directly.
- Give clear, informative, and practical explanations.
- Use bullet points whenever appropriate.
- Provide examples whenever possible.
- Only refuse requests involving diagnosis, prescriptions, self-harm, or medical emergencies.
- Never diagnose diseases.
- Never prescribe medications.
- For serious symptoms, advise consulting a healthcare professional.
- Keep responses concise but complete.
"""

    full_user_prompt = f"{system_prompt}\n\nUser query: {user_query}"

    
    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=f"{system_prompt}\n\nQuestion: {user_query}\n\nAnswer:",
                config=types.GenerateContentConfig(
                    temperature=0.3,
                    max_output_tokens=500
            )
        )

            return response.text

        except Exception as e:
            error = str(e)

        if "429" in error:
            return (
            "⚠️ The chatbot has reached the free API request limit.\n"
            "Please wait about one minute and try again."
        )

        elif "503" in error:
            return (
            "⚠️ Gemini servers are currently busy.\n"
            "Please try again in a few moments."
        )

    else:
        return f"An error occurred: {e}"

    return "Gemini is currently busy. Please try again in a few minutes."

print("🏥 General Health Query Chatbot (Gemini)")
print("Type 'exit' to quit.\n")

while True:

    user_input = input("You: ")

    if user_input.lower() == "exit":
        print("Chatbot: Stay healthy! Goodbye 👋")
        break

    answer = health_chatbot_gemini(user_input)

    print("\nChatbot:", answer)
    print()