import logging
import datetime
from typing import List, Dict, Any, Optional
import gspread
from google.oauth2.service_account import Credentials
from backend.config import settings

logger = logging.getLogger(__name__)

# Fallback Database In-Memory State for when credentials are not configured yet
class FallbackDatabase:
    def __init__(self):
        self.users: List[Dict[str, Any]] = []
        self.rooms: List[Dict[str, Any]] = []
        
        # Standard rooms (1-10)
        for i in range(1, 11):
            self.rooms.append({
                "Room Number": str(i),
                "Room Type": "Standard",
                "Price": 80,
                "Status": "Available",
                "Description": "Shinam standart xona, bir kishilik/ikki kishilik karavot, yuqori tezlikdagi WiFi va dush.",
                "Image URL": "https://images.unsplash.com/photo-1611891487122-2075b9624428?auto=format&fit=crop&w=800&q=80"
            })
        
        # Luxury rooms (11-20)
        for i in range(11, 21):
            self.rooms.append({
                "Room Number": str(i),
                "Room Type": "Luxury",
                "Price": 180,
                "Status": "Available",
                "Description": "Premium lyuks xona, king size karavot, ajoyib manzara, minibar va premium sharoitlar.",
                "Image URL": "https://images.unsplash.com/photo-1590490360182-c33d57733427?auto=format&fit=crop&w=800&q=80"
            })
            
        # Family rooms (21-30)
        for i in range(21, 31):
            self.rooms.append({
                "Room Number": str(i),
                "Room Type": "Family",
                "Price": 280,
                "Status": "Available",
                "Description": "Keng oilaviy xona, bir nechta karavotlar, oilaviy shinamlik, bolalar uchun qulayliklar va balkon.",
                "Image URL": "https://images.unsplash.com/photo-1566665797739-1674de7a421a?auto=format&fit=crop&w=800&q=80"
            })
            
        self.bookings: List[Dict[str, Any]] = []
        
        # Mock guests list (Mehmonlar)
        self.guests = [
            {
                "Mehmon_ID": "G-101",
                "F_I_SH": "Ahror Fayzullayev",
                "Telefon": "+998901234567",
                "Pasport_ID": "AA1234567",
                "Sodiqlik_Statusi": "VIP",
                "Chat_ID": "",
                "Umumiy_Narx": 1500000,
                "Tolandi": 500000
            },
            {
                "Mehmon_ID": "G-102",
                "F_I_SH": "Ilhom Hamdamov",
                "Telefon": "+998933333333",
                "Pasport_ID": "AB7654321",
                "Sodiqlik_Statusi": "Gold",
                "Chat_ID": "",
                "Umumiy_Narx": 2800000,
                "Tolandi": 1000000
            },
            {
                "Mehmon_ID": "G-103",
                "F_I_SH": "Asror Fayzullayev",
                "Telefon": "+998914632410",
                "Pasport_ID": "AA7777777",
                "Sodiqlik_Statusi": "Platinum",
                "Chat_ID": "",
                "Umumiy_Narx": 3500000,
                "Tolandi": 1500000
            },
            {
                "Mehmon_ID": "G-104",
                "F_I_SH": "Furqat Salomov",
                "Telefon": "+998904260927",
                "Pasport_ID": "AA9999999",
                "Sodiqlik_Statusi": "Gold",
                "Chat_ID": "",
                "Umumiy_Narx": 10000000,
                "Tolandi": 1000000
            }
        ]


        
        logger.info("Initialized mock database fallback state with 30 rooms and mock guests.")


    def get_user(self, tg_id: str) -> Optional[Dict[str, Any]]:
        for user in self.users:
            if str(user["Telegram ID"]) == str(tg_id):
                return user
        return None

    def create_user(self, data: Dict[str, Any]):
        self.users.append(data)
        logger.info(f"Mock DB: Added user {data['Full Name']}")

    def get_all_rooms(self) -> List[Dict[str, Any]]:
        return self.rooms

    def get_room(self, room_num: str) -> Optional[Dict[str, Any]]:
        for r in self.rooms:
            if str(r["Room Number"]) == str(room_num):
                return r
        return None

    def update_room_status(self, room_num: str, status: str):
        for r in self.rooms:
            if str(r["Room Number"]) == str(room_num):
                r["Status"] = status
                logger.info(f"Mock DB: Updated Room {room_num} status to {status}")
                return True
        return False

    def create_booking(self, booking_data: Dict[str, Any]):
        self.bookings.append(booking_data)
        logger.info(f"Mock DB: Added Booking {booking_data['Booking ID']}")

    def get_bookings(self) -> List[Dict[str, Any]]:
        return self.bookings

    def update_booking_status(self, booking_id: str, status: str):
        for b in self.bookings:
            if str(b["Booking ID"]) == str(booking_id):
                b["Status"] = status
                logger.info(f"Mock DB: Updated Booking {booking_id} status to {status}")
                return True
        return False


# Actual Google Sheets connection wrapper
class GoogleSheetsDB:
    def __init__(self):
        self.client = None
        self.spreadsheet = None
        self.fallback_db = FallbackDatabase()
        self.is_connected = False
        self.connect()

    def connect(self):
        try:
            # Check credentials availability
            creds_path = settings.SHEETS_CREDS_PATH
            import os
            if not os.path.exists(creds_path):
                # Try fallback client_secret.json
                creds_path = settings.CLIENT_SECRET_PATH
                if not os.path.exists(creds_path):
                    raise FileNotFoundError("Google service account credentials file not found.")

            scopes = [
                "https://www.googleapis.com/auth/spreadsheets",
                "https://www.googleapis.com/auth/drive"
            ]
            creds = Credentials.from_service_account_file(creds_path, scopes=scopes)
            self.client = gspread.authorize(creds)
            self.spreadsheet = self.client.open(settings.GOOGLE_SHEET_NAME)
            
            # Verify and create worksheets if they don't exist
            self._ensure_sheets()
            self.is_connected = True
            logger.info("Successfully connected to Google Sheets Database.")
        except Exception as e:
            logger.warning(f"Google Sheets connection failed: {e}. Falling back to in-memory database.")
            self.is_connected = False

    def _ensure_sheets(self):
        # Ensure Users sheet
        try:
            self.spreadsheet.worksheet("Users")
        except gspread.exceptions.WorksheetNotFound:
            w = self.spreadsheet.add_worksheet(title="Users", rows=1000, cols=6)
            w.append_row(["Telegram ID", "Language", "Full Name", "Phone Number", "Username", "Created At"])
            logger.info("Created Users sheet.")

        # Ensure Xonalar sheet
        try:
            w = self.spreadsheet.worksheet("Xonalar")
            records = w.get_all_records()
            existing_rooms = {str(r.get("Xona raqami") or r.get("Room Number") or "").strip() for r in records}
            for room in self.fallback_db.rooms:
                if room["Room Number"] not in existing_rooms:
                    w.append_row([
                        room["Room Number"],
                        room["Room Type"],
                        room["Price"],
                        "Bo'sh" if room["Status"] == "Available" else "Band",
                        room["Description"],
                        room["Image URL"]
                    ])
                    logger.info(f"Added room {room['Room Number']} to Sheets.")
        except gspread.exceptions.WorksheetNotFound:
            w = self.spreadsheet.add_worksheet(title="Xonalar", rows=1000, cols=6)
            w.append_row(["Xona raqami", "Turi", "Narxi", "Status", "Ta'rif", "Rasm URL"])
            # Populate with initial rooms
            for room in self.fallback_db.rooms:
                w.append_row([
                    room["Room Number"],
                    room["Room Type"],
                    room["Price"],
                    "Bo'sh" if room["Status"] == "Available" else "Band",
                    room["Description"],
                    room["Image URL"]
                ])
            logger.info("Created Xonalar sheet with initial rooms.")

        # Ensure Bookings sheet
        try:
            self.spreadsheet.worksheet("Bookings")
        except gspread.exceptions.WorksheetNotFound:
            w = self.spreadsheet.add_worksheet(title="Bookings", rows=1000, cols=8)
            w.append_row(["Booking ID", "User ID", "Room Number", "Days", "Total Price", "Receipt URL", "Status", "Created At"])
            logger.info("Created Bookings sheet.")

        # Ensure Mehmonlar sheet
        try:
            self.spreadsheet.worksheet("Mehmonlar")
        except gspread.exceptions.WorksheetNotFound:
            w = self.spreadsheet.add_worksheet(title="Mehmonlar", rows=1000, cols=8)
            w.append_row(["Mehmon_ID", "F_I_SH", "Telefon", "Pasport_ID", "Sodiqlik_Statusi", "Chat_ID", "Umumiy_Narx", "Tolandi"])
            # Populate with initial mock guests
            for guest in self.fallback_db.guests:
                w.append_row([
                    guest["Mehmon_ID"],
                    guest["F_I_SH"],
                    guest["Telefon"],
                    guest["Pasport_ID"],
                    guest["Sodiqlik_Statusi"],
                    guest["Chat_ID"],
                    guest["Umumiy_Narx"],
                    guest["Tolandi"]
                ])
            logger.info("Created Mehmonlar sheet with initial guests.")


    def get_user(self, tg_id: str) -> Optional[Dict[str, Any]]:
        if not self.is_connected:
            return self.fallback_db.get_user(tg_id)
        
        try:
            sheet = self.spreadsheet.worksheet("Users")
            records = sheet.get_all_records()
            for r in records:
                if str(r.get("Telegram ID")) == str(tg_id):
                    return r
            return None
        except Exception as e:
            logger.error(f"Error getting user from sheets: {e}")
            return self.fallback_db.get_user(tg_id)

    def create_user(self, tg_id: str, language: str, name: str, phone: str, username: str):
        data = {
            "Telegram ID": tg_id,
            "Language": language,
            "Full Name": name,
            "Phone Number": phone,
            "Username": username,
            "Created At": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        if not self.is_connected:
            self.fallback_db.create_user(data)
            return

        try:
            sheet = self.spreadsheet.worksheet("Users")
            sheet.append_row([
                str(data["Telegram ID"]),
                data["Language"],
                data["Full Name"],
                data["Phone Number"],
                data["Username"],
                data["Created At"]
            ])
            logger.info(f"Saved user {name} to Google Sheets.")
        except Exception as e:
            logger.error(f"Error creating user in sheets: {e}")
            self.fallback_db.create_user(data)

    def update_user_language(self, tg_id: str, language: str):
        if not self.is_connected:
            user = self.fallback_db.get_user(tg_id)
            if user:
                user["Language"] = language
            return

        try:
            sheet = self.spreadsheet.worksheet("Users")
            records = sheet.get_all_records()
            for index, r in enumerate(records, start=2): # 1-indexed, header is row 1
                if str(r.get("Telegram ID")) == str(tg_id):
                    sheet.update_cell(index, 2, language) # Language is Column 2
                    return
        except Exception as e:
            logger.error(f"Error updating user language: {e}")

    def get_all_rooms_raw(self) -> List[Dict[str, Any]]:
        # Connect on demand to ensure we retry connection if it was down
        if not self.is_connected:
            self.connect()
            if not self.is_connected:
                return self.fallback_db.get_all_rooms()

        try:
            sheet = self.spreadsheet.worksheet("Xonalar")
            records = sheet.get_all_records()
            cleaned_records = []
            for r in records:
                room_number = str(r.get("Xona raqami") or r.get("Room Number") or "").strip()
                if not room_number:
                    continue
                
                price_val = r.get("Narxi") or r.get("Price") or 0
                try:
                    price = float(str(price_val).replace("$", "").strip())
                except ValueError:
                    price = 0
                
                status = str(r.get("Status") or "").strip()
                
                cleaned_r = {
                    "Room Number": room_number,
                    "Room Type": r.get("Turi") or r.get("Room Type") or "Standard",
                    "Price": price,
                    "Status": status,
                    "Description": r.get("Ta'rif") or r.get("Description") or "Shinam xona, barcha qulayliklari bilan.",
                    "Image URL": r.get("Rasm URL") or r.get("Image URL") or "https://images.unsplash.com/photo-1590490360182-c33d57733427?auto=format&fit=crop&w=800&q=80"
                }
                cleaned_records.append(cleaned_r)
            return cleaned_records
        except Exception as e:
            logger.error(f"Error getting rooms from sheets: {e}")
            return self.fallback_db.get_all_rooms()

    def get_all_rooms(self) -> List[Dict[str, Any]]:
        # Only return rooms where Status is "Bo'sh" (or "Available")
        rooms = self.get_all_rooms_raw()
        return [r for r in rooms if str(r.get("Status")).strip().lower() in ["bo'sh", "bo`sh", "bosh", "available"]]

    def get_room(self, room_num: str) -> Optional[Dict[str, Any]]:
        try:
            rooms = self.get_all_rooms_raw()
            for r in rooms:
                if str(r.get("Room Number")) == str(room_num):
                    return r
            return None
        except Exception as e:
            logger.error(f"Error getting room {room_num}: {e}")
            return self.fallback_db.get_room(room_num)

    def update_room_status(self, room_num: str, status: str):
        # Map input status to Uzbek words for database consistency
        if status.strip().lower() in ["available", "bo'sh", "bo`sh", "bosh"]:
            db_status = "Bo'sh"
        else:
            db_status = "Band"

        if not self.is_connected:
            return self.fallback_db.update_room_status(room_num, db_status)

        try:
            sheet = self.spreadsheet.worksheet("Xonalar")
            records = sheet.get_all_records()
            for index, r in enumerate(records, start=2):
                if str(r.get("Xona raqami") or r.get("Room Number")) == str(room_num):
                    sheet.update_cell(index, 4, db_status) # Status is Column 4
                    logger.info(f"Updated Room {room_num} status to {db_status} in Sheets.")
                    return True
            return False
        except Exception as e:
            logger.error(f"Error updating room status in sheets: {e}")
            return self.fallback_db.update_room_status(room_num, db_status)

    def create_booking(self, booking_id: str, user_id: str, room_num: str, days: int, total_price: float, receipt_url: str, status: str = "Pending"):
        data = {
            "Booking ID": booking_id,
            "User ID": user_id,
            "Room Number": room_num,
            "Days": days,
            "Total Price": total_price,
            "Receipt URL": receipt_url,
            "Status": status,
            "Created At": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        if not self.is_connected:
            self.fallback_db.create_booking(data)
            return

        try:
            sheet = self.spreadsheet.worksheet("Bookings")
            sheet.append_row([
                data["Booking ID"],
                str(data["User ID"]),
                str(data["Room Number"]),
                data["Days"],
                data["Total Price"],
                data["Receipt URL"],
                data["Status"],
                data["Created At"]
            ])
            logger.info(f"Saved booking {booking_id} to Google Sheets.")
        except Exception as e:
            logger.error(f"Error creating booking in sheets: {e}")
            self.fallback_db.create_booking(data)

    def get_bookings(self) -> List[Dict[str, Any]]:
        if not self.is_connected:
            return self.fallback_db.get_bookings()

        try:
            sheet = self.spreadsheet.worksheet("Bookings")
            return sheet.get_all_records()
        except Exception as e:
            logger.error(f"Error getting bookings from sheets: {e}")
            return self.fallback_db.get_bookings()

    def update_booking_status(self, booking_id: str, status: str):
        if not self.is_connected:
            return self.fallback_db.update_booking_status(booking_id, status)

        try:
            sheet = self.spreadsheet.worksheet("Bookings")
            records = sheet.get_all_records()
            for index, r in enumerate(records, start=2):
                if str(r.get("Booking ID")) == str(booking_id):
                    sheet.update_cell(index, 7, status) # Status is Column 7
                    logger.info(f"Updated Booking {booking_id} status to {status} in Sheets.")
                    return True
            return False
        except Exception as e:
            logger.error(f"Error updating booking status: {e}")
            return self.fallback_db.update_booking_status(booking_id, status)

    def find_and_sync_guest(self, phone: str, chat_id: str) -> Optional[Dict[str, Any]]:
        # Normalize input phone number using filter(str.isdigit)
        cleaned_input = "".join(filter(str.isdigit, phone))
        if len(cleaned_input) == 9:
            cleaned_input = "998" + cleaned_input
            
        if not self.is_connected:
            # Fallback
            for g in self.fallback_db.guests:
                cleaned_g = "".join(filter(str.isdigit, str(g["Telefon"])))
                if len(cleaned_g) == 9:
                    cleaned_g = "998" + cleaned_g
                if cleaned_input == cleaned_g:
                    g["Chat_ID"] = str(chat_id)
                    return g
            return None

        try:
            sheet = self.spreadsheet.worksheet("Mehmonlar")
            records = sheet.get_all_records()
            for index, r in enumerate(records, start=2):
                r_phone = str(r.get("Telefon") or r.get("telefon") or "").strip()
                cleaned_r = "".join(filter(str.isdigit, r_phone))
                if len(cleaned_r) == 9:
                    cleaned_r = "998" + cleaned_r
                
                if cleaned_input == cleaned_r:
                    # Chat_ID is Column 6 (F column)
                    sheet.update_cell(index, 6, str(chat_id))
                    
                    # Safely convert to proper types
                    def safe_num(val):
                        if val is None or str(val).strip() == "":
                            return 0
                        try:
                            val_str = str(val).replace(",", "").replace(" ", "").replace("$", "").strip()
                            if "." in val_str:
                                return float(val_str)
                            return int(val_str)
                        except ValueError:
                            return 0

                    return {
                        "Mehmon_ID": r.get("Mehmon_ID"),
                        "F_I_SH": r.get("F_I_SH"),
                        "Telefon": r_phone,
                        "Pasport_ID": r.get("Pasport_ID"),
                        "Sodiqlik_Statusi": r.get("Sodiqlik_Statusi"),
                        "Chat_ID": str(chat_id),
                        "Umumiy_Narx": safe_num(r.get("Umumiy_Narx")),
                        "Tolandi": safe_num(r.get("Tolandi"))
                    }
            return None
        except Exception as e:
            logger.error(f"Error finding and syncing guest in sheets: {e}")
            # Fallback
            for g in self.fallback_db.guests:
                cleaned_g = "".join(filter(str.isdigit, str(g["Telefon"])))
                if len(cleaned_g) == 9:
                    cleaned_g = "998" + cleaned_g
                if cleaned_input == cleaned_g:
                    g["Chat_ID"] = str(chat_id)
                    return g
            return None



db = GoogleSheetsDB()

