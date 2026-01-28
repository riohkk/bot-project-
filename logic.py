import discord
from discord.ext import commands
import google.generativeai as genai
from config import DISCORD_TOKEN, GEMINI_API_KEY


# -----------------------------
# Gemini Logic Class
# -----------------------------


class GeminiAI:
    def _init_(self):
        genai.configure(api_key=GEMINI_API_KEY)
        self.model = genai.GenerativeModel("gemini-2.5-flash")

    def ask(self, prompt: str) -> str:
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            return f"Gemini error: {e}"