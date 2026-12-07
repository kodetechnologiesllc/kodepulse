import httpx
from app.config import settings

async def generate_reply(profile_name: str, profile_bio: str, user_message: str) -> str:
    return f"Hi! I'm the agent for {profile_name}. You said: \"{user_message}\""
    
    # Uncomment the code below later when your OpenAI key is ready
    """
    if not settings.OPENAI_API_KEY:
        return f"Hi! I'm the agent for {profile_name}. (Add your OpenAI key to .env to enable full replies)"

    prompt = f'''You are the personal agent for {profile_name}.
Bio: {profile_bio or "No bio provided"}

Someone just texted you. Introduce {profile_name} naturally and helpfully based on the message.

User message: {user_message}

Keep the reply short, friendly, and useful.'''

    async with httpx.AsyncClient() as client:
        response = await client.post(
            "https://api.openai.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {settings.OPENAI_API_KEY}"},
            json={
                "model": "gpt-4o-mini",
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 150,
            },
            timeout=30.0,
        )
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"].strip()
    """