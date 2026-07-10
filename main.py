# Точка входа
import asyncio
import logging
import os

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.enums import ParseMode
from aiohttp import web
from dotenv import load_dotenv

from database import init_db
from handlers import router

load_dotenv()


async def start_health_server():
    # HTTP-заглушка для Render: отвечает на пинги, чтобы сервис не засыпал.
    # Запускается только если платформа задала PORT (на VPS не нужна).
    port = os.getenv("PORT")
    if not port:
        return

    async def health(request):
        return web.Response(text="OK")

    app = web.Application()
    app.router.add_get("/", health)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", int(port))
    await site.start()


async def main():
    logging.basicConfig(level=logging.INFO)

    token = os.getenv("BOT_TOKEN", "").strip()
    if not token:
        logging.error("BOT_TOKEN не задан! Проверьте переменные окружения.")
        return

    await init_db()

    # PROXY_URL нужен, только если Telegram недоступен напрямую
    proxy = os.getenv("PROXY_URL")
    session = AiohttpSession(proxy=proxy) if proxy else None

    bot = Bot(
        token=token,
        session=session,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher()
    dp.include_router(router)

    await start_health_server()
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
