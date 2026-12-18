# Smoke test for the on-site xAI key: put XAI_API_KEY=... in .env, then `uv run hello.py`.
import os
from dotenv import load_dotenv
from xai_sdk import Client
from xai_sdk.chat import system, user

load_dotenv()
if not os.getenv("XAI_API_KEY"):
    raise SystemExit("no XAI_API_KEY yet: grab one from the on-site credits and put it in .env")

chat = Client().chat.create(model=os.getenv("XAI_MODEL", "grok-4.6"))
chat.append(system("You are a hackathon hype-man. One sentence, maximum brainrot."))
chat.append(user("We just started building an AI agent at the Grok Build Hackathon Vienna."))
r = chat.sample()
print(r.content)
print("usage:", r.usage)
