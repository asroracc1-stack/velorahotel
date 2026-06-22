from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton

# Localization Dictionary
TRANSLATIONS = {
    "uz": {
        "welcome": "Velora Hotel premium ekotizimiga xush kelibsiz! Iltimos, xizmatlardan to'liq foydalanish uchun ro'yxatdan o'ting.",
        "register_btn": "📝 Ro'yxatdan o'tish",
        "share_contact_btn": "📞 Telefon raqamni yuborish",
        "ask_name": "Iltimos, to'liq ism-sharifingizni (Familiya Ism) kiriting:",
        "ask_phone": "Iltimos, telefon raqamingizni yuboring (pastdagi tugma orqali):",
        "reg_success": "Tabriklaymiz, muvaffaqiyatli ro'yxatdan o'tdingiz!",
        "menu_rooms": "🛏️ Xonalar",
        "menu_about": "🏨 Mehmonxona haqida",
        "menu_contact": "📞 Aloqa/Manzil",
        "menu_settings": "⚙️ Sozlamalar",
        "about_text": "🏨 Velora Hotel - Premium darajadagi dam olish va qulaylik maskani.\n\nBizda siz uchun barcha sharoitlar yaratilgan: shinam xonalar, SPA, restoran, basseyn, fitnes zal va aeroport transferi.\n\nSizga eng oliy xizmatlarni taqdim etishdan mamnunmiz!",
        "contact_text": "📞 Aloqa va Manzil:\n\n📍 Manzil: Toshkent sh., Amir Temur ko'chasi, 12-uy\n📞 Telefon: +998 71 200 00 00\n✉️ Email: info@velorahotel.uz\n🌐 Website: www.velorahotel.uz",
        "settings_text": "⚙️ Sozlamalar:\n\nTilingizni o'zgartirishingiz mumkin:",
        "select_room": "Iltimos, xonani tanlang:",
        "no_rooms": "Hozirda bo'sh xonalar mavjud emas. Keyinroq urinib ko'ring.",
        "room_detail": "🚪 Xona {number}\n\n🛏️ Turi: {type}\n💰 Narxi: {price}$ / kuniga\n📝 Ta'rif: {desc}\n⚡ Status: Bo'sh",
        "book_btn": "⚡ Bron qilish",
        "ask_days": "Necha kunga band qilmoqchisiz?",
        "invalid_days": "Iltimos, faqat musbat son kiriting (masalan, 3):",
        "invoice": "💰 Jami summa: {total}$\n\n💳 To'lov kartasi:\n🔢 `{card}`\n👤 Egasi: {owner}\n\nIltimos, to'lovni amalga oshiring va pastdagi tugmani bosib to'lov chekini yuboring:",
        "send_receipt_btn": "✅ To'lov chekini yuborish",
        "ask_receipt": "Iltimos, to'lov chekini (rasm/skrinshot) yuboring:",
        "booking_success": "Buyurtmangiz qabul qilindi! Adminlarimiz chekni tekshirib, tez orada tasdiqlashadi. Rahmat!",
        "admin_new_booking": "🚨 YANGI BUYURTMA!\n\nID: {booking_id}\nUser: {name} (@{username})\nTel: {phone}\nXona: {room}\nKunlar: {days}\nJami: {total}$\n\nTasdiqlaysizmi?",
        "approve": "✅ Tasdiqlash",
        "reject": "❌ Rad etish",
        "booking_approved": "🎉 Buyurtmangiz tasdiqlandi! Xona {room_number} siz uchun band qilindi. Velora Hotel'da yoqimli dam olishingizni tilaymiz!",
        "booking_rejected": "❌ Buyurtmangiz rad etildi. Iltimos, to'lov ma'lumotlarini tekshiring yoki administrator bilan bog'laning.",
        "back_to_menu": "🔙 Orqaga",
        "room_type_standard": "🛏️ Standart",
        "room_type_luxury": "✨ Lyuks",
        "room_type_family": "👨‍👩‍👧‍👦 Oilaviy",
    },
    "ru": {
        "welcome": "Добро пожаловать в премиальную экосистему Velora Hotel! Пожалуйста, зарегистрируйтесь, чтобы воспользоваться услугами.",
        "register_btn": "📝 Регистрация",
        "share_contact_btn": "📞 Отправить номер телефона",
        "ask_name": "Пожалуйста, введите свое полное имя (Фамилия Имя):",
        "ask_phone": "Пожалуйста, отправьте свой номер телефона (используя кнопку ниже):",
        "reg_success": "Поздравляем, вы успешно зарегистрировались!",
        "menu_rooms": "🛏️ Номера",
        "menu_about": "🏨 О гостинице",
        "menu_contact": "📞 Контакты/Адрес",
        "menu_settings": "⚙️ Настройки",
        "about_text": "🏨 Velora Hotel – это оазис премиального отдыха и комфорта.\n\nУ нас созданы все условия: уютные номера, SPA, ресторан, бассейн, фитнес-зал и трансфер из аэропорта.\n\nМы рады предоставить вам лучший сервис!",
        "contact_text": "📞 Контакты и адрес:\n\n📍 Адрес: г. Ташкент, ул. Амира Темура, 12\n📞 Телефон: +998 71 200 00 00\n✉️ Email: info@velorahotel.uz\n🌐 Сайт: www.velorahotel.uz",
        "settings_text": "⚙️ Настройки:\n\nВы можете изменить язык:",
        "select_room": "Пожалуйста, выберите номер:",
        "no_rooms": "В данный момент нет свободных номеров. Пожалуйста, попробуйте позже.",
        "room_detail": "🚪 Номер {number}\n\n🛏️ Тип: {type}\n💰 Цена: {price}$ / в сутки\n📝 Описание: {desc}\n⚡ Статус: Свободен",
        "book_btn": "⚡ Забронировать",
        "ask_days": "На сколько дней вы хотите забронировать?",
        "invalid_days": "Пожалуйста, введите только положительное число (например, 3):",
        "invoice": "💰 Общая сумма: {total}$\n\n💳 Платежная карта:\n🔢 `{card}`\n👤 Владелец: {owner}\n\nПожалуйста, произведите оплату и отправьте чек, нажав кнопку ниже:",
        "send_receipt_btn": "✅ Отправить чек оплаты",
        "ask_receipt": "Пожалуйста, отправьте чек об оплате (фото/скриншот):",
        "booking_success": "Ваш запрос принят! Наши администраторы проверят чек и вскоре подтвердят бронь. Спасибо!",
        "admin_new_booking": "🚨 НОВЫЙ ЗАКАЗ!\n\nID: {booking_id}\nПользователь: {name} (@{username})\nТел: {phone}\nНомер: {room}\nДней: {days}\nИтого: {total}$\n\nПодтверждаете?",
        "approve": "✅ Подтвердить",
        "reject": "❌ Отклонить",
        "booking_approved": "🎉 Ваше бронирование подтверждено! Номер {room_number} забронирован для вас. Желаем вам приятного отдыха в Velora Hotel!",
        "booking_rejected": "❌ Ваше бронирование отклонено. Пожалуйста, проверьте платежные данные или свяжитесь с администратором.",
        "back_to_menu": "🔙 Назад",
        "room_type_standard": "🛏️ Стандарт",
        "room_type_luxury": "✨ Люкс",
        "room_type_family": "👨‍👩‍👧‍👦 Семейный",
    },
    "en": {
        "welcome": "Welcome to the premium Velora Hotel ecosystem! Please register to utilize our services.",
        "register_btn": "📝 Register",
        "share_contact_btn": "📞 Send Phone Number",
        "ask_name": "Please enter your full name (Last Name First Name):",
        "ask_phone": "Please send your phone number (using the button below):",
        "reg_success": "Congratulations, you have registered successfully!",
        "menu_rooms": "🛏️ Rooms",
        "menu_about": "🏨 About Hotel",
        "menu_contact": "📞 Contact/Location",
        "menu_settings": "⚙️ Settings",
        "about_text": "🏨 Velora Hotel - A sanctuary of premium relaxation and ultimate comfort.\n\nWe provide exquisite suites, SPA, restaurant, swimming pool, gym, and airport transfer services.\n\nWe look forward to serving you with hospitality!",
        "contact_text": "📞 Contacts & Address:\n\n📍 Address: 12 Amir Temur Str., Tashkent\n📞 Phone: +998 71 200 00 00\n✉️ Email: info@velorahotel.uz\n🌐 Website: www.velorahotel.uz",
        "settings_text": "⚙️ Settings:\n\nYou can change your language:",
        "select_room": "Please select a room:",
        "no_rooms": "No available rooms at the moment. Please try again later.",
        "room_detail": "🚪 Room {number}\n\n🛏️ Type: {type}\n💰 Price: {price}$ / per night\n📝 Description: {desc}\n⚡ Status: Available",
        "book_btn": "⚡ Book Now",
        "ask_days": "How many days do you plan to stay?",
        "invalid_days": "Please enter a positive integer (e.g., 3):",
        "invoice": "💰 Total Amount: {total}$\n\n💳 Credit Card:\n🔢 `{card}`\n👤 Owner: {owner}\n\nPlease process the payment and upload the receipt image by clicking the button below:",
        "send_receipt_btn": "✅ Upload Payment Receipt",
        "ask_receipt": "Please upload your payment receipt (photo/screenshot):",
        "booking_success": "Your booking request has been received! Our administrators will verify the receipt and confirm shortly. Thank you!",
        "admin_new_booking": "🚨 NEW BOOKING!\n\nID: {booking_id}\nGuest: {name} (@{username})\nPhone: {phone}\nRoom: {room}\nDays: {days}\nTotal: {total}$\n\nApprove this?",
        "approve": "✅ Approve",
        "reject": "❌ Reject",
        "booking_approved": "🎉 Your booking is confirmed! Room {room_number} has been reserved for you. We wish you an amazing stay at Velora Hotel!",
        "booking_rejected": "❌ Your booking has been rejected. Please check payment details or contact support.",
        "back_to_menu": "🔙 Back",
        "room_type_standard": "🛏️ Standard",
        "room_type_luxury": "✨ Luxury",
        "room_type_family": "👨‍👩‍👧‍👦 Family",
    }
}

# Keyboards
def get_language_keyboard() -> InlineKeyboardMarkup:
    keyboard = [
        [InlineKeyboardButton(text="🇺🇿 O'zbekcha", callback_data="lang_uz")],
        [InlineKeyboardButton(text="🇷🇺 Русский", callback_data="lang_ru")],
        [InlineKeyboardButton(text="🇬🇧 English", callback_data="lang_en")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)

def get_register_keyboard(lang: str) -> ReplyKeyboardMarkup:
    text = TRANSLATIONS.get(lang, TRANSLATIONS["uz"])["register_btn"]
    button = KeyboardButton(text=text)
    return ReplyKeyboardMarkup(keyboard=[[button]], resize_keyboard=True, one_time_keyboard=True)

def get_phone_keyboard(lang: str) -> ReplyKeyboardMarkup:
    text = TRANSLATIONS.get(lang, TRANSLATIONS["uz"])["share_contact_btn"]
    button = KeyboardButton(text=text, request_contact=True)
    return ReplyKeyboardMarkup(keyboard=[[button]], resize_keyboard=True, one_time_keyboard=True)

def get_main_menu(lang: str) -> ReplyKeyboardMarkup:
    t = TRANSLATIONS.get(lang, TRANSLATIONS["uz"])
    keyboard = [
        [KeyboardButton(text=t["menu_rooms"]), KeyboardButton(text=t["menu_about"])],
        [KeyboardButton(text=t["menu_contact"]), KeyboardButton(text=t["menu_settings"])]
    ]
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)

def get_rooms_keyboard(rooms: list) -> InlineKeyboardMarkup:
    keyboard = []
    # Display 2 rooms per row
    row = []
    for r in rooms:
        btn = InlineKeyboardButton(text=f"🚪 Room {r['Room Number']}", callback_data=f"room_select_{r['Room Number']}")
        row.append(btn)
        if len(row) == 2:
            keyboard.append(row)
            row = []
    if row:
        keyboard.append(row)
    return InlineKeyboardMarkup(inline_keyboard=keyboard)

def get_room_types_keyboard(lang: str) -> ReplyKeyboardMarkup:
    t = TRANSLATIONS.get(lang, TRANSLATIONS["uz"])
    keyboard = [
        [KeyboardButton(text=t["room_type_standard"]), KeyboardButton(text=t["room_type_luxury"])],
        [KeyboardButton(text=t["room_type_family"]), KeyboardButton(text=t["back_to_menu"])]
    ]
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)

def get_rooms_by_type_keyboard(room_type: str, rooms: list) -> InlineKeyboardMarkup:
    keyboard = []
    row = []
    
    # Define range based on type
    if room_type == "standard":
        r_range = range(1, 11)
    elif room_type == "luxury":
        r_range = range(11, 21)
    else: # family
        r_range = range(21, 31)
        
    rooms_dict = {str(r["Room Number"]): r for r in rooms}
    
    for i in r_range:
        room_num = str(i)
        room = rooms_dict.get(room_num)
        
        # Determine status/emoji
        if room:
            status = str(room.get("Status")).strip().lower()
            if status in ["available", "bo'sh", "bo`sh", "bosh"]:
                btn_text = f"🟢 {room_num}"
            elif status in ["cleaning", "tozalanmoqda"]:
                btn_text = f"🟡 {room_num}"
            else:
                btn_text = f"🔴 {room_num}"
        else:
            # Fallback if room not in db
            btn_text = f"🟢 {room_num}"
            
        btn = InlineKeyboardButton(text=btn_text, callback_data=f"room_select_{room_num}")
        row.append(btn)
        
        # 5 buttons per row for nice grid layout
        if len(row) == 5:
            keyboard.append(row)
            row = []
            
    if row:
        keyboard.append(row)
        
    return InlineKeyboardMarkup(inline_keyboard=keyboard)

def get_room_action_keyboard(lang: str, room_num: str) -> InlineKeyboardMarkup:
    t = TRANSLATIONS.get(lang, TRANSLATIONS["uz"])
    keyboard = [
        [InlineKeyboardButton(text=t["book_btn"], callback_data=f"room_book_{room_num}")],
        [InlineKeyboardButton(text=t["back_to_menu"], callback_data=f"rooms_back_{room_num}")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)

def get_payment_keyboard(lang: str) -> InlineKeyboardMarkup:
    t = TRANSLATIONS.get(lang, TRANSLATIONS["uz"])
    keyboard = [
        [InlineKeyboardButton(text=t["send_receipt_btn"], callback_data="pay_upload_receipt")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)

def get_admin_booking_keyboard(booking_id: str, lang: str = "uz") -> InlineKeyboardMarkup:
    t = TRANSLATIONS.get(lang, TRANSLATIONS["uz"])
    keyboard = [
        [
            InlineKeyboardButton(text=t["approve"], callback_data=f"admin_approve_{booking_id}"),
            InlineKeyboardButton(text=t["reject"], callback_data=f"admin_reject_{booking_id}")
        ]
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)

def get_admin_panel_keyboard() -> InlineKeyboardMarkup:
    keyboard = [
        [InlineKeyboardButton(text="📊 Statiskalar", callback_data="admin_stats")],
        [InlineKeyboardButton(text="🛏️ Xonalar holati", callback_data="admin_rooms")],
        [InlineKeyboardButton(text="📝 Oxirgi bronlar", callback_data="admin_bookings")],
        [InlineKeyboardButton(text="👥 Foydalanuvchilar soni", callback_data="admin_users")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)
