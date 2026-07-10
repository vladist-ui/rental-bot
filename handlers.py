# Все хендлеры бота
import os
import re

from aiogram import Router, F
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message, CallbackQuery
from dotenv import load_dotenv

import database as db
from locales import t
from keyboards import lang_kb, main_menu_kb, catalog_kb, category_kb, back_to_menu_kb

load_dotenv()

# Достаём число из ADMIN_CHAT_ID, не падаем на мусорном значении
_admin_match = re.search(r"-?\d+", os.getenv("ADMIN_CHAT_ID", "") or "")
ADMIN_CHAT_ID = int(_admin_match.group()) if _admin_match else 0

router = Router()

# Ключи текстов категорий каталога
CATEGORY_TEXTS = {
    "studio": "cat_studio_text",
    "1_2": "cat_1_2_text",
    "3plus": "cat_3plus_text",
    "villa": "cat_villa_text",
}


class LeadForm(StatesGroup):
    # Шаги формы заявки
    name = State()
    contact = State()
    budget = State()
    district = State()
    term = State()
    rooms = State()


# ---------- Старт и выбор языка ----------

@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(t("ru", "choose_lang"), reply_markup=lang_kb())


@router.callback_query(F.data.startswith("lang:"))
async def set_lang(callback: CallbackQuery, state: FSMContext):
    lang = callback.data.split(":")[1]
    await db.set_language(callback.from_user.id, lang)
    await callback.answer(t(lang, "lang_saved"))
    await callback.message.edit_text(t(lang, "menu"), reply_markup=main_menu_kb(lang))


# ---------- Главное меню ----------

@router.callback_query(F.data == "menu:main")
async def show_menu(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    lang = await db.get_language(callback.from_user.id)
    await callback.message.edit_text(t(lang, "menu"), reply_markup=main_menu_kb(lang))
    await callback.answer()


@router.callback_query(F.data == "menu:catalog")
async def show_catalog(callback: CallbackQuery):
    lang = await db.get_language(callback.from_user.id)
    await callback.message.edit_text(t(lang, "catalog_title"), reply_markup=catalog_kb(lang))
    await callback.answer()


@router.callback_query(F.data.startswith("cat:"))
async def show_category(callback: CallbackQuery):
    lang = await db.get_language(callback.from_user.id)
    key = CATEGORY_TEXTS.get(callback.data.split(":")[1], "cat_studio_text")
    await callback.message.edit_text(t(lang, key), reply_markup=category_kb(lang))
    await callback.answer()


@router.callback_query(F.data == "menu:contacts")
async def show_contacts(callback: CallbackQuery):
    lang = await db.get_language(callback.from_user.id)
    await callback.message.edit_text(t(lang, "contacts"), reply_markup=back_to_menu_kb(lang))
    await callback.answer()


@router.callback_query(F.data == "menu:about")
async def show_about(callback: CallbackQuery):
    lang = await db.get_language(callback.from_user.id)
    await callback.message.edit_text(t(lang, "about"), reply_markup=back_to_menu_kb(lang))
    await callback.answer()


# ---------- Форма заявки ----------

@router.callback_query(F.data == "menu:lead")
async def lead_start(callback: CallbackQuery, state: FSMContext):
    lang = await db.get_language(callback.from_user.id)
    await state.set_state(LeadForm.name)
    await callback.message.answer(t(lang, "ask_name"))
    await callback.answer()


@router.message(LeadForm.name, F.text)
async def lead_name(message: Message, state: FSMContext):
    lang = await db.get_language(message.from_user.id)
    await state.update_data(name=message.text.strip())
    await state.set_state(LeadForm.contact)
    await message.answer(t(lang, "ask_contact"))


@router.message(LeadForm.contact, F.text)
async def lead_contact(message: Message, state: FSMContext):
    lang = await db.get_language(message.from_user.id)
    await state.update_data(contact=message.text.strip())
    await state.set_state(LeadForm.budget)
    await message.answer(t(lang, "ask_budget"))


@router.message(LeadForm.budget, F.text)
async def lead_budget(message: Message, state: FSMContext):
    lang = await db.get_language(message.from_user.id)
    # Ищем два числа ("800-1200"); одно число = мин и макс совпадают
    nums = re.findall(r"\d+", message.text)
    if not nums:
        await message.answer(t(lang, "budget_error"))
        return
    budget_min = int(nums[0])
    budget_max = int(nums[1]) if len(nums) > 1 else budget_min
    if budget_min > budget_max:
        budget_min, budget_max = budget_max, budget_min
    await state.update_data(budget_min=budget_min, budget_max=budget_max)
    await state.set_state(LeadForm.district)
    await message.answer(t(lang, "ask_district"))


@router.message(LeadForm.district, F.text)
async def lead_district(message: Message, state: FSMContext):
    lang = await db.get_language(message.from_user.id)
    await state.update_data(district=message.text.strip())
    await state.set_state(LeadForm.term)
    await message.answer(t(lang, "ask_term"))


@router.message(LeadForm.term, F.text)
async def lead_term(message: Message, state: FSMContext):
    lang = await db.get_language(message.from_user.id)
    await state.update_data(term_from=message.text.strip())
    await state.set_state(LeadForm.rooms)
    await message.answer(t(lang, "ask_rooms"))


@router.message(LeadForm.rooms, F.text)
async def lead_rooms(message: Message, state: FSMContext):
    lang = await db.get_language(message.from_user.id)
    data = await state.get_data()
    await state.clear()

    rooms = message.text.strip()
    lead_id = await db.add_lead(
        user_id=message.from_user.id,
        name=data["name"],
        contact=data["contact"],
        budget_min=data["budget_min"],
        budget_max=data["budget_max"],
        district=data["district"],
        term_from=data["term_from"],
        rooms=rooms,
    )

    # Уведомление владельцу
    if ADMIN_CHAT_ID:
        username = f"@{message.from_user.username}" if message.from_user.username else "—"
        text = (
            f"🔔 <b>Новая заявка #{lead_id}</b>\n\n"
            f"👤 Имя: {data['name']}\n"
            f"📱 Контакт: {data['contact']}\n"
            f"💰 Бюджет: {data['budget_min']}–{data['budget_max']}\n"
            f"📍 Район: {data['district']}\n"
            f"📅 Заезд с: {data['term_from']}\n"
            f"🚪 Комнат: {rooms}\n\n"
            f"Telegram: {username} (id {message.from_user.id})"
        )
        try:
            await message.bot.send_message(ADMIN_CHAT_ID, text)
        except Exception:
            pass  # Админ не написал боту — не роняем форму

    await message.answer(t(lang, "lead_done"), reply_markup=back_to_menu_kb(lang))


# ---------- Админ: последние заявки ----------

@router.message(Command("leads"))
async def cmd_leads(message: Message):
    if message.from_user.id != ADMIN_CHAT_ID:
        return
    leads = await db.get_last_leads(10)
    if not leads:
        await message.answer("📭 Заявок пока нет.")
        return
    parts = []
    for lead in leads:
        parts.append(
            f"<b>#{lead['id']}</b> • {lead['created_at']}\n"
            f"👤 {lead['name']} • 📱 {lead['contact']}\n"
            f"💰 {lead['budget_min']}–{lead['budget_max']} • "
            f"📍 {lead['district']} • 🚪 {lead['rooms']}\n"
            f"📅 с {lead['term_from']}"
        )
    await message.answer("📋 <b>Последние заявки:</b>\n\n" + "\n\n".join(parts))


# ---------- Фолбэк: неизвестное сообщение вне формы ----------

@router.message(F.text)
async def fallback(message: Message, state: FSMContext):
    await state.clear()
    lang = await db.get_language(message.from_user.id)
    await message.answer(t(lang, "menu"), reply_markup=main_menu_kb(lang))
