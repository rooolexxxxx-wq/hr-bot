import asyncio
import logging
from datetime import datetime
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.deep_linking import create_start_link, decode_payload
import json
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ===== НАСТРОЙКИ =====
BOT_TOKEN = "8899502879:AAGExQUDcw7bBOe_lHzONbNVuXZNOenl2Sw"
LEADS_SU_REF_LINK = "https://leads.su/your-ref-link"
HR_USERNAME = "@kabbbban"
COMPANY_NAME = "Яндекс.Еда"

# Временное хранилище в памяти
stats = {"total_clicks": 0, "avito_clicks": 0, "hh_clicks": 0, "other_clicks": 0}

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

def get_welcome_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🚀 НАЧАТЬ ОФОРМЛЕНИЕ", url=LEADS_SU_REF_LINK)],
        [InlineKeyboardButton(text="📋 Узнать подробнее", callback_data="details")],
        [InlineKeyboardButton(text="💰 Условия работы", callback_data="conditions")],
        [InlineKeyboardButton(text="📞 Связаться с нами", url=f"https://t.me/{HR_USERNAME.replace('@', '')}")]
    ])

@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    user = message.from_user
    args = message.text.split()
    ref_source = "direct"
    
    if len(args) > 1:
        try:
            ref_source = decode_payload(args[1])
        except:
            pass
    
    stats["total_clicks"] += 1
    if ref_source == "avito":
        stats["avito_clicks"] += 1
    elif ref_source == "hh":
        stats["hh_clicks"] += 1
    else:
        stats["other_clicks"] += 1
    
    welcome_text = f"""
<b>👋 Здравствуйте, {user.first_name}!</b>

Добро пожаловать в официальный чат-бот {COMPANY_NAME} по подбору персонала!

<b>🛵 Мы ищем курьеров для доставки заказов</b>

Нажмите <b>"НАЧАТЬ ОФОРМЛЕНИЕ"</b> чтобы:
• Заполнить короткую анкету
• Узнать о свободных слотах
• Получить предложение о работе

Это займет не более 3-х минут ⏱️
"""
    await message.answer(welcome_text, reply_markup=get_welcome_keyboard(), parse_mode="HTML")

@dp.callback_query(lambda c: c.data == "details")
async def process_details(callback: types.CallbackQuery):
    text = f"""
<b>📋 Вакансия: Курьер {COMPANY_NAME}</b>

<b>Обязанности:</b>
🟢 Доставка заказов
🟢 Работа в приложении
🟢 Соблюдение стандартов

<b>Требования:</b>
🔹 Возраст от 18 лет
🔹 Смартфон Android/iOS
🔹 Ответственность

<b>Условия:</b>
✅ Свободный график
✅ Выплаты еженедельно
✅ Бесплатная экипировка

<b>✍️ Заполните анкету по кнопке ниже!</b>
"""
    await callback.message.answer(text, reply_markup=get_welcome_keyboard(), parse_mode="HTML")
    await callback.answer()

@dp.callback_query(lambda c: c.data == "conditions")
async def process_conditions(callback: types.CallbackQuery):
    text = f"""
<b>💰 Условия работы в {COMPANY_NAME}</b>

📊 Доход: <b>70 000 - 120 000 ₽/мес</b>
💵 В день: <b>от 3 500 ₽</b>
💳 Выплаты: <b>каждую неделю</b>

<b>Бонусы:</b>
🎁 Приветственный бонус
🔥 Повышенный коэффициент в пик
⭐ Доплаты за активность

<b>🎯 Готовы начать? Жмите кнопку!</b>
"""
    await callback.message.answer(text, reply_markup=get_welcome_keyboard(), parse_mode="HTML")
    await callback.answer()

@dp.message(Command("admin_stats"))
async def cmd_admin_stats(message: types.Message):
    text = f"""
📊 <b>Статистика:</b>

Всего: {stats['total_clicks']}
Авито: {stats['avito_clicks']}
HH.ru: {stats['hh_clicks']}
Другие: {stats['other_clicks']}
"""
    await message.answer(text, parse_mode="HTML")

@dp.message(Command("admin_links"))
async def cmd_admin_links(message: types.Message):
    try:
        avito_link = await create_start_link(bot, "avito", encode=True)
        hh_link = await create_start_link(bot, "hh", encode=True)
        
        text = f"""
🔗 <b>Ссылки для вакансий:</b>

<b>Авито:</b>
<code>{avito_link}</code>

<b>HH.ru:</b>
<code>{hh_link}</code>
"""
        await message.answer(text, parse_mode="HTML")
    except Exception as e:
        await message.answer(f"Ошибка: {e}")

@dp.message()
async def handle_messages(message: types.Message):
    await message.answer(
        "👋 Чтобы откликнуться на вакансию, нажмите кнопку:",
        reply_markup=get_welcome_keyboard()
    )

async def main():
    logger.info("Запуск бота...")
    me = await bot.get_me()
    logger.info(f"Бот @{me.username} работает!")
    
    avito_link = await create_start_link(bot, "avito", encode=True)
    hh_link = await create_start_link(bot, "hh", encode=True)
    logger.info(f"Авито: {avito_link}")
    logger.info(f"HH.ru: {hh_link}")
    
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
