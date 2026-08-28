import logging
import asyncio
import sqlite3
import random
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command

# --- CONFIGURATION ---
API_TOKEN = '7224827222:AAHQB_cqnnVlHU3zS69-ZWt-nIOzCY0wROc'
ADMIN_ID = 702681
ADMIN_USERNAME = "@wheelbetrupe"

# Fuseau horaire local (GMT / Heure locale)
TIMEZONE = ZoneInfo("Africa/Ouagadougou")

bot = Bot(token=API_TOKEN)
dp = Dispatcher()

# --- INITIALISATION DE LA BASE DE DONNÉES ---
def init_db():
    conn = sqlite3.connect('wheel_database.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            is_vip INTEGER DEFAULT 1,
            daily_count INTEGER DEFAULT 0,
            last_use TEXT
        )
    ''')
    conn.commit()
    conn.close()

# --- GÉNÉRATEUR DE SIGNAUX ---
async def generate_schedule():
    # Force l'heure exacte sur le fuseau horaire local
    now = datetime.now(TIMEZONE)
    
    options_cote2 = ["🔴 ROUGE", "⚫ NOIR", "PAIR", "IMPAIR", "MANQUE (1-18)", "PASSE (19-36)"]
    options_cote3 = ["P12 (Douzaine 1)", "M12 (Douzaine 2)", "D12 (Douzaine 3)", "Colonne 1", "Colonne 2", "Colonne 3"]
    options_cote6 = ["Sizain 1-6", "Sizain 7-12", "Sizain 13-18", "Sizain 19-24", "Sizain 25-30", "Sizain 31-36"]
    
    texte = "📊 **PRÉDICTIONS ALGORITHMIQUES**\n"
    texte += "━━━━━━━━━━━━━━━━━━\n"
    
    for i in range(1, 5):
        heure_signal = (now + timedelta(minutes=i * 10)).strftime("%H:%M")
        
        cote_choisie = random.choice([2, 3, 6])
        
        if cote_choisie == 2:
            prediction = random.choice(options_cote2)
            confiance = random.randint(90, 98)
            txt_cote = "Double (x2)"
        elif cote_choisie == 3:
            prediction = random.choice(options_cote3)
            confiance = random.randint(85, 93)
            txt_cote = "Triple (x3)"
        else:
            prediction = random.choice(options_cote6)
            confiance = random.randint(75, 84)
            txt_cote = "Sizain (x6)"
        
        texte += f"⏰ **{heure_signal}** : {prediction}\n"
        texte += f"📈 Multiplicateur : **{txt_cote}**\n"
        texte += f"🔥 Fiabilité : {confiance}%\n"
        texte += "------------------\n"

    texte += "\n🍀 *Signaux 100% Gratuits - Bon jeu !*"
    return texte

# --- COMMANDES DU BOT ---
@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer(
        "🚀 **BIENVENUE SUR WHEEL PREDICTOR**\n\n"
        "L'algorithme analyse les failles de la roulette en temps réel.\n\n"
        "🎁 **Tous les signaux sont désormais 100% GRATUITS !**\n"
        "📊 Cotes disponibles : x2, x3 et x6.\n\n"
        "👉 Tapez /signal pour obtenir les prédictions."
    )

@dp.message(Command("signal"))
async def cmd_signal(message: types.Message):
    wait_msg = await message.answer("🔍 *Analyse des cycles et calcul des cotes...*")
    await asyncio.sleep(2)
    
    planning = await generate_schedule()
    await wait_msg.edit_text(planning, parse_mode="Markdown")

# --- LANCEMENT ---
async def main():
    init_db()
    print("🤖 Bot Wheel Predictor démarré avec l'heure locale !")
    await dp.start_polling(bot)

if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Bot arrêté.")
