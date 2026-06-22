import asyncio
import logging
import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from aiogram import Bot, Dispatcher
from backend.config import settings
from backend.api import router as api_router
from backend.handlers import router as bot_router

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger("velora_ecosystem")

# Initialize FastAPI App
app = FastAPI(
    title="Velora Hotel API",
    description="Ecosystem controller for room availability, bookings, and receipt logging.",
    version="1.0.0"
)

# Enable CORS for frontend website
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount uploads directory to serve payment receipts statically
app.mount("/uploads", StaticFiles(directory=str(settings.UPLOADS_DIR)), name="uploads")

# Include api router
app.include_router(api_router, prefix="/api")

@app.get("/")
async def root():
    return {
        "status": "online",
        "message": "Velora Hotel Premium Ecosystem API is running.",
        "docs": "/docs"
    }

async def run_bot():
    """Start the aiogram bot polling loop."""
    if not settings.BOT_TOKEN or settings.BOT_TOKEN == "YOUR_TELEGRAM_BOT_TOKEN":
        logger.warning("BOT_TOKEN is not configured in backend/.env. Telegram Bot polling is disabled. Please configure BOT_TOKEN in .env.")
        while True:
            await asyncio.sleep(3600)

    bot = Bot(token=settings.BOT_TOKEN)
    dp = Dispatcher()
    dp.include_router(bot_router)

    # Clean any pending updates to avoid spamming on start
    await bot.delete_webhook(drop_pending_updates=True)
    
    logger.info("Starting Telegram Bot...")
    try:
        await dp.start_polling(bot)
    except Exception as e:
        logger.error(f"Telegram Bot error: {e}")

async def start_services():
    """Run FastAPI Web Server and Telegram Bot concurrently."""
    config = uvicorn.Config(
        app=app,
        host=settings.HOST,
        port=settings.PORT,
        log_level="info",
        loop="asyncio"
    )
    server = uvicorn.Server(config)
    
    logger.info("Starting Velora Hotel ecosystem services...")
    await asyncio.gather(
        server.serve(),
        run_bot()
    )

if __name__ == "__main__":
    try:
        asyncio.run(start_services())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Velora Hotel services shut down.")
