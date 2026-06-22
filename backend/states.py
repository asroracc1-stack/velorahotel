from aiogram.fsm.state import State, StatesGroup

class RegistrationStates(StatesGroup):
    waiting_for_name = State()
    waiting_for_phone = State()

class BookingStates(StatesGroup):
    waiting_for_days = State()
    waiting_for_receipt = State()

class AdminStates(StatesGroup):
    waiting_for_username = State()
    waiting_for_password = State()
    in_panel = State()
    changing_room_status = State()
    changing_booking_status = State()
