import os
import io
import discord
from discord import app_commands
from discord.ext import commands
import yfinance as yf
import matplotlib.pyplot as plt

# 1. הגדרת הבוט
class StockBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix="!", intents=discord.Intents.default())

    async def setup_hook(self):
        print("🔄 מסנכרן פקודות Slash...")
        synced = await self.tree.sync()
        print(f"✅ סונכרנו {len(synced)} פקודות Slash!")

client = StockBot()

@client.event
async def on_ready():
    print(f'🤖 הבוט {client.user} באוויר ומוכן לעבודה 24/7!')

# -------------------------------------------------------------
# 1. /stock - מחיר מניה ושינוי יומי
# -------------------------------------------------------------
@client.tree.command(name="stock", description="בדוק מחיר מניה ושינוי יומי")
@app_commands.describe(symbol="סימול המניה (למשל: AAPL, TSLA)")
async def stock(interaction: discord.Interaction, symbol: str):
    await interaction.response.defer()
    try:
        ticker = yf.Ticker(symbol)
        data = ticker.history(period="2d")
        if data.empty:
            await interaction.followup.send(f"❌ לא נמצאו נתונים עבור `{symbol}`")
            return
            
        current_price = round(data['Close'].iloc[-1], 2)
        prev_price = data['Close'].iloc[-2] if len(data) > 1 else current_price
        change_pct = round(((current_price - prev_price) / prev_price) * 100, 2)
        
        emoji = "🟢" if change_pct >= 0 else "🔴"
        embed = discord.Embed(
            title=f"נתוני מניה: {symbol.upper()}",
            color=discord.Color.green() if change_pct >= 0 else discord.Color.red()
        )
        embed.add_field(name="מחיר נוכחי", value=f"${current_price}", inline=True)
        embed.add_field(name="שינוי יומי", value=f"{emoji} {change_pct}%", inline=True)
        
        await interaction.followup.send(embed=embed)
    except Exception:
        await interaction.followup.send("❌ שגיאה במשיכת נתוני המניה.")

# -------------------------------------------------------------
# 2. /chart - יצירת גרף מניה ונשילה כתמונה
# -------------------------------------------------------------
@client.tree.command(name="chart", description="הצג גרף מחיר מניה לחודש האחרון")
@app_commands.describe(symbol="סימול המניה (למשל: NVDA)")
async def chart(interaction: discord.Interaction, symbol: str):
    await interaction.response.defer()
    try:
        ticker = yf.Ticker(symbol)
        df = ticker.history(period="1mo")
        if df.empty:
            await interaction.followup.send(f"❌ לא נמצאו נתונים עבור `{symbol}`")
            return

        # יצירת דיאגרמה ב-matplotlib
        plt.figure(figsize=(8, 4))
        plt.plot(df.index, df['Close'], color='#5865F2', linewidth=2)
        plt.title(f"{symbol.upper()} - Past Month Performance")
        plt.xlabel("Date")
        plt.ylabel("Price ($)")
        plt.grid(True, linestyle='--', alpha=0.5)
        plt.tight_layout()

        # שמירה לזיכרון כקובץ תמונה
        buf = io.BytesIO()
        plt.savefig(buf, format='png')
        buf.seek(0)
        plt.close()

        file = discord.File(buf, filename="chart.png")
        embed = discord.Embed(title=f"📈 גרף מניה: {symbol.upper()}")
        embed.set_image(url="attachment://chart.png")
        
        await interaction.followup.send(file=file, embed=embed)
    except Exception:
        await interaction.followup.send("❌ שגיאה ביצירת הגרף.")

# -------------------------------------------------------------
# 3. /socials - כפתורים שיווקיים
# -------------------------------------------------------------
@client.tree.command(name="socials", description="קישורים לרשתות חברתיות")
async def socials(interaction: discord.Interaction):
    view = discord.ui.View()
    view.add_item(discord.ui.Button(label="אתר אינטרנט", url="https://example.com", style=discord.ButtonStyle.link))
    view.add_item(discord.ui.Button(label="טוויטר / X", url="https://x.com", style=discord.ButtonStyle.link))
    await interaction.response.send_message("🌐 הצטרף לקהילה שלנו:", view=view)

# הרצת הבוט עם ה-Token מתוך משתני הסביבה (Environment Variables)
client.run(os.getenv('DISCORD_TOKEN'))
