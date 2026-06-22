import uuid
import shutil
import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional
from fastapi import APIRouter, File, UploadFile, HTTPException, Depends
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from backend.config import settings
from backend.database import db

router = APIRouter()

# Pydantic Schemas
class RoomResponse(BaseModel):
    room_number: str = Field(alias="Room Number")
    room_type: str = Field(alias="Room Type")
    price: float = Field(alias="Price")
    status: str = Field(alias="Status")
    description: str = Field(alias="Description")
    image_url: str = Field(alias="Image URL")

    class Config:
        populate_by_name = True

class BookingCreate(BaseModel):
    booking_id: Optional[str] = None
    user_id: str
    room_number: str
    days: int
    total_price: float
    receipt_url: str
    status: str = "Pending"

class BookingResponse(BaseModel):
    booking_id: str = Field(alias="Booking ID")
    user_id: str = Field(alias="User ID")
    room_number: str = Field(alias="Room Number")
    days: int = Field(alias="Days")
    total_price: float = Field(alias="Total Price")
    receipt_url: str = Field(alias="Receipt URL")
    status: str = Field(alias="Status")
    created_at: str = Field(alias="Created At")

    class Config:
        populate_by_name = True

class StatsResponse(BaseModel):
    available_rooms: int
    total_rooms: int
    bookings_count: int
    guests_count: int

class GalleryImage(BaseModel):
    id: int
    title: str
    category: str
    image_url: str

class StatusUpdate(BaseModel):
    status: str

# API Routes

@router.get("/rooms", response_model=List[RoomResponse])
async def get_rooms():
    """Fetch all available rooms (Status == Available)."""
    try:
        all_rooms = db.get_all_rooms()
        # Filter for Available rooms
        available = [r for r in all_rooms if str(r.get("Status")).strip().lower() == "available"]
        return available
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/rooms/all", response_model=List[RoomResponse])
async def get_all_rooms():
    """Fetch all rooms regardless of status."""
    try:
        return db.get_all_rooms()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/rooms/{room_number}", response_model=RoomResponse)
async def get_room(room_number: str):
    """Fetch details of a single room."""
    room = db.get_room(room_number)
    if not room:
        raise HTTPException(status_code=404, detail=f"Room {room_number} not found.")
    return room

@router.post("/rooms/{room_number}/status")
async def update_room_status(room_number: str, payload: StatusUpdate):
    """Update status of a room (AppSheet/Admin helper)."""
    valid_statuses = ["Available", "Booked", "Cleaning"]
    status_title = payload.status.strip().capitalize()
    
    if status_title not in valid_statuses:
        raise HTTPException(status_code=400, detail=f"Invalid status. Must be one of {valid_statuses}")
        
    success = db.update_room_status(room_number, status_title)
    if not success:
         raise HTTPException(status_code=404, detail=f"Room {room_number} not found.")
    return {"message": f"Room {room_number} status updated to {status_title}."}

@router.post("/booking", response_model=Dict[str, Any])
async def create_booking(booking: BookingCreate):
    """Log a new booking and mark the room as Booked."""
    try:
        # Check if room exists
        room = db.get_room(booking.room_number)
        if not room:
            raise HTTPException(status_code=404, detail=f"Room {booking.room_number} not found.")
            
        booking_id = booking.booking_id or f"BK-{uuid.uuid4().hex[:6].upper()}"
        
        # Save Booking
        db.create_booking(
            booking_id=booking_id,
            user_id=booking.user_id,
            room_num=booking.room_number,
            days=booking.days,
            total_price=booking.total_price,
            receipt_url=booking.receipt_url,
            status=booking.status
        )
        
        # Update Room Status to Booked
        db.update_room_status(booking.room_number, "Booked")
        
        return {"booking_id": booking_id, "status": "success", "message": "Booking logged successfully."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/bookings", response_model=List[BookingResponse])
async def get_bookings():
    """Get all booking records (Admin interface)."""
    try:
        return db.get_bookings()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/bookings/{booking_id}/status")
async def update_booking_status(booking_id: str, payload: StatusUpdate):
    """Approve or Reject a booking. If approved, status stays Booked. If rejected, status resets to Available."""
    status_title = payload.status.strip().capitalize()
    if status_title not in ["Approved", "Rejected", "Pending"]:
        raise HTTPException(status_code=400, detail="Invalid booking status.")

    success = db.update_booking_status(booking_id, status_title)
    if not success:
        raise HTTPException(status_code=404, detail=f"Booking {booking_id} not found.")
        
    # If rejected, release the room back to Available
    if status_title == "Rejected":
        bookings = db.get_bookings()
        for b in bookings:
            if str(b.get("Booking ID")) == str(booking_id):
                room_num = b.get("Room Number")
                db.update_room_status(room_num, "Available")
                break
                
    return {"message": f"Booking {booking_id} updated to {status_title}."}

@router.post("/receipt")
async def upload_receipt(file: UploadFile = File(...)):
    """Upload receipt screenshot and return the static file URL."""
    try:
        file_ext = Path(file.filename).suffix
        if file_ext.lower() not in [".jpg", ".jpeg", ".png", ".pdf"]:
            raise HTTPException(status_code=400, detail="Invalid file type. Only JPG, PNG, PDF are allowed.")
            
        filename = f"receipt_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}{file_ext}"
        filepath = settings.UPLOADS_DIR / filename
        
        with filepath.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        receipt_url = f"{settings.BACKEND_URL}/uploads/{filename}"
        return {"receipt_url": receipt_url, "filename": filename}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/stats", response_model=StatsResponse)
async def get_stats():
    """Get system stats for user dashboards."""
    try:
        rooms = db.get_all_rooms()
        bookings = db.get_bookings()
        
        total_rooms = len(rooms)
        available_rooms = len([r for r in rooms if str(r.get("Status")).strip().lower() == "available"])
        bookings_count = len(bookings)
        
        # Unique guests (either registered users or unique booking user IDs)
        # We can read from Users sheet
        guests_count = 0
        if db.is_connected:
            try:
                users_sheet = db.spreadsheet.worksheet("Users")
                guests_count = len(users_sheet.get_all_records())
            except Exception:
                guests_count = len(set(str(b.get("User ID")) for b in bookings))
        else:
            guests_count = len(db.fallback_db.users)
            
        return StatsResponse(
            available_rooms=available_rooms,
            total_rooms=total_rooms,
            bookings_count=bookings_count,
            guests_count=max(guests_count, len(set(str(b.get("User ID")) for b in bookings)))
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/gallery", response_model=List[GalleryImage])
async def get_gallery():
    """Fetch luxury gallery image records (no placeholders)."""
    images = [
        {"id": 1, "title": "Grand Lobby Entrance", "category": "Exterior", "image_url": "https://images.unsplash.com/photo-1542314831-068cd1dbfeeb?auto=format&fit=crop&w=1200&q=80"},
        {"id": 2, "title": "Velora Spa & Wellness", "category": "Wellness", "image_url": "https://images.unsplash.com/photo-1540555700478-4be289fbecef?auto=format&fit=crop&w=1200&q=80"},
        {"id": 3, "title": "Infinity Rooftop Pool", "category": "Pool", "image_url": "https://images.unsplash.com/photo-1576013551627-0cc20b96c2a7?auto=format&fit=crop&w=1200&q=80"},
        {"id": 4, "title": "Golden Leaf Restaurant", "category": "Dining", "image_url": "https://images.unsplash.com/photo-1514933651103-005eec06c04b?auto=format&fit=crop&w=1200&q=80"},
        {"id": 5, "title": "Deluxe Balcony Suite", "category": "Rooms", "image_url": "https://images.unsplash.com/photo-1590490360182-c33d57733427?auto=format&fit=crop&w=1200&q=80"},
        {"id": 6, "title": "Presidential Living Area", "category": "Rooms", "image_url": "https://images.unsplash.com/photo-1582719478250-c89cae4dc85b?auto=format&fit=crop&w=1200&q=80"}
    ]
    return images

@router.post("/webhook/rooms-update")
async def rooms_update_webhook(payload: Dict[str, Any]):
    """Apps Script notification endpoint."""
    logger.info(f"Received Google Sheets update notification: {payload}")
    return {"status": "success", "message": "Notification logged successfully"}


class ChatRequest(BaseModel):
    message: str


@router.post("/chat")
async def chat_with_gemini(payload: ChatRequest):
    """Chat endpoint for the frontend website using Gemini AI."""
    if not settings.GEMINI_API_KEY:
        raise HTTPException(status_code=501, detail="Gemini API Key is not configured on the backend.")
        
    try:
        from google import genai
        from google.genai import types
        
        client = genai.Client(api_key=settings.GEMINI_API_KEY)
        system_instruction = (
            "Siz Velora Hotel mehmonxonasining aqlli, xushmuomala va lyuks yordamchisiz. "
            "Mehmonxona Toshkent markazida joylashgan. Telefon: +998 71 123 45 67. "
            "Karta egasi Ahror Fayzullayev. Foydalanuvchi qaysi tilda (O'zbek yoki Rus) gapirsa, "
            "o'sha tilda professional javob bering. Mehmonxona qoidalari va xizmatlari haqida chiroyli ma'lumot bering."
        )
        
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=payload.message,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction
            )
        )
        return {"response": response.text or "Kechirasiz, savolingizni tushuna olmadim."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Gemini API error: {str(e)}")
