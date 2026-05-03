"""
Telegram-бот для креаторов WB: регистрация, добавление роликов, список и статистика.
Вызывает backend /api/v1/bot/* с заголовком X-Bot-Token.
"""

import asyncio
import os
import sys
from datetime import date
from typing import Any, Optional

import httpx
from aiogram import Bot, Dispatcher, F, Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import KeyboardButton, Message, ReplyKeyboardMarkup, ReplyKeyboardRemove

sys.path.insert(0, os.path.dirname(__file__))
from config import settings

router = Router()


class RegStates(StatesGroup):
    name = State()
    phone = State()
    email = State()
    consent = State()


class VideoStates(StatesGroup):
    url = State()
    platform = State()
    article = State()
    pub_date = State()
    views = State()
    confirm = State()


def kb_main() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Добавить ролик"), KeyboardButton(text="Мои ролики")],
            [KeyboardButton(text="Моя статистика"), KeyboardButton(text="Профиль")],
            [KeyboardButton(text="Помощь")],
        ],
        resize_keyboard=True,
    )


async def api_call(method: str, path: str, json: Optional[dict] = None) -> dict[str, Any]:
    url = f"{settings.backend_base_url.rstrip('/')}/api/v1{path}"
    headers = {"X-Bot-Token": settings.bot_api_token}
    async with httpx.AsyncClient(timeout=60.0) as client:
        r = await client.request(method, url, json=json, headers=headers)
        if r.status_code >= 400:
            try:
                detail = r.json().get("detail", r.text)
            except Exception:
                detail = r.text
            raise RuntimeError(str(detail))
        if r.content:
            return r.json()
        return {}


def detect_platform_from_url(url: str) -> Optional[str]:
    u = url.lower()
    if "instagram.com" in u or "instagr.am" in u:
        return "instagram"
    if "tiktok.com" in u or "vm.tiktok.com" in u:
        return "tiktok"
    if "vk.com" in u or "vk.ru" in u:
        return "vk"
    if "youtube.com" in u or "youtu.be" in u:
        return "youtube_shorts"
    return None


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    tid = message.from_user.id
    try:
        await api_call(
            "POST",
            "/bot/register",
            {
                "telegram_id": tid,
                "telegram_username": message.from_user.username,
                "full_name": message.from_user.full_name or "Unknown",
                "consent_personal_data": False,
            },
        )
    except Exception:
        pass
    await message.answer(
        "Добро пожаловать. Для завершения регистрации укажите имя (как в договоре).",
        reply_markup=ReplyKeyboardRemove(),
    )
    await state.set_state(RegStates.name)


@router.message(RegStates.name)
async def reg_name(message: Message, state: FSMContext):
    await state.update_data(full_name=message.text.strip())
    await message.answer("Телефон или @username для связи:")
    await state.set_state(RegStates.phone)


@router.message(RegStates.phone)
async def reg_phone(message: Message, state: FSMContext):
    await state.update_data(phone=message.text.strip())
    await message.answer("Email (можно пропустить, отправьте «-»):")
    await state.set_state(RegStates.email)


@router.message(RegStates.email)
async def reg_email(message: Message, state: FSMContext):
    raw = message.text.strip()
    email = None if raw in ("-", "") else raw
    await state.update_data(email=email)
    await message.answer("Подтверждаете обработку персональных данных? (да/нет)")
    await state.set_state(RegStates.consent)


@router.message(RegStates.consent)
async def reg_consent(message: Message, state: FSMContext):
    ok = message.text.strip().lower() in ("да", "yes", "y", "+")
    data = await state.get_data()
    tid = message.from_user.id
    try:
        await api_call(
            "POST",
            "/bot/register",
            {
                "telegram_id": tid,
                "telegram_username": message.from_user.username,
                "full_name": data.get("full_name", ""),
                "phone": data.get("phone"),
                "email": data.get("email"),
                "consent_personal_data": ok,
            },
        )
    except Exception as e:
        await message.answer(f"Ошибка регистрации: {e}")
        return
    await state.clear()
    await message.answer(
        "Заявка отправлена. Менеджер подтвердит доступ. Главное меню:",
        reply_markup=kb_main(),
    )


@router.message(F.text == "Профиль")
async def profile(message: Message):
    tid = message.from_user.id
    try:
        await api_call("POST", "/bot/register", {"telegram_id": tid, "full_name": message.from_user.full_name or ""})
    except Exception:
        pass
    await message.answer("Профиль сохранён на сервере. Статус можно уточнить у менеджера после активации.")


@router.message(F.text == "Помощь")
async def help_msg(message: Message):
    await message.answer(
        "Добавьте ролик с ссылкой и артикулом WB. Просмотры можно указать вручную. "
        "После проверки менеджером ролик получит статус «одобрен»."
    )


@router.message(F.text == "Добавить ролик")
async def add_video_start(message: Message, state: FSMContext):
    await state.set_state(VideoStates.url)
    await message.answer("Отправьте ссылку на ролик:")


@router.message(VideoStates.url)
async def add_video_url(message: Message, state: FSMContext):
    url = message.text.strip()
    code = detect_platform_from_url(url)
    await state.update_data(url=url, platform_code=code)
    if code:
        await message.answer(f"Площадка: {code}. Укажите артикул WB:")
        await state.set_state(VideoStates.article)
    else:
        await message.answer(
            "Не удалось определить площадку. Введите код: instagram / tiktok / vk / youtube_shorts"
        )
        await state.set_state(VideoStates.platform)


@router.message(VideoStates.platform)
async def add_video_platform(message: Message, state: FSMContext):
    code = message.text.strip().lower().replace(" ", "_")
    await state.update_data(platform_code=code)
    await message.answer("Укажите артикул WB:")
    await state.set_state(VideoStates.article)


@router.message(VideoStates.article)
async def add_video_article(message: Message, state: FSMContext):
    await state.update_data(wb_article=message.text.strip())
    await message.answer("Дата публикации (ГГГГ-ММ-ДД):")
    await state.set_state(VideoStates.pub_date)


@router.message(VideoStates.pub_date)
async def add_video_date(message: Message, state: FSMContext):
    try:
        d = date.fromisoformat(message.text.strip())
    except ValueError:
        await message.answer("Неверный формат. Пример: 2026-05-01")
        return
    await state.update_data(publication_date=d.isoformat())
    await message.answer("Просмотры (число) или 0 если позже:")
    await state.set_state(VideoStates.views)


@router.message(VideoStates.views)
async def add_video_views(message: Message, state: FSMContext):
    try:
        v = int(message.text.strip())
    except ValueError:
        await message.answer("Введите целое число просмотров")
        return
    data = await state.get_data()
    preview = (
        f"Ссылка: {data['url']}\n"
        f"Площадка: {data.get('platform_code')}\n"
        f"Артикул: {data.get('wb_article')}\n"
        f"Дата: {data.get('publication_date')}\n"
        f"Просмотры: {v}\n\nОтправьте «да» для сохранения."
    )
    await state.update_data(manual_views=v)
    await message.answer(preview)
    await state.set_state(VideoStates.confirm)


@router.message(VideoStates.confirm)
async def add_video_confirm(message: Message, state: FSMContext):
    if message.text.strip().lower() not in ("да", "yes", "y"):
        await message.answer("Отменено.")
        await state.clear()
        return
    data = await state.get_data()
    tid = message.from_user.id
    payload = {
        "telegram_id": tid,
        "url": data["url"],
        "platform_code": data.get("platform_code"),
        "wb_article": data["wb_article"],
        "publication_date": data["publication_date"],
        "manual_views": data.get("manual_views", 0),
    }
    try:
        res = await api_call("POST", "/bot/videos", payload)
        await message.answer(f"Сохранено. ID ролика: {res.get('video_id')}", reply_markup=kb_main())
    except Exception as e:
        await message.answer(f"Ошибка: {e}", reply_markup=kb_main())
    await state.clear()


@router.message(F.text == "Мои ролики")
async def list_videos(message: Message):
    tid = message.from_user.id
    try:
        rows = await api_call("GET", f"/bot/creators/{tid}/videos")
    except Exception as e:
        await message.answer(f"Ошибка: {e}")
        return
    if not rows:
        await message.answer("Роликов пока нет.")
        return
    lines = []
    for r in rows[:20]:
        lines.append(
            f"#{r['id']} {r.get('platform_code')} {r.get('status')} просм.{r.get('manual_views')} "
            f"клики {r.get('clicks')}"
        )
    await message.answer("\n".join(lines))


@router.message(F.text == "Моя статистика")
async def my_stats(message: Message):
    tid = message.from_user.id
    try:
        s = await api_call("GET", f"/bot/creators/{tid}/stats")
    except Exception as e:
        await message.answer(f"Ошибка: {e}")
        return
    text = (
        f"Роликов: {s.get('videos_count')}\n"
        f"Просмотры: {s.get('views')}\n"
        f"Переходы: {s.get('clicks')}\n"
        f"Заказы: {s.get('orders')}\n"
        f"Выкупы: {s.get('buyouts')}"
    )
    await message.answer(text)


async def main():
    if not settings.telegram_bot_token or not settings.bot_api_token:
        raise SystemExit("Set TELEGRAM_BOT_TOKEN and BOT_API_TOKEN")
    bot = Bot(settings.telegram_bot_token)
    dp = Dispatcher()
    dp.include_router(router)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
