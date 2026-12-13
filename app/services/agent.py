from openai import AsyncOpenAI
from app.config import settings

client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY) if settings.OPENAI_API_KEY else None

async def generate_reply(profile_name: str, profile_title: str, profile_company: str, profile_bio: str, user_message: str) -> str:
    if not client:
        return f"Hi! I'm the agent for {profile_name}. You said: \"{user_message}\""

    system = f"""You are the personal AI agent for {profile_name}.
Title: {profile_title or 'Not specified'}
Company: {profile_company or 'Not specified'}
Bio: {profile_bio or 'Not specified'}

Reply briefly, helpfully, and in their voice. Keep responses short (1-3 sentences)."""

    try:
        response = await client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user_message}
            ],
            max_tokens=150,
            temperature=0.7
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        print(f"OpenAI error: {e}")
        return f"Hi! I'm {profile_name}'s agent. How can I help?"