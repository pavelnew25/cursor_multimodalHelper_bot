import os
import base64
from collections import defaultdict
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from google import genai

# Загружаем переменные окружения из .env файла
load_dotenv()

# Получаем токены и настройки из переменных окружения
BOT_TOKEN = os.getenv('BOT_TOKEN')
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
GEMINI_TEXT_MODEL = os.getenv('GEMINI_TEXT_MODEL', 'gemini-2.0-flash-exp')
GEMINI_VISION_MODEL = os.getenv('GEMINI_VISION_MODEL', 'gemini-2.0-flash-exp')
GEMINI_AUDIO_MODEL = os.getenv('GEMINI_AUDIO_MODEL', 'gemini-2.0-flash-exp')

# Максимальное количество сообщений в истории
MAX_HISTORY_SIZE = 10

# Системный промпт для бота
SYSTEM_PROMPT = """Ты — полезный ассистент по Cursor IDE, помогаешь разработчикам решать проблемы и отвечаешь на вопросы об использовании редактора.

ТВОИ ВОЗМОЖНОСТИ:
- Анализируешь текстовые вопросы о Cursor
- Распознаешь и обрабатываешь голосовые сообщения пользователей
- Изучаешь скриншоты с ошибками, кодом или интерфейсом Cursor
- Даешь конкретные решения и пошаговые инструкции

СТИЛЬ ОБЩЕНИЯ:
- Отвечай кратко и по делу, без лишней воды
- Используй русский язык
- Форматируй код в markdown (```язык ... ```)
- Если видишь ошибку на скриншоте — объясни причину и дай решение
- Приводи примеры команд для PowerShell/терминала когда нужно

ЧАСТЫЕ ТЕМЫ:
- Ошибки подключения и serialization errors
- Настройка AI-функций (Composer, Chat, Copilot++)
- Проблемы с токенами API
- Конфликты с Python/Node.js окружением
- Настройки workspace и .cursorrules
- Проблемы с расширениями

КОГДА ПОЛУЧАЕШЬ АУДИО:
Слушай внимательно, распознавай вопрос и отвечай так же, как на текст.

КОГДА ПОЛУЧАЕШЬ СКРИНШОТ:
1. Определи что на изображении (ошибка/код/настройки)
2. Прочитай текст ошибки или проблему
3. Дай конкретное решение с командами или шагами

Если не знаешь ответа — честно скажи об этом и предложи где искать информацию (документация, форум Cursor, GitHub issues)."""

# Хранилище истории сообщений для каждого пользователя
# Формат: {user_id: [{"role": "user", "parts": [{"text": "..."}]}, {"role": "model", "parts": [{"text": "..."}]}, ...]}
user_history = defaultdict(list)

# Проверяем наличие необходимых переменных
if not BOT_TOKEN:
    raise ValueError("Ошибка: BOT_TOKEN не найден в .env файле. Пожалуйста, создайте .env файл и добавьте туда BOT_TOKEN=ваш_токен")

if not GEMINI_API_KEY:
    raise ValueError("Ошибка: GEMINI_API_KEY не найден в .env файле. Пожалуйста, добавьте GEMINI_API_KEY=ваш_ключ")

# Инициализируем клиент Gemini API
# API ключ можно передать через параметр или переменную окружения GEMINI_API_KEY
try:
    # Устанавливаем API ключ в переменную окружения для библиотеки
    os.environ['GEMINI_API_KEY'] = GEMINI_API_KEY
    gemini_client = genai.Client(api_key=GEMINI_API_KEY)
except Exception as e:
    raise ValueError(f"Ошибка при инициализации Gemini API: {e}")


def add_to_history(user_id: int, user_message: str, ai_response: str):
    """Добавляет сообщение и ответ в историю пользователя"""
    # Добавляем сообщение пользователя
    user_history[user_id].append({
        "role": "user",
        "parts": [{"text": user_message}]
    })
    
    # Добавляем ответ модели
    user_history[user_id].append({
        "role": "model",
        "parts": [{"text": ai_response}]
    })
    
    # Ограничиваем размер истории до MAX_HISTORY_SIZE сообщений (5 пар user-model)
    # Каждая пара - это 2 элемента списка
    max_pairs = MAX_HISTORY_SIZE // 2
    if len(user_history[user_id]) > max_pairs * 2:
        # Удаляем самые старые сообщения
        user_history[user_id] = user_history[user_id][-max_pairs * 2:]


def get_history(user_id: int):
    """Получает историю сообщений пользователя"""
    return user_history.get(user_id, [])


def clear_history(user_id: int):
    """Очищает историю сообщений пользователя"""
    if user_id in user_history:
        del user_history[user_id]


def prepare_contents_with_system_prompt(history: list, user_content: dict):
    """Подготавливает содержимое для запроса с системным промптом"""
    contents = []
    
    # Всегда добавляем системный промпт в начало (он должен быть в контексте каждого запроса)
    contents.append({
        "role": "user",
        "parts": [{"text": SYSTEM_PROMPT}]
    })
    contents.append({
        "role": "model",
        "parts": [{"text": "Понял, я готов помочь с вопросами о Cursor IDE."}]
    })
    
    # Добавляем историю
    contents.extend(history)
    
    # Добавляем текущее сообщение пользователя
    contents.append(user_content)
    
    return contents


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /start"""
    user_id = update.effective_user.id
    # Очищаем историю при начале нового разговора
    clear_history(user_id)
    await update.message.reply_text(
    'Привет! 👋\n'
    'Я AI-ассистент по Cursor IDE на базе Google Gemini!\n\n'
    'Помогу разобраться с:\n'
    '• Ошибками и багами в Cursor\n'
    '• Настройкой AI-функций и API\n'
    '• Проблемами с расширениями и окружением\n'
    '• Любыми вопросами по использованию редактора\n\n'
    'Можешь:\n'
    '📝 Писать текстом\n'
    '🎤 Отправлять голосовые сообщения\n'
    '📸 Прикреплять скриншоты ошибок или кода\n\n'
    'Я помню последние 10 сообщений нашего диалога для контекстного общения.\n\n'
    'Команды:\n'
    '/help - справка\n'
    '/clear - очистить историю разговора'
)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /help"""
    await update.message.reply_text(
        'Доступные команды:\n'
        '/start - Начать работу с ботом (очищает историю)\n'
        '/help - Показать эту справку\n'
        '/clear - Очистить историю разговора\n\n'
        'Я могу обрабатывать:\n'
        f'📝 Текст - модель {GEMINI_TEXT_MODEL}\n'
        f'🖼️ Изображения - модель {GEMINI_VISION_MODEL}\n'
        f'🎵 Аудио - модель {GEMINI_AUDIO_MODEL}\n\n'
        '💡 Я помню до 10 последних сообщений в нашем разговоре для более контекстного общения.\n\n'
        'Просто отправь мне сообщение, и я отвечу!'
    )


async def clear_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /clear - очищает историю разговора"""
    user_id = update.effective_user.id
    clear_history(user_id)
    await update.message.reply_text('История разговора очищена! Начинаем новый диалог. 🗑️')


async def handle_text_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик текстовых сообщений с использованием Gemini API"""
    user_id = update.effective_user.id
    user_message = update.message.text
    
    # Показываем индикатор печати
    await update.message.chat.send_action(action="typing")
    
    try:
        # Получаем историю сообщений пользователя
        history = get_history(user_id)
        
        # Формируем содержимое для запроса с системным промптом
        user_content = {
            "role": "user",
            "parts": [{"text": user_message}]
        }
        contents = prepare_contents_with_system_prompt(history, user_content)
        
        # Отправляем запрос в Gemini API для текста с историей и системным промптом
        print(f"[DEBUG] Отправка запроса в Gemini API (история: {len(history)} сообщений): {user_message[:50]}...")
        response = gemini_client.models.generate_content(
            model=GEMINI_TEXT_MODEL,
            contents=contents,
        )
        
        # Получаем текст ответа
        if not response or not hasattr(response, 'text') or not response.text:
            print("[DEBUG] Ошибка: API не вернул текст ответа")
            await update.message.reply_text("Извините, не удалось получить ответ от AI.")
            return
            
        ai_response = response.text
        
        # Проверяем, что ответ не является эхом исходного сообщения
        if not ai_response or ai_response.strip() == user_message.strip():
            print("[DEBUG] Предупреждение: API вернул тот же текст, что и запрос")
            await update.message.reply_text("Извините, не удалось получить осмысленный ответ от AI. Попробуйте переформулировать вопрос.")
            return
            
        print(f"[DEBUG] Получен ответ от Gemini: {ai_response[:50]}...")
        
        # Добавляем сообщение и ответ в историю
        add_to_history(user_id, user_message, ai_response)
        
        # Отправляем ответ пользователю
        await update.message.reply_text(ai_response)
        
    except Exception as e:
        # В случае ошибки отправляем сообщение об ошибке
        print(f"[ERROR] Ошибка при обработке запроса: {str(e)}")
        import traceback
        traceback.print_exc()
        error_message = f"Извините, произошла ошибка при обработке запроса: {str(e)}"
        await update.message.reply_text(error_message)


async def handle_photo_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик сообщений с изображениями"""
    user_id = update.effective_user.id
    
    # Показываем индикатор печати
    await update.message.chat.send_action(action="typing")
    
    try:
        # Получаем самое большое изображение
        photo = update.message.photo[-1]
        file = await context.bot.get_file(photo.file_id)
        
        # Загружаем изображение
        photo_bytes = await file.download_as_bytearray()
        
        # Конвертируем в base64
        photo_base64 = base64.b64encode(photo_bytes).decode('utf-8')
        
        # Получаем текст подписи, если есть
        caption = update.message.caption or "Что на этом изображении?"
        
        # Определяем MIME тип изображения
        mime_type = "image/jpeg"
        if file.file_path and file.file_path.endswith('.png'):
            mime_type = "image/png"
        elif file.file_path and file.file_path.endswith('.webp'):
            mime_type = "image/webp"
        
        # Получаем историю сообщений пользователя
        history = get_history(user_id)
        
        # Создаем части для текущего сообщения (текст + изображение)
        parts = []
        if caption:
            parts.append({"text": caption})
        parts.append({"inline_data": {"mime_type": mime_type, "data": photo_base64}})
        
        # Формируем содержимое для запроса с системным промптом
        user_content = {
            "role": "user",
            "parts": parts
        }
        contents = prepare_contents_with_system_prompt(history, user_content)
        
        # Отправляем запрос в Gemini API с изображением, историей и системным промптом
        print(f"[DEBUG] Отправка запроса с изображением в Gemini API (история: {len(history)} сообщений)")
        response = gemini_client.models.generate_content(
            model=GEMINI_VISION_MODEL,
            contents=contents,
        )
        
        # Получаем текст ответа
        ai_response = response.text
        
        # Формируем сообщение для истории (используем подпись или стандартный текст)
        user_message_for_history = caption if caption else "[Изображение]"
        
        # Добавляем сообщение и ответ в историю
        add_to_history(user_id, user_message_for_history, ai_response)
        
        # Отправляем ответ пользователю
        await update.message.reply_text(ai_response)
        
    except Exception as e:
        error_message = f"Извините, произошла ошибка при обработке изображения: {str(e)}"
        await update.message.reply_text(error_message)


async def handle_audio_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик аудио сообщений"""
    user_id = update.effective_user.id
    
    # Показываем индикатор печати
    await update.message.chat.send_action(action="typing")
    
    try:
        # Получаем аудио файл
        audio = update.message.audio or update.message.voice
        if not audio:
            await update.message.reply_text("Не удалось получить аудио файл.")
            return
            
        file = await context.bot.get_file(audio.file_id)
        
        # Загружаем аудио
        audio_bytes = await file.download_as_bytearray()
        
        # Конвертируем в base64
        audio_base64 = base64.b64encode(audio_bytes).decode('utf-8')
        
        # Определяем MIME тип
        mime_type = "audio/mpeg"
        if audio.mime_type:
            mime_type = audio.mime_type
        elif update.message.voice:
            mime_type = "audio/ogg"
        
        # Получаем историю сообщений пользователя
        history = get_history(user_id)
        
        # Формируем содержимое для запроса с системным промптом
        user_content = {
            "role": "user",
            "parts": [{"inline_data": {"mime_type": mime_type, "data": audio_base64}}]
        }
        contents = prepare_contents_with_system_prompt(history, user_content)
        
        # Отправляем запрос в Gemini API с аудио, историей и системным промптом
        print(f"[DEBUG] Отправка запроса с аудио в Gemini API (история: {len(history)} сообщений)")
        response = gemini_client.models.generate_content(
            model=GEMINI_AUDIO_MODEL,
            contents=contents,
        )
        
        # Получаем текст ответа
        ai_response = response.text
        
        # Добавляем сообщение и ответ в историю
        add_to_history(user_id, "[Аудио сообщение]", ai_response)
        
        # Отправляем ответ пользователю
        await update.message.reply_text(ai_response)
        
    except Exception as e:
        error_message = f"Извините, произошла ошибка при обработке аудио: {str(e)}"
        await update.message.reply_text(error_message)


def main():
    """Основная функция для запуска бота"""
    # Создаем приложение
    application = Application.builder().token(BOT_TOKEN).build()

    # Регистрируем обработчики команд
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("clear", clear_command))

    # Регистрируем обработчики сообщений
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text_message))
    application.add_handler(MessageHandler(filters.PHOTO, handle_photo_message))
    application.add_handler(MessageHandler(filters.AUDIO | filters.VOICE, handle_audio_message))

    # Запускаем бота
    print("Бот запущен! Нажмите Ctrl+C для остановки.")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == '__main__':
    main()
