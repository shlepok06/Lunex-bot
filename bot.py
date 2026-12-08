# LUNEX - Stars Shop - FINAL v4
# Установи: pip install python-telegram-bot fpdf2
# Запуск: python bot.py

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes, MessageHandler, filters
from fpdf import FPDF
import os

TOKEN = "9254754272:AAE1NESK_4u1Fnys09E3M0Aa6hBDBLcyTbk"
SELLER_USERNAME = "heavenlyyii"
ADMIN_PASSWORD = "aiz$@#53245ere"
SELLER_NUMBER = "+7 775 732 3492"
SELLER_NAME = "Айзере Ж."
AUTHOR_NUMBER = "87750768410"
AUTHOR_NAME = "Бекет А."
SUPPORT_USERNAME = "heavenlyyii"

PRICES = {
    "buy_50": (50, 440),
    "buy_100": (100, 880),
    "buy_250": (250, 2000),
    "buy_500": (500, 3900),
    "buy_1000": (1000, 7500),
    "buy_2500": (2500, 15000),
}

order_counter = 1
orders = {}
admins = set()

def main_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("⭐ Купить звёзды", callback_data="buy")],
        [InlineKeyboardButton("💰 Цены", callback_data="prices")],
        [InlineKeyboardButton("🆘 Поддержка", callback_data="support")],
    ])

def admin_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📦 Все заказы", callback_data="admin_orders")],
        [InlineKeyboardButton("📊 Статистика", callback_data="admin_stats")],
        [InlineKeyboardButton("🚪 Выйти", callback_data="admin_logout")],
    ])

def make_pdf(order_id, stars, price, username):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 22)
    pdf.cell(0, 15, "LUNEX - CHEK", new_x="LMARGIN", new_y="NEXT", align="C")
    pdf.set_font("Helvetica", "", 14)
    pdf.ln(8)
    pdf.cell(0, 10, f"Zakaz No{order_id:03d}", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 10, "Magazin: LUNEX", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 10, f"Zvezdy: {stars} shtuk", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 10, f"Tsena: {price} tenge", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 10, f"Pokupatel: @{username}", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 10, f"Oplata: {SELLER_NUMBER} - {SELLER_NAME}", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(5)
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 10, "Status: OPLACHEN", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 12)
    pdf.cell(0, 10, "Podarok pridet ne pozzhe 5 chasov.", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 10, "Spasibo, chto vybrali LUNEX!", new_x="LMARGIN", new_y="NEXT")
    filename = f"lunex_chek_{order_id}.pdf"
    pdf.output(filename)
    return filename

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    text = (
        f"👋 Привет, {user.first_name}!\n\n"
        "🌙 Добро пожаловать в LUNEX!\n\n"
        "⭐ Магазин Telegram Stars\n"
        "⚡ Быстро • 🛡️ Безопасно • 🧾 С чеком\n\n"
        "Выбери, что тебе нужно 👇"
    )
    try:
        await update.message.reply_photo(photo=open("photo.jpg", "rb"), caption=text, reply_markup=main_menu())
    except:
        await update.message.reply_text(text, reply_markup=main_menu())

async def admin_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id in admins:
        await update.message.reply_text("🌙 LUNEX | Админ-панель\n\nТы уже вошёл.", reply_markup=admin_menu())
        return
    await update.message.reply_text("🔐 Вход в админку LUNEX\n\nНапиши юзернейм продавца:\nНапример: @heavenlyyii")
    context.user_data["admin_step"] = "username"

async def admin_text_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    step = context.user_data.get("admin_step")
    if not step:
        return
    text = update.message.text.strip()
    if step == "username":
        username = text.lstrip("@").lower()
        if username == SELLER_USERNAME.lower():
            await update.message.reply_text("✅ Юзернейм верный!\n\nТеперь введи пароль:")
            context.user_data["admin_step"] = "password"
        else:
            await update.message.reply_text("❌ Неверный юзернейм. Попробуй ещё раз: @heavenlyyii")
        return
    if step == "password":
        if text == ADMIN_PASSWORD:
            admins.add(update.effective_user.id)
            context.user_data["admin_step"] = None
            await update.message.reply_text("✅ Добро пожаловать, Айзере!\n\n🌙 LUNEX | Админ-панель открыта.\nТеперь все чеки будут приходить тебе сюда.", reply_markup=admin_menu())
        else:
            await update.message.reply_text("❌ Неверный пароль. Попробуй ещё раз:")
        return

async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    user = query.from_user

    if data == "admin_orders":
        if user.id not in admins:
            await query.edit_message_text("❌ Ты не админ. Напиши /admin")
            return
        if not orders:
            await query.edit_message_text("📦 Заказов пока нет.", reply_markup=admin_menu())
            return
        text = "📦 Все заказы LUNEX:\n\n"
        for oid, o in orders.items():
            text += f"№{oid:03d} | {o['stars']}⭐ | {o['price']}₸ | @{o['username']} | {o.get('status','?')}\n"
        await query.edit_message_text(text, reply_markup=admin_menu())
        return

    if data == "admin_stats":
        if user.id not in admins:
            await query.edit_message_text("❌ Ты не админ.")
            return
        total = sum(o['price'] for o in orders.values())
        await query.edit_message_text(f"📊 Статистика LUNEX:\n\nВсего заказов: {len(orders)}\nСумма: {total}₸", reply_markup=admin_menu())
        return

    if data == "admin_logout":
        admins.discard(user.id)
        await query.edit_message_text("🚪 Ты вышел из админки. Для входа снова напиши /admin")
        return

    if data in ["buy", "prices"]:
        text = "🌙 LUNEX — Цены:\n\n"
        kb = []
        for k, (stars, price) in PRICES.items():
            text += f"{stars} ⭐ — {price}₸\n"
            kb.append([InlineKeyboardButton(f"{stars} ⭐ — {price}₸", callback_data=k)])
        kb.append([InlineKeyboardButton("⬅️ Назад", callback_data="back")])
        try:
            await query.message.reply_photo(photo=open("prices.jpg", "rb"), caption=text, reply_markup=InlineKeyboardMarkup(kb))
        except:
            await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(kb))

    elif data.startswith("buy_"):
        global order_counter
        stars, price = PRICES[data]
        order_id = order_counter
        order_counter += 1
        orders[order_id] = {"stars": stars, "price": price, "user_id": user.id, "username": user.username, "name": user.first_name, "status": "NE_OPLACHEN"}
        context.user_data["current_order"] = order_id
        text = (f"🧾 LUNEX | Заказ №{order_id:03d}\nЗвёзды: {stars} штук\nЦена: {price} тенге\nОплата на номер:\n{SELLER_NUMBER} — {SELLER_NAME}\n\nСтатус: ❌ НЕ ОПЛАЧЕН\n\nОплати и отправь чек сюда 👇")
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("📸 Отправить чек на проверку", callback_data=f"send_chek_{order_id}")]]))

    elif data.startswith("send_chek_"):
        order_id = int(data.split("_")[-1])
        context.user_data["waiting_chek_for"] = order_id
        await query.edit_message_text(f"📸 Заказ №{order_id:03d}\n\nКинь фото чека сюда в чат.\nБот отправит его на проверку продавцу.")

    elif data.startswith("confirm_"):
        if user.id not in admins:
            await query.answer("❌ Только админ может подтверждать!", show_alert=True)
            return
        order_id = int(data.split("_")[-1])
        o = orders.get(order_id)
        if not o: return
        o["status"] = "OPLACHEN"
        pdf_file = make_pdf(order_id, o["stars"], o["price"], o["username"] or "user")
        await context.bot.send_message(o["user_id"], f"✅ Принято!\n\n🧾 LUNEX | Заказ №{order_id:03d}\nЗвёзды: {o['stars']} штук\nЦена: {o['price']} тенге\nСтатус: ✅ ОПЛАЧЕН\n\nПодарок придёт не позже 5 часов! ⏳")
        await context.bot.send_document(o["user_id"], document=open(pdf_file, "rb"), caption="🧾 Твой чек от LUNEX. Сохрани его!")
        await context.bot.send_message(user.id, f"✅ Ты подтвердил заказ №{order_id:03d}\n\nКидайте подарок этому пользователю: @{o['username']}\nИмя: {o['name']}\nЗвёзды: {o['stars']} штук")
        await context.bot.send_message(o["user_id"], "Не желаете поблагодарить автора? ❤️", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("Да 💸", callback_data=f"thanks_yes_{order_id}"), InlineKeyboardButton("Нет", callback_data=f"thanks_no_{order_id}")]]))
        await query.edit_message_text(f"✅ Заказ №{order_id:03d} подтверждён.")
        if os.path.exists(pdf_file): os.remove(pdf_file)

    elif data.startswith("reject_"):
        if user.id not in admins:
            await query.answer("❌ Только админ!", show_alert=True)
            return
        order_id = int(data.split("_")[-1])
        o = orders.get(order_id)
        await context.bot.send_message(o["user_id"], f"❌ Чек по заказу №{order_id:03d} не подошёл. Отправь правильный чек.")
        await query.edit_message_text("❌ Заказ отклонён.")

    elif data.startswith("thanks_yes_"):
        await query.edit_message_text(f"💸 Спасибо!\n\nЧаевые сюда:\n{AUTHOR_NUMBER} — {AUTHOR_NAME}\n\nЛюбая сумма — приятно! ❤️")
    elif data.startswith("thanks_no_"):
        await query.edit_message_text("Спасибо за заказ, ждём вас в LUNEX! 🌙⭐")
    elif data == "back":
        await query.edit_message_text("🌙 LUNEX — главное меню", reply_markup=main_menu())
    elif data == "support":
        await query.edit_message_text(f"🆘 Поддержка LUNEX: @{SUPPORT_USERNAME}\n\nНапиши продавцу, отвечает быстро!", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("✉️ Написать продавцу", url=f"https://t.me/{SUPPORT_USERNAME}"), InlineKeyboardButton("⬅️ Назад", callback_data="back")]]))

async def photo_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    order_id = context.user_data.get("waiting_chek_for")
    if not order_id:
        await update.message.reply_text("Сначала выбери пакет в /start")
        return
    o = orders[order_id]
    user = update.effective_user
    photo = update.message.photo[-1]
    if not admins:
        await update.message.reply_text("⏳ Продавец пока не в сети, но чек сохранён. Он проверит как зайдёт в /admin")
        o["chek_photo"] = photo.file_id
        return
    for admin_id in list(admins):
        await context.bot.send_photo(admin_id, photo=photo.file_id, caption=f"🧾 LUNEX | Чек на проверку!\n\nЗаказ №{order_id:03d}\nЗвёзды: {o['stars']} штук\nЦена: {o['price']} тенге\nОт: @{user.username} ({user.first_name})\n\nПроверь чек!", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("✅ Да, принято", callback_data=f"confirm_{order_id}"), InlineKeyboardButton("❌ Нет, отклонить", callback_data=f"reject_{order_id}")]]))
    await update.message.reply_text(f"⏳ Чек по заказу №{order_id:03d} отправлен на проверку продавцу.")
    context.user_data["waiting_chek_for"] = None

if __name__ == "__main__":
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("admin", admin_cmd))
    app.add_handler(CallbackQueryHandler(buttons))
    app.add_handler(MessageHandler(filters.PHOTO, photo_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, admin_text_handler))
    print("LUNEX запущен!")
    app.run_polling()
