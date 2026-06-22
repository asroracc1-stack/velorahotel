import datetime
import logging
from aiogram import Router, F, Bot
from aiogram.filters import Command, CommandObject
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery, InputMediaPhoto, InlineKeyboardMarkup, InlineKeyboardButton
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

# ---------------- COMMANDS ----------------

@router.message(Command("start"))
async def cmd_start(message: Message, command: CommandObject, state: FSMContext):
    await state.clear()
    tg_id = str(message.from_user.id)
    username = message.from_user.username or ""
    
    # Store deep link start parameter (e.g., book_101)
    args = command.args
    deep_link_room = None
    if args and args.startswith("book_"):
        deep_link_room = args.replace("book_", "")
        await state.update_data(deep_link_room=deep_link_room)

    user = db.get_user(tg_id)
    if not user:
        # Prompt language choice
        await message.answer(
            "🌟 Velora Hotel - Premium stay.\nChoose your language / Tilni tanlang / Выберите язык:",
            reply_markup=get_language_keyboard()
        )
    else:
        # User is already registered
        lang = user.get("Language", "uz")
        t = TRANSLATIONS[lang]
        
        # If deep link booking is present, skip directly to booking flow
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
                return
            elif room:
                await message.answer(f"Room {deep_link_room} is currently {room['Status']}.")
        
        await message.answer(t["welcome"], reply_markup=get_main_menu(lang))

# ---------------- REGISTRATION FLOW ----------------

@router.callback_query(F.data.startswith("lang_"))
async def callback_language(callback: CallbackQuery, state: FSMContext):
    lang = callback.data.split("_")[1]
    tg_id = str(callback.from_user.id)
    
    user = db.get_user(tg_id)
    if user:
        # User exists, just updating settings language
        db.update_user_language(tg_id, lang)
        t = TRANSLATIONS[lang]
        await callback.message.delete()
        await callback.message.answer(t["reg_success"], reply_markup=get_main_menu(lang))
        await callback.answer()
        return

    # User is registering
    t = TRANSLATIONS[lang]
    await state.update_data(lang=lang)
    await callback.message.delete()
    await callback.message.answer(
        t["welcome"],
        reply_markup=get_register_keyboard(lang)
    )
    await callback.answer()

@router.message(F.text.in_([TRANSLATIONS["uz"]["register_btn"], TRANSLATIONS["ru"]["register_btn"], TRANSLATIONS["en"]["register_btn"]]))
async def start_registration(message: Message, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "uz")
    t = TRANSLATIONS[lang]
    
    await state.set_state(RegistrationStates.waiting_for_name)
    await message.answer(t["ask_name"])

@router.message(RegistrationStates.waiting_for_name)
async def process_name(message: Message, state: FSMContext):
    name = message.text.strip()
    data = await state.get_data()
    lang = data.get("lang", "uz")
    t = TRANSLATIONS[lang]
    
    await state.update_data(full_name=name)
    await state.set_state(RegistrationStates.waiting_for_phone)
    await message.answer(t["ask_phone"], reply_markup=get_phone_keyboard(lang))

@router.message(RegistrationStates.waiting_for_phone, F.contact)
@router.message(RegistrationStates.waiting_for_phone, F.text.regexp(r"^\+?[0-9]{9,15}$"))
async def process_phone(message: Message, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "uz")
    t = TRANSLATIONS[lang]
    
    if message.contact:
        phone = message.contact.phone_number
    else:
        phone = message.text.strip()
        
    tg_id = str(message.from_user.id)
    username = message.from_user.username or ""
    
    # Save to sheets
    db.create_user(
        tg_id=tg_id,
        language=lang,
        name=data["full_name"],
        phone=phone,
        username=username
    )
    
    # Check deep link start parameter
    deep_link_room = data.get("deep_link_room")
    
    await state.clear()
    await message.answer(t["reg_success"], reply_markup=get_main_menu(lang))
    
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
    system_instruction = (
        "Siz Velora Hotel mehmonxonasining aqlli, xushmuomala va lyuks yordamchisiz. "
        "Mehmonxona Toshkent markazida joylashgan. Telefon: +998 71 123 45 67. "
        "Karta egasi Ahror Fayzullayev. Foydalanuvchi qaysi tilda (O'zbek yoki Rus) gapirsa, "
        "o'sha tilda professional javob bering. Mehmonxona qoidalari va xizmatlari haqida chiroyli ma'lumot bering."
    )
    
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
            await message.answer(response.text)
        else:
            await message.answer("Kechirasiz, savolingizni tushuna olmadim.")
    except Exception as e:
        logger.error(f"Gemini API error: {e}")
        await message.answer("Kechirasiz, javob olishda xatolik yuz berdi. Iltimos, keyinroq qayta urinib ko'ring.")
