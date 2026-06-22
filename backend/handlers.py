import datetime
import logging
from aiogram import Router, F, Bot
from aiogram.filters import Command, CommandObject
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery, InputMediaPhoto, InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton
from backend.config import settings
from backend.database import db
from backend.states import RegistrationStates, BookingStates, AdminStates
from backend.keyboards import (
    TRANSLATIONS,
    get_language_keyboard,
    get_register_keyboard,
    get_phone_keyboard,
    get_main_menu,
    get_rooms_keyboard,
    get_room_action_keyboard,
    get_payment_keyboard,
    get_admin_booking_keyboard,
    get_admin_panel_keyboard,
    get_room_types_keyboard,
    get_rooms_by_type_keyboard
)
from google import genai
from google.genai import types

logger = logging.getLogger(__name__)
router = Router()

# Initialize Gemini Client
gemini_client = None
if settings.GEMINI_API_KEY:
    try:
        gemini_client = genai.Client(api_key=settings.GEMINI_API_KEY)
        logger.info("Successfully initialized Gemini AI client.")
    except Exception as e:
        logger.error(f"Failed to initialize Gemini AI client: {e}")

# Initialize Groq Client for Voice-to-Text Whisper API
import os
import uuid
from groq import AsyncGroq

groq_client = None
if settings.GROQ_API_KEY:
    try:
        groq_client = AsyncGroq(api_key=settings.GROQ_API_KEY)
        logger.info("Successfully initialized Groq AI client.")
    except Exception as e:
        logger.error(f"Failed to initialize Groq AI client: {e}")
else:
    # Also check env variable directly just in case
    env_groq_key = os.environ.get("GROQ_API_KEY")
    if env_groq_key:
        try:
            groq_client = AsyncGroq(api_key=env_groq_key)
            logger.info("Successfully initialized Groq AI client from environment.")
        except Exception as e:
            logger.error(f"Failed to initialize Groq AI client from environment: {e}")

# Helper: Get translation language code for a user
async def get_user_lang(tg_id: str) -> str:
    user = db.get_user(tg_id)
    if user and user.get("Language"):
        return user["Language"]
    return "uz" # Default to Uzbek

def is_room_available(room: dict) -> bool:
    if not room:
        return False
    status = str(room.get("Status")).strip().lower()
    return status in ["available", "bo'sh", "bo`sh", "bosh"]


import re

def get_gemini_system_instruction() -> str:
    # Fetch rooms from DB
    try:
        rooms = db.get_all_rooms_raw()
    except Exception as err:
        logger.error(f"Error fetching rooms for system instruction: {err}")
        rooms = []
        
    # Group rooms by type for a concise summary
    room_types_summary = {}
    for r in rooms:
        rtype = r.get("Room Type", "Standard")
        if rtype not in room_types_summary:
            room_types_summary[rtype] = {
                "price": r.get("Price", 80),
                "desc": r.get("Description", ""),
                "image": r.get("Image URL", ""),
                "numbers": []
            }
        room_types_summary[rtype]["numbers"].append(str(r.get("Room Number", "")))
        
    rooms_text = ""
    for rtype, info in room_types_summary.items():
        rooms_text += (
            f"- **{rtype} xonasi**: Narxi ${info['price']}/kun. Xonalar: {', '.join(info['numbers'])}.\n"
            f"  Ta'rif: {info['desc']}\n"
            f"  Rasm URL: {info['image']}\n"
        )
        
    system_instruction = (
        "Siz Velora Hotel mehmonxonasining aqlli, xushmuomala va premium AI yordamchisiz (Concierge). "
        "Mehmonxona Toshkent markazida joylashgan. Telefon: +998 71 123 45 67. "
        "Karta egasi Ahror Fayzullayev.\n\n"
        "Mehmonxonamizdagi joriy xonalar haqida ma'lumotlar:\n"
        f"{rooms_text}\n"
        "Foydalanuvchi qaysi tilda (O'zbek, Rus yoki Ingliz) gapirsa, o'sha tilda juda xushmuomala javob bering.\n"
        "Agar mehmon xonalar haqida so'rasa yoki rasm/ma'lumot ko'rsatishni so'rasa (masalan, 'eng chiroyli xonaning rasmini ko'rsat', 'lyuks xona bormi', 'standard xona rasmini tashla' va h.k.), "
        "o'sha xonaning barcha tafsilotlarini tushuntirib bering va javobingizda albatta uning Rasm URL manzilini matnda aniq ko'rsating. "
        "Bizning telegram botimiz javobingizda rasm URL manzilini ko'rsa, uni avtomatik ravishda chiroyli foto ko'rinishida yuboradi. Shuning uchun mos xonaning rasm URL manzilini javobga qo'shishni unutmang."
    )
    return system_instruction

async def send_concierge_response(message: Message, response_text: str):
    # Search for any image URL inside the response
    img_match = re.search(r'https://[^\s)"]+(?:\.jpg|\.png|\.jpeg|unsplash\.com[^\s)"]+)', response_text)
    
    if img_match:
        img_url = img_match.group(0)
        # Clean the Markdown image markup from the text if it is present
        cleaned_text = re.sub(r'!\[.*?\]\(https://[^\s)]+\)', '', response_text)
        # Also clean raw url if it is standing alone, but leaving text intact
        cleaned_text = cleaned_text.replace(img_url, "").strip()
        
        # If the text becomes empty, give it a default description
        if not cleaned_text:
            cleaned_text = "Mana siz so'ragan xona ko'rinishi va ma'lumotlari:"
            
        try:
            await message.answer_photo(photo=img_url, caption=cleaned_text[:1024])
            return
        except Exception as e:
            logger.error(f"Failed to send image {img_url}: {e}")
            
    await message.answer(response_text)


# ---------------- COMMANDS ----------------


# ---------------- COMMANDS ----------------


@router.message(Command("start"))
async def cmd_start(message: Message, command: CommandObject, state: FSMContext):
    await state.clear()
    
    # Store deep link start parameter (e.g., book_101) if present
    args = command.args
    if args and args.startswith("book_"):
        await state.update_data(deep_link_room=args.replace("book_", ""))

    # Prompt language choice first
    await message.answer(
        "🌟 Velora Hotel - Premium stay.\nChoose your language / Tilni tanlang / Выберите язык:",
        reply_markup=get_language_keyboard()
    )


@router.callback_query(F.data.startswith("lang_"))
async def callback_language(callback: CallbackQuery, state: FSMContext):
    lang = callback.data.split("_")[1]
    tg_id = str(callback.from_user.id)
    
    await state.update_data(lang=lang)
    
    user = db.get_user(tg_id)
    if user:
        # User is already registered in standard Users table, let's update language and show main menu
        db.update_user_language(tg_id, lang)
        t = TRANSLATIONS[lang]
        await callback.message.delete()
        await callback.message.answer(t["welcome"], reply_markup=get_main_menu(lang))
        await callback.answer()
        return

    # User is registering/syncing. Set FSM state and request contact
    await state.set_state(RegistrationStates.waiting_for_phone)
    
    phone_prompt = {
        "uz": "📱 Iltimos, shaxsingizni tasdiqlash uchun telefon raqamingizni yuboring (pastdagi tugma orqali):",
        "ru": "📱 Пожалуйста, отправьте свой номер телефона для подтверждения личности (используя кнопку ниже):",
        "en": "📱 Please send your phone number to verify your identity (using the button below):"
    }.get(lang, "📱 Iltimos, shaxsingizni tasdiqlash uchun telefon raqamingizni yuboring:")
    
    btn_text = {
        "uz": "📱 Telefon raqamni yuborish",
        "ru": "📱 Отправить номер телефона",
        "en": "📱 Send Phone Number"
    }.get(lang, "📱 Telefon raqamni yuborish")
    
    keyboard = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=btn_text, request_contact=True)]],
        resize_keyboard=True,
        one_time_keyboard=True
    )
    
    await callback.message.delete()
    await callback.message.answer(phone_prompt, reply_markup=keyboard)
    await callback.answer()


@router.message(RegistrationStates.waiting_for_phone, F.contact)
@router.message(F.contact)
async def process_guest_contact_sync(message: Message, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "uz")
    t = TRANSLATIONS[lang]
    
    phone = message.contact.phone_number
    chat_id = str(message.chat.id)
    f_i_sh = message.from_user.full_name or "Mehmon"
    
    try:
        # Try to sync Chat_ID in "Mehmonlar" sheet if possible (AppSheet compatibility)
        try:
            db.find_and_sync_guest(phone, chat_id)
        except Exception as sync_err:
            logger.warning(f"Sheets guest sync bypassed: {sync_err}")
            
        # Try to register user in standard Users table
        try:
            db.create_user(
                tg_id=chat_id,
                language=lang,
                name=f_i_sh,
                phone=phone,
                username=message.from_user.username or ""
            )
        except Exception as db_err:
            logger.warning(f"Could not register user in Sheets: {db_err}")

        # Localized confirmation message
        success_msg = {
            "uz": "✅ Telefon raqamingiz muvaffaqiyatli tasdiqlandi! Velora Hotel ekotizimiga xush kelibsiz.",
            "ru": "✅ Ваш номер телефона успешно подтвержден! Добро пожаловать в экосистему Velora Hotel.",
            "en": "✅ Your phone number has been successfully verified! Welcome to Velora Hotel ecosystem."
        }.get(lang, "✅ Telefon raqamingiz muvaffaqiyatli tasdiqlandi!")

        # Retrieve pending deep link booking details
        deep_link_room = data.get("deep_link_room")
        await state.clear()
        
        await message.answer(success_msg, reply_markup=get_main_menu(lang))
        
        if deep_link_room:
            room = db.get_room(deep_link_room)
            if room and is_room_available(room):
                await state.update_data(room_number=deep_link_room, price=float(room["Price"]))
                await state.set_state(BookingStates.waiting_for_days)
                await message.answer(
                    t["room_detail"].format(
                        number=room["Room Number"],
                        type=room["Room Type"],
                        price=room["Price"],
                        desc=room["Description"]
                    )
                )
                await message.answer(t["ask_days"])
            
    except Exception as e:
        logger.error(f"Error in process_guest_contact_sync: {e}", exc_info=True)
        await message.answer(f"⚠️ Xatolik yuz berdi: {str(e)}")



# ---------------- MAIN REPLY MENU HANDLERS ----------------

@router.message(F.text.in_([TRANSLATIONS["uz"]["menu_rooms"], TRANSLATIONS["ru"]["menu_rooms"], TRANSLATIONS["en"]["menu_rooms"]]))
async def menu_rooms_list(message: Message):
    lang = await get_user_lang(str(message.from_user.id))
    t = TRANSLATIONS[lang]
    await message.answer(t["select_room"], reply_markup=get_room_types_keyboard(lang))

@router.message(F.text.in_([
    TRANSLATIONS["uz"]["room_type_standard"], TRANSLATIONS["ru"]["room_type_standard"], TRANSLATIONS["en"]["room_type_standard"],
    TRANSLATIONS["uz"]["room_type_luxury"], TRANSLATIONS["ru"]["room_type_luxury"], TRANSLATIONS["en"]["room_type_luxury"],
    TRANSLATIONS["uz"]["room_type_family"], TRANSLATIONS["ru"]["room_type_family"], TRANSLATIONS["en"]["room_type_family"]
]))
async def show_rooms_by_type(message: Message):
    lang = await get_user_lang(str(message.from_user.id))
    t = TRANSLATIONS[lang]
    
    # Determine the selected type
    text = message.text
    if text in [TRANSLATIONS["uz"]["room_type_standard"], TRANSLATIONS["ru"]["room_type_standard"], TRANSLATIONS["en"]["room_type_standard"]]:
        room_type = "standard"
    elif text in [TRANSLATIONS["uz"]["room_type_luxury"], TRANSLATIONS["ru"]["room_type_luxury"], TRANSLATIONS["en"]["room_type_luxury"]]:
        room_type = "luxury"
    else:
        room_type = "family"
        
    rooms = db.get_all_rooms_raw()
    category_images = {
        "standard": "https://images.unsplash.com/photo-1611891487122-2075b9624428?auto=format&fit=crop&w=800&q=80",
        "luxury": "https://images.unsplash.com/photo-1590490360182-c33d57733427?auto=format&fit=crop&w=800&q=80",
        "family": "https://images.unsplash.com/photo-1566665797739-1674de7a421a?auto=format&fit=crop&w=800&q=80"
    }
    img_url = category_images.get(room_type)
    try:
        await message.answer_photo(
            photo=img_url,
            caption=t["select_room"],
            reply_markup=get_rooms_by_type_keyboard(room_type, rooms)
        )
    except Exception as e:
        logger.error(f"Error sending category photo: {e}")
        await message.answer(t["select_room"], reply_markup=get_rooms_by_type_keyboard(room_type, rooms))

@router.message(F.text.in_([TRANSLATIONS["uz"]["back_to_menu"], TRANSLATIONS["ru"]["back_to_menu"], TRANSLATIONS["en"]["back_to_menu"]]))
async def go_to_main_menu(message: Message):
    lang = await get_user_lang(str(message.from_user.id))
    t = TRANSLATIONS[lang]
    await message.answer(t["welcome"], reply_markup=get_main_menu(lang))

@router.message(F.text.in_([TRANSLATIONS["uz"]["menu_about"], TRANSLATIONS["ru"]["menu_about"], TRANSLATIONS["en"]["menu_about"]]))
async def menu_about(message: Message):
    lang = await get_user_lang(str(message.from_user.id))
    await message.answer(TRANSLATIONS[lang]["about_text"])

@router.message(F.text.in_([TRANSLATIONS["uz"]["menu_contact"], TRANSLATIONS["ru"]["menu_contact"], TRANSLATIONS["en"]["menu_contact"]]))
async def menu_contact(message: Message):
    lang = await get_user_lang(str(message.from_user.id))
    await message.answer(TRANSLATIONS[lang]["contact_text"])
    # Send map pin
    await message.answer_location(latitude=41.3129, longitude=69.2801) # Near Amir Temur Sq Tashkent

@router.message(F.text.in_([TRANSLATIONS["uz"]["menu_settings"], TRANSLATIONS["ru"]["menu_settings"], TRANSLATIONS["en"]["menu_settings"]]))
async def menu_settings(message: Message):
    lang = await get_user_lang(str(message.from_user.id))
    await message.answer(TRANSLATIONS[lang]["settings_text"], reply_markup=get_language_keyboard())

# ---------------- BOOKING FLOW ----------------

@router.callback_query(F.data.startswith("room_select_"))
async def callback_room_select(callback: CallbackQuery):
    room_num = callback.data.split("_")[2]
    lang = await get_user_lang(str(callback.from_user.id))
    t = TRANSLATIONS[lang]
    
    room = db.get_room(room_num)
    if not room:
        await callback.answer(f"Room {room_num} not found.")
        return
        
    caption = t["room_detail"].format(
        number=room["Room Number"],
        type=room["Room Type"],
        price=room["Price"],
        desc=room["Description"]
    )
    
    await callback.message.delete()
    
    # Send photo with details
    img_url = room.get("Image URL")
    try:
        if img_url:
            await callback.message.answer_photo(
                photo=img_url,
                caption=caption,
                reply_markup=get_room_action_keyboard(lang, room_num)
            )
        else:
            await callback.message.answer(
                caption,
                reply_markup=get_room_action_keyboard(lang, room_num)
            )
    except Exception as e:
        logger.error(f"Error sending room photo: {e}")
        # Fallback to text message
        await callback.message.answer(
            caption,
            reply_markup=get_room_action_keyboard(lang, room_num)
        )
    await callback.answer()

@router.callback_query(F.data.startswith("room_book_"))
async def callback_room_book(callback: CallbackQuery, state: FSMContext):
    room_num = callback.data.split("_")[2]
    lang = await get_user_lang(str(callback.from_user.id))
    t = TRANSLATIONS[lang]
    
    room = db.get_room(room_num)
    if not room or not is_room_available(room):
        await callback.answer("Room is no longer available.")
        return
        
    await state.update_data(room_number=room_num, price=float(room["Price"]))
    await state.set_state(BookingStates.waiting_for_days)
    
    await callback.message.delete()
    await callback.message.answer(t["ask_days"])
    await callback.answer()

@router.callback_query(F.data.startswith("rooms_back_"))
@router.callback_query(F.data == "rooms_back")
async def callback_rooms_back(callback: CallbackQuery):
    lang = await get_user_lang(str(callback.from_user.id))
    t = TRANSLATIONS[lang]
    
    # Extract room number if present
    room_type = "standard"
    if "_" in callback.data:
        parts = callback.data.split("_")
        if len(parts) >= 3:
            try:
                room_num = int(parts[2])
                if 11 <= room_num <= 20:
                    room_type = "luxury"
                elif 21 <= room_num <= 30:
                    room_type = "family"
            except ValueError:
                pass
                
    rooms = db.get_all_rooms_raw()
    await callback.message.delete()
    
    category_images = {
        "standard": "https://images.unsplash.com/photo-1611891487122-2075b9624428?auto=format&fit=crop&w=800&q=80",
        "luxury": "https://images.unsplash.com/photo-1590490360182-c33d57733427?auto=format&fit=crop&w=800&q=80",
        "family": "https://images.unsplash.com/photo-1566665797739-1674de7a421a?auto=format&fit=crop&w=800&q=80"
    }
    img_url = category_images.get(room_type)
    try:
        await callback.message.answer_photo(
            photo=img_url,
            caption=t["select_room"],
            reply_markup=get_rooms_by_type_keyboard(room_type, rooms)
        )
    except Exception as e:
        logger.error(f"Error sending category photo on back: {e}")
        await callback.message.answer(t["select_room"], reply_markup=get_rooms_by_type_keyboard(room_type, rooms))
    await callback.answer()

@router.message(BookingStates.waiting_for_days)
async def process_days(message: Message, state: FSMContext):
    lang = await get_user_lang(str(message.from_user.id))
    t = TRANSLATIONS[lang]
    
    try:
        days = int(message.text.strip())
        if days <= 0:
            raise ValueError()
    except ValueError:
        await message.answer(t["invalid_days"])
        return
        
    data = await state.get_data()
    room_num = data["room_number"]
    price = data["price"]
    total = price * days
    
    await state.update_data(days=days, total_price=total)
    await state.set_state(BookingStates.waiting_for_receipt)
    
    invoice_text = t["invoice"].format(
        total=total,
        card=settings.CARD_NUMBER,
        owner=settings.CARD_OWNER
    )
    
    await message.answer(invoice_text, parse_mode="Markdown", reply_markup=get_payment_keyboard(lang))

@router.callback_query(BookingStates.waiting_for_receipt, F.data == "pay_upload_receipt")
async def callback_pay_receipt(callback: CallbackQuery):
    lang = await get_user_lang(str(callback.from_user.id))
    await callback.message.answer(TRANSLATIONS[lang]["ask_receipt"])
    await callback.answer()

@router.message(BookingStates.waiting_for_receipt, F.photo)
async def process_receipt(message: Message, state: FSMContext, bot: Bot):
    tg_id = str(message.from_user.id)
    lang = await get_user_lang(tg_id)
    t = TRANSLATIONS[lang]
    
    data = await state.get_data()
    room_num = data["room_number"]
    days = data["days"]
    total_price = data["total_price"]
    
    # Download photo
    photo = message.photo[-1]
    filename = f"receipt_{tg_id}_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
    filepath = settings.UPLOADS_DIR / filename
    
    await bot.download(photo.file_id, destination=str(filepath))
    
    receipt_url = f"{settings.BACKEND_URL}/uploads/{filename}"
    booking_id = f"BK-{uuid_booking_id()}"
    
    # Save booking & set room booked
    db.create_booking(
        booking_id=booking_id,
        user_id=tg_id,
        room_num=room_num,
        days=days,
        total_price=total_price,
        receipt_url=receipt_url,
        status="Pending"
    )
    db.update_room_status(room_num, "Booked")
    
    user = db.get_user(tg_id)
    user_fullname = user.get("Full Name") if user else message.from_user.full_name
    phone = user.get("Phone Number") if user else "N/A"
    username = message.from_user.username or "N/A"
    
    # Reset State
    await state.clear()
    await message.answer(t["booking_success"], reply_markup=get_main_menu(lang))
    
    # Forward to Super Admin
    admin_caption = t["admin_new_booking"].format(
        booking_id=booking_id,
        name=user_fullname,
        username=username,
        phone=phone,
        room=room_num,
        days=days,
        total=total_price
    )
    
    try:
        # Try sending to configured admin chat ID
        await bot.send_photo(
            chat_id=settings.ADMIN_CHAT_ID,
            photo=photo.file_id,
            caption=admin_caption,
            reply_markup=get_admin_booking_keyboard(booking_id, lang)
        )
    except Exception as e:
        logger.error(f"Failed to forward booking receipt to admin chat {settings.ADMIN_CHAT_ID}: {e}")

def uuid_booking_id():
    import uuid
    return uuid.uuid4().hex[:6].upper()

# ---------------- SUPER ADMIN CALLBACK HANDLERS ----------------

@router.callback_query(F.data.startswith("admin_approve_"))
async def callback_admin_approve(callback: CallbackQuery, bot: Bot):
    booking_id = callback.data.split("_")[2]
    
    # Fetch details
    bookings = db.get_bookings()
    booking = None
    for b in bookings:
        if str(b.get("Booking ID")) == str(booking_id):
            booking = b
            break
            
    if not booking:
        await callback.answer("Booking record not found.")
        return
        
    user_id = str(booking.get("User ID"))
    room_number = str(booking.get("Room Number"))
    
    # Update Booking Status
    db.update_booking_status(booking_id, "Approved")
    
    # Update room to Booked
    db.update_room_status(room_number, "Booked")
    
    # Notify user in their language
    user_lang = await get_user_lang(user_id)
    user_msg = TRANSLATIONS[user_lang]["booking_approved"].format(room_number=room_number)
    try:
        await bot.send_message(chat_id=user_id, text=user_msg)
    except Exception as e:
        logger.warning(f"Could not notify user {user_id} of approval: {e}")
        
    await callback.message.edit_reply_markup(reply_markup=None)
    await callback.message.answer(f"✅ Booking {booking_id} approved. Guest notified.")
    await callback.answer()

@router.callback_query(F.data.startswith("admin_reject_"))
async def callback_admin_reject(callback: CallbackQuery, bot: Bot):
    booking_id = callback.data.split("_")[2]
    
    bookings = db.get_bookings()
    booking = None
    for b in bookings:
        if str(b.get("Booking ID")) == str(booking_id):
            booking = b
            break
            
    if not booking:
        await callback.answer("Booking record not found.")
        return
        
    user_id = str(booking.get("User ID"))
    room_number = str(booking.get("Room Number"))
    
    # Update Booking Status to Rejected
    db.update_booking_status(booking_id, "Rejected")
    
    # Reset room status to Available
    db.update_room_status(room_number, "Available")
    
    # Notify user
    user_lang = await get_user_lang(user_id)
    user_msg = TRANSLATIONS[user_lang]["booking_rejected"]
    try:
        await bot.send_message(chat_id=user_id, text=user_msg)
    except Exception as e:
        logger.warning(f"Could not notify user {user_id} of rejection: {e}")
        
    await callback.message.edit_reply_markup(reply_markup=None)
    await callback.message.answer(f"❌ Booking {booking_id} rejected. Room {room_number} set back to Available. Guest notified.")
    await callback.answer()

# ---------------- SUPER ADMIN FSM LOGIN & PANEL ----------------

@router.message(Command("admin_panel"))
async def cmd_admin_panel(message: Message, state: FSMContext):
    await state.clear()
    await state.set_state(AdminStates.waiting_for_username)
    await message.answer("👤 Enter admin username:")

@router.message(AdminStates.waiting_for_username)
async def admin_username(message: Message, state: FSMContext):
    username = message.text.strip()
    if username == settings.ADMIN_USERNAME:
        await state.update_data(username=username)
        await state.set_state(AdminStates.waiting_for_password)
        await message.answer("🔑 Enter admin password:")
    else:
        await message.answer("Incorrect username. Access denied.")
        await state.clear()

@router.message(AdminStates.waiting_for_password)
async def admin_password(message: Message, state: FSMContext):
    password = message.text.strip()
    if password == settings.ADMIN_PASSWORD:
        await state.set_state(AdminStates.in_panel)
        await message.answer(
            "👑 VELORA HOTEL SUPER ADMIN PANEL\nSelect operational task:",
            reply_markup=get_admin_panel_keyboard()
        )
    else:
        await message.answer("Incorrect password. Access denied.")
        await state.clear()

@router.callback_query(F.data == "admin_stats")
async def admin_stats_callback(callback: CallbackQuery):
    rooms = db.get_all_rooms()
    bookings = db.get_bookings()
    
    total = len(rooms)
    avail = len([r for r in rooms if str(r.get("Status")).strip().lower() == "available"])
    booked = len([r for r in rooms if str(r.get("Status")).strip().lower() == "booked"])
    cleaning = len([r for r in rooms if str(r.get("Status")).strip().lower() == "cleaning"])
    
    stats_text = (
        f"📊 **Velora Hotel Live Stats**\n\n"
        f"🚪 Total Rooms: {total}\n"
        f"🟢 Available: {avail}\n"
        f"🔴 Booked: {booked}\n"
        f"🟡 Cleaning: {cleaning}\n\n"
        f"📝 Total Booking Requests: {len(bookings)}\n"
    )
    await callback.message.answer(stats_text, parse_mode="Markdown")
    await callback.answer()

@router.callback_query(F.data == "admin_rooms")
async def admin_rooms_callback(callback: CallbackQuery):
    rooms = db.get_all_rooms_raw()
    text = "🛏️ **Room Status Management**\n\n"
    keyboard = []
    row = []
    
    for r in rooms:
        status_emoji = "🟢" if r["Status"] == "Available" else "🔴" if r["Status"] == "Booked" else "🟡"
        text += f"{status_emoji} Room {r['Room Number']}: {r['Status']} ({r['Room Type']} - ${r['Price']})\n"
        
        # Create buttons to toggle status directly
        next_status = "Cleaning" if r["Status"] == "Available" else "Available" if r["Status"] == "Cleaning" else "Available"
        next_emoji = "🧹" if next_status == "Cleaning" else "🟢"
        btn = InlineKeyboardButton(
            text=f"{r['Room Number']} ➡️ {next_emoji}", 
            callback_data=f"admin_roomstatus_{r['Room Number']}_{next_status}"
        )
        row.append(btn)
        if len(row) == 3:
            keyboard.append(row)
            row = []
            
    if row:
        keyboard.append(row)
        
    await callback.message.answer(text, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(inline_keyboard=keyboard))
    await callback.answer()

@router.callback_query(F.data.startswith("admin_roomstatus_"))
async def admin_roomstatus_change(callback: CallbackQuery):
    parts = callback.data.split("_")
    room_number = parts[2]
    new_status = parts[3]
    
    db.update_room_status(room_number, new_status)
    await callback.answer(f"Room {room_number} status updated to {new_status}!")
    # Send refreshed menu
    await admin_rooms_callback(callback)

@router.callback_query(F.data == "admin_bookings")
async def admin_bookings_callback(callback: CallbackQuery):
    bookings = db.get_bookings()
    if not bookings:
        await callback.message.answer("No bookings logged in database.")
        await callback.answer()
        return
        
    text = "📝 **Last 5 Bookings**\n\n"
    for b in bookings[-5:]:
        text += (
            f"ID: `{b.get('Booking ID')}` | Room: `{b.get('Room Number')}`\n"
            f"Stay: `{b.get('Days')} days` | Total: `${b.get('Total Price')}`\n"
            f"Status: *{b.get('Status')}*\n"
            f"Receipt: [View Receipt]({b.get('Receipt URL')})\n"
            f"-----------------------------------\n"
        )
    await callback.message.answer(text, parse_mode="Markdown")
    await callback.answer()

@router.callback_query(F.data == "admin_users")
async def admin_users_callback(callback: CallbackQuery):
    count = 0
    if db.is_connected:
        try:
            users_sheet = db.spreadsheet.worksheet("Users")
            count = len(users_sheet.get_all_records())
        except Exception:
            count = len(db.fallback_db.users)
    else:
        count = len(db.fallback_db.users)
        
    await callback.message.answer(f"👥 Total registered guests in database: {count}")
    await callback.answer()


# ---------------- OVOZLI XABARLAR BILAN ISHLASH (GROQ WHISPER + GEMINI) ----------------

@router.message(F.voice)
async def voice_message_handler(message: Message, state: FSMContext, bot: Bot):
    # Check if the user is in any FSM state
    current_state = await state.get_state()
    if current_state is not None:
        return

    # Check if Groq client is configured
    if not groq_client:
        await message.answer("Tizimda Groq API tokeni sozlanmagan. Iltimos, .env faylida GROQ_API_KEY ni sozlang.")
        return

    temp_filepath = None
    try:
        # Notify user that transcription is in progress
        status_msg = await message.answer("🎤 Ovozli xabaringiz qabul qilindi, matnga o'girilmoqda...")
        await message.bot.send_chat_action(chat_id=message.chat.id, action="upload_voice")

        # Define temporary local ogg file path
        voice = message.voice
        file_id = voice.file_id
        temp_filename = f"voice_{message.from_user.id}_{uuid.uuid4().hex}.ogg"
        temp_filepath = settings.UPLOADS_DIR / temp_filename

        # Download the voice file asynchronously
        await bot.download(file_id, destination=str(temp_filepath))

        # Groq API Whisper transcription with fallback and prompt to guide recognition
        prompt_text = "Velora Hotel, lyuks xona, standart xona, oilaviy xona, rasm, narxi, bron qilish, Toshkent, rasm ko'rsat"
        with open(temp_filepath, "rb") as file_to_transcribe:
            try:
                response = await groq_client.audio.transcriptions.create(
                    file=(temp_filename, file_to_transcribe),
                    model="whisper-large-v3-turbo",
                    language="uz",
                    prompt=prompt_text
                )
            except Exception as turbo_err:
                logger.warning(f"Whisper-turbo failed ({turbo_err}). Trying whisper-large-v3 fallback...")
                file_to_transcribe.seek(0)
                response = await groq_client.audio.transcriptions.create(
                    file=(temp_filename, file_to_transcribe),
                    model="whisper-large-v3",
                    language="uz",
                    prompt=prompt_text
                )
        
        user_text = response.text.strip() if response.text else ""

        if not user_text:
            await status_msg.delete()
            await message.answer("Kechirasiz, ovozli xabardan hech qanday matn aniqlanmadi. Iltimos, aniqroq gapirib qayta yuboring.")
            return

        # Delete status message
        await status_msg.delete()
        
        # Now pass the transcribed text to Gemini AI concierge
        if not gemini_client:
            await message.answer(f"🗣 **Siz dedingiz:** {user_text}\n\n⚠️ Gemini AI yordamchisi hozirda faol emas.")
            return
            
        system_instruction = get_gemini_system_instruction()
        
        await message.bot.send_chat_action(chat_id=message.chat.id, action="typing")
        
        gemini_response = gemini_client.models.generate_content(
            model='gemini-2.5-flash',
            contents=user_text,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction
            )
        )
        
        if gemini_response.text:
            await message.answer(f"🗣 **Siz dedingiz:** {user_text}")
            await send_concierge_response(message, gemini_response.text)
        else:
            await message.answer(f"🗣 **Siz dedingiz:** {user_text}\n\nKechirasiz, javobni tayyorlashda muammo yuz berdi.")

    except Exception as e:
        logger.error(f"Error in voice handler: {e}", exc_info=True)
        err_msg = str(e)
        if "rate_limit" in err_msg.lower() or "limit" in err_msg.lower() or "429" in err_msg:
            await message.answer("⚠️ Groq API so'rovlar cheklovi (Rate Limit) faollashdi. Odatda bepul Groq tokenlarida daqiqasiga 3 tagacha ovozli so'rovga ruxsat beriladi. Iltimos, 1 daqiqa kutib qayta urinib ko'ring.")
        else:
            await message.answer(f"⚠️ Ovozli xabarni matnga o'girishda xatolik yuz berdi: {err_msg}")
        
    finally:
        # Cleanup temporary file
        if temp_filepath and os.path.exists(temp_filepath):
            try:
                os.remove(temp_filepath)
                logger.info(f"Temporary file {temp_filepath} deleted successfully.")
            except Exception as cleanup_err:
                logger.error(f"Failed to delete temporary file {temp_filepath}: {cleanup_err}")


# ---------------- AQLLI GEMINI AI KONSYERJ INTEGRATSIYASI ----------------

@router.message(F.text)
async def gemini_chat_handler(message: Message, state: FSMContext):
    # Check if the user is in any FSM state
    current_state = await state.get_state()
    if current_state is not None:
        return
        
    # Get user language
    lang = await get_user_lang(str(message.from_user.id))
    
    # Check if text is one of the menu buttons in any language
    text = message.text.strip()
    menu_buttons = []
    for l in TRANSLATIONS:
        menu_buttons.extend([
            TRANSLATIONS[l]["menu_rooms"],
            TRANSLATIONS[l]["menu_about"],
            TRANSLATIONS[l]["menu_contact"],
            TRANSLATIONS[l]["menu_settings"],
            TRANSLATIONS[l]["register_btn"],
            TRANSLATIONS[l].get("share_contact_btn", ""),
            TRANSLATIONS[l]["back_to_menu"]
        ])
    
    if text in menu_buttons or text.startswith("/"):
        return
        
    if not gemini_client:
        await message.answer("Gemini AI is currently offline. Please configure GEMINI_API_KEY.")
        return

    # Call Gemini API
    system_instruction = get_gemini_system_instruction()
    
    await message.bot.send_chat_action(chat_id=message.chat.id, action="typing")
    
    try:
        response = gemini_client.models.generate_content(
            model='gemini-2.5-flash',
            contents=text,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction
            )
        )
        if response.text:
            await send_concierge_response(message, response.text)
        else:
            await message.answer("Kechirasiz, savolingizni tushuna olmadim.")
    except Exception as e:
        logger.error(f"Gemini API error: {e}")
        await message.answer("Kechirasiz, javob olishda xatolik yuz berdi. Iltimos, keyinroq qayta urinib ko'ring.")

