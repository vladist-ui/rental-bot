# Все inline-клавиатуры
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from locales import t


def lang_kb() -> InlineKeyboardMarkup:
    # Выбор языка
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🇷🇺 Русский", callback_data="lang:ru")],
        [InlineKeyboardButton(text="🇬🇧 English", callback_data="lang:en")],
        [InlineKeyboardButton(text="🇪🇸 Español", callback_data="lang:es")],
    ])


def main_menu_kb(lang: str) -> InlineKeyboardMarkup:
    # Главное меню
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t(lang, "btn_catalog"), callback_data="menu:catalog")],
        [InlineKeyboardButton(text=t(lang, "btn_lead"), callback_data="menu:lead")],
        [InlineKeyboardButton(text=t(lang, "btn_contacts"), callback_data="menu:contacts")],
        [InlineKeyboardButton(text=t(lang, "btn_about"), callback_data="menu:about")],
    ])


def catalog_kb(lang: str) -> InlineKeyboardMarkup:
    # Категории каталога
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t(lang, "cat_studio"), callback_data="cat:studio")],
        [InlineKeyboardButton(text=t(lang, "cat_1_2"), callback_data="cat:1_2")],
        [InlineKeyboardButton(text=t(lang, "cat_3plus"), callback_data="cat:3plus")],
        [InlineKeyboardButton(text=t(lang, "cat_villa"), callback_data="cat:villa")],
        [InlineKeyboardButton(text=t(lang, "btn_menu"), callback_data="menu:main")],
    ])


def category_kb(lang: str) -> InlineKeyboardMarkup:
    # Внутри категории: заявка + назад
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t(lang, "btn_lead"), callback_data="menu:lead")],
        [InlineKeyboardButton(text=t(lang, "btn_back"), callback_data="menu:catalog")],
    ])


def back_to_menu_kb(lang: str) -> InlineKeyboardMarkup:
    # Кнопка возврата в меню
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t(lang, "btn_menu"), callback_data="menu:main")],
    ])
