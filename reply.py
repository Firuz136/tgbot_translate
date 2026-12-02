from telebot.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton


def phone_btn():
    markup = ReplyKeyboardMarkup(resize_keyboard=True)
    btn = KeyboardButton(text='Поделится контактом 📞', request_contact=True)
    markup.add(btn)
    return markup


langs = {
    'ru': 'Russian',
    'en': 'English',
    'ko': 'Korean',
    'uz': 'Uzbek',
    'kk': 'Kazakh',
    'zh-cn': 'Chinese'
}


def languages_btn(item='src'):
    markup = InlineKeyboardMarkup(row_width=2)
    buttons = []
    for key, value in langs.items():
        btn = InlineKeyboardButton(text=value, callback_data=f'lang_{item}_{key}')
        buttons.append(btn)
    markup.add(*buttons)
    return markup
