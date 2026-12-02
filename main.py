import os
import html
from dotenv import load_dotenv
from telebot import TeleBot
from telebot.types import Message, CallbackQuery, ReplyKeyboardRemove
from deep_translator import GoogleTranslator, MyMemoryTranslator
from base import get_users_by_id, save_user_data, save_translate, get_history, init_db
from reply import phone_btn, languages_btn, langs

load_dotenv()
token = os.getenv('TOKEN')
bot = TeleBot(token)

MYMEMORY_CODES = {
    'ru': 'ru-RU',
    'en': 'en-GB',
    'ko': 'ko-KR',
    'uz': 'uz-UZ',
    'kk': 'kk-KZ',
    'zh-cn': 'zh-CN',
}

user_langs = {}


@bot.message_handler(commands=['start', 'help', 'about', 'history'])
def commands(message: Message):
    chat_id = message.chat.id
    command = message.text

    if command == '/start':
        user_langs.pop(chat_id, None)
        bot.send_message(chat_id, 'Вас приветствует бот-переводчик!')
        user = get_users_by_id(chat_id)
        if user:
            confirm_ask_src(message)
        else:
            bot.send_message(
                chat_id,
                'Для использования бота пройдите регистрацию:',
                reply_markup=phone_btn()
            )

    elif command == '/help':
        bot.send_message(chat_id, 'За техподдержкой обратитесь к разработчику @Firuz_Sharopov')

    elif command == '/about':
        bot.send_message(chat_id, 'Данный бот может осуществлять перевод текста на разные языки.')

    elif command == '/history':
        data = get_history(chat_id)
        if data:
            data.reverse()
            response = "📜 <b>Последние 10 переводов:</b>\n\n"
            for i, row in enumerate(data, 1):
                leng_from, leng_to, original, translated = row
                src_name = langs.get(leng_from, leng_from).upper()
                dest_name = langs.get(leng_to, leng_to).upper()

                safe_orig = html.escape(str(original))
                safe_trans = html.escape(str(translated))

                response += (
                    f"{i}. <b>[{src_name} ➡️ {dest_name}]</b>\n"
                    f"📝 Оригинал: {safe_orig}\n"
                    f"✨ Перевод: {safe_trans}\n\n"
                )
            bot.send_message(chat_id, response, parse_mode='HTML')
        else:
            bot.send_message(chat_id, 'История пока не доступна или пуста')


@bot.message_handler(content_types=['contact'])
def register_contact(message: Message):
    chat_id = message.chat.id
    username = message.from_user.username or 'Пользователь'
    phone = message.contact.phone_number
    user = get_users_by_id(chat_id)

    if not user:
        save_user_data(chat_id, username, phone)
        bot.send_message(
            chat_id,
            'Регистрация прошла успешно ✅',
            reply_markup=ReplyKeyboardRemove()
        )

    confirm_ask_src(message)


def confirm_ask_src(message: Message):
    chat_id = message.chat.id
    bot.send_message(
        chat_id,
        'Выберите язык, С которого хотите перевести:',
        reply_markup=languages_btn()
    )


@bot.callback_query_handler(func=lambda call: call.data.startswith('lang_src_'))
def confirm_get_src(call: CallbackQuery):
    chat_id = call.message.chat.id
    text_src = call.data.split('_')[-1]
    msg_id = call.message.message_id
    bot.answer_callback_query(call.id)
    bot.edit_message_text(
        chat_id=chat_id,
        message_id=msg_id,
        text='Выберите язык, НА который хотите перевести:',
        reply_markup=languages_btn(text_src)
    )


@bot.callback_query_handler(func=lambda call: call.data.startswith('lang_'))
def confirm_ask_dest(call: CallbackQuery):
    _, text_src, text_dest = call.data.split('_')
    chat_id = call.message.chat.id
    msg_id = call.message.message_id

    user_langs[chat_id] = (text_src, text_dest)
    print(f"ШАГ 1 (Выбор языка): {chat_id} -> {text_src} на {text_dest}", flush=True)

    bot.answer_callback_query(call.id)
    bot.edit_message_text(
        chat_id=chat_id,
        message_id=msg_id,
        text=f'Введите текст для перевода с {langs[text_src]} на {langs[text_dest]}:'
    )


@bot.message_handler(func=lambda message: True)
def translate_message(message: Message):
    chat_id = message.chat.id
    text = message.text
    print(f"ШАГ 2 (Получено сообщение): {chat_id} -> {text}", flush=True)

    if not text:
        bot.send_message(chat_id, 'Отправьте текстовое сообщение.')
        return

    if chat_id not in user_langs:
        bot.send_message(chat_id, 'Сначала выберите языки через команду /start')
        return

    text_src, text_dest = user_langs[chat_id]

    try:
        try:
            result = GoogleTranslator(source=text_src, target=text_dest).translate(text)
        except Exception as google_err:
            print(f"Google ошибка: {google_err}", flush=True)
            mm_src = MYMEMORY_CODES.get(text_src, text_src)
            mm_dest = MYMEMORY_CODES.get(text_dest, text_dest)
            result = MyMemoryTranslator(source=mm_src, target=mm_dest).translate(text)

        bot.send_message(chat_id, result)
        save_translate(chat_id, text_src, text_dest, text, result)
        bot.send_message(
            chat_id,
            f'Введите ещё текст ({langs[text_src]} ➡️ {langs[text_dest]}) или нажмите /start для смены языка:'
        )
    except Exception as e:
        bot.send_message(chat_id, 'Ошибка при переводе. Попробуйте снова.')
        print(f"Критическая ошибка: {e}", flush=True)


if __name__ == '__main__':
    init_db()
    bot.remove_webhook()
    print("=== БОТ ЗАПУЩЕН ===", flush=True)
    bot.infinity_polling(skip_pending=True)
