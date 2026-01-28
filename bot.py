import discord
from discord.ext import commands
from config import DISCORD_TOKEN,GEMINI_API_KEY
from logic import *
from logic2 import *
from logic3 import *
import os

# Setup Intents (Permissions)
intents = discord.Intents.default()
intents.message_content = True  # Required to read messages
manager = DB_Map("database.db")

bot = commands.Bot(command_prefix="!", intents=discord.Intents.all())
bot = commands.Bot(command_prefix="!", intents=intents)
ai_brain = GeminiAI()

@bot.event
async def on_ready():
    print(f"Logged in as {bot.user.name} (ID: {bot.user.id})")
    print("type !start")

@bot.command()
async def start(ctx: commands.Context):
    await ctx.send(f"Halo, {ctx.author.name}. Masukkan !help_me untuk mengeksplorasi daftar perintah yang tersedia")



@bot.command()
async def ask(ctx, *, question: str):
    async with ctx.typing():
        response = await ai_brain.get_response(question)
        
        # Discord has a 2000 character limit per message
        if len(response) > 2000:
            for i in range(0, len(response), 2000):
                await ctx.send(response[i:i+2000])
        else:
            await ctx.send(response)


@bot.command()
async def help_me(ctx: commands.Context):
    await ctx.send(
        "`!start` - mulai menggunakan bot dan menerima pesan sambutan.\n"
        "`!help_me` - dapatkan daftar perintah yang tersedia.\n"
        "`!show_city <city_name>` - tampilkan kota yang ditentukan di peta.\n"
        "`!remember_city <city_name>` - simpan kota ke daftar favorit.\n"
        "`!show_my_cities` - tampilkan semua kota yang tersimpan.\n"
        "`!ask` - bertanya ke ai.\n"
        "`!imagine` - membuat gambar sesuai prompt."
    )

@bot.command()
async def show_city(ctx: commands.Context, *, city_name=""):
    if not city_name:
        await ctx.send("Format salah. Silakan masukkan nama kota dalam bahasa Inggris, dengan spasi setelah perintah.")
        return
    manager.create_graph(f'{ctx.author.id}.png', [city_name])  # Membuat peta untuk kota yang diberikan
    await ctx.send(file=discord.File(f'{ctx.author.id}.png'))
@bot.command()
async def show_my_cities(ctx: commands.Context):
    cities = manager.select_cities(ctx.author.id)  # Mengambil daftar kota yang disimpan oleh pengguna
    if cities:
        manager.create_graph(f'{ctx.author.id}_cities.png', cities)  # Membuat peta dengan semua kota yang disimpan oleh pengguna
        await ctx.send(file=discord.File(f'{ctx.author.id}_cities.png'))
    else:
        await ctx.send("Belum ada kota yang kamu simpan.")
    # Implementasi perintah yang akan menampilkan peta dengan kota pengguna

@bot.command()
async def remember_city(ctx: commands.Context, *, city_name=""):
    if manager.add_city(ctx.author.id, city_name):  # Memeriksa apakah kota ada dalam database; jika ya, menambahkannya ke memori pengguna
        await ctx.send(f'Kota {city_name} telah berhasil disimpan!')
    else:
        await ctx.send("Format tidak benar. Silakan masukkan nama kota dalam bahasa Inggris, dengan spasi setelah perintah.")

@bot.command(name="imagine")
async def imagine(ctx, *, prompt: str):
    file_path = "generated_image.png"

    result = reve_api.generate_image(
        prompt,
        save_json=None,
        save_image=file_path
    )

    with open(file_path, "rb") as photo:
        await ctx.send(file=discord.File(photo, "generated_image.png"))
    os.remove(file_path)

if __name__ == "__main__":
    bot.run(DISCORD_TOKEN)