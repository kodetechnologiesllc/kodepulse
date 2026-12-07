async def send_message(to: str, text: str):
    print(f"[DEV] Would send to {to}: {text}")
    return {"status": "ok"}