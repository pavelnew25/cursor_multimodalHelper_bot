# Telegram AI-ассистент по Cursor IDE

Telegram бот с интеграцией Google Gemini API, специализирующийся на помощи разработчикам с вопросами и проблемами, связанными с Cursor IDE.

![/Start](images/start.png)

![Code_generate](images/code_generate.png)

![Resume](images/resume.png)

![Image_analitic](images/image_analys.png)

## Установка и запуск

### 1. Создание виртуального окружения (если еще не создано)
```bash
python -m venv venv
```

### 2. Активация виртуального окружения

**В PowerShell:**
```powershell
.\venv\Scripts\Activate.ps1
```

**В CMD:**
```cmd
venv\Scripts\activate.bat
```

**В Git Bash:**
```bash
source venv/Scripts/activate
```

### 3. Установка зависимостей
```bash
pip install -r requirements.txt
```

### 4. Настройка токенов и API ключей

#### 4.1. Получение токена Telegram бота

1. Откройте Telegram и найдите [@BotFather](https://t.me/BotFather)
2. Отправьте команду `/newbot`
3. Следуйте инструкциям для создания бота
4. Скопируйте полученный токен

#### 4.2. Получение API ключа Gemini

1. Перейдите на [Google AI Studio](https://aistudio.google.com/)
2. Войдите в свой аккаунт Google
3. Создайте новый API ключ или используйте существующий
4. Скопируйте API ключ

#### 4.3. Настройка файла .env

Откройте файл `.env` в корне проекта и добавьте следующие переменные:

```
BOT_TOKEN=ваш_токен_telegram_бота
GEMINI_API_KEY=ваш_ключ_gemini_api
GEMINI_TEXT_MODEL=gemini-2.0-flash-exp
GEMINI_VISION_MODEL=gemini-2.0-flash-exp
GEMINI_AUDIO_MODEL=gemini-2.0-flash-exp
```

**Переменные окружения (опционально):**
- `GEMINI_TEXT_MODEL` - модель для обработки текста (по умолчанию: `gemini-2.0-flash-exp`)
- `GEMINI_VISION_MODEL` - модель для обработки изображений (по умолчанию: `gemini-2.0-flash-exp`)
- `GEMINI_AUDIO_MODEL` - модель для обработки аудио (по умолчанию: `gemini-2.0-flash-exp`)

**Доступные модели Gemini:**
- `gemini-2.0-flash-exp` - быстрая экспериментальная модель (по умолчанию)
- `gemini-1.5-flash` - стабильная быстрая модель
- `gemini-1.5-pro` - более мощная модель для сложных задач

**Важно:** Файл `.env` уже добавлен в `.gitignore` и не будет загружен в Git.

### 5. Запуск бота
```bash
python main.py
```

### 6. Деактивация виртуального окружения (когда закончите работу)
```bash
deactivate
```

## Использование

После запуска бота:

### Команды:
- `/start` - приветствие и информация о боте (очищает историю разговора)
- `/help` - справка по командам
- `/clear` - очистить историю разговора

### Возможности:
- **Текстовые сообщения** - отправьте любой вопрос о Cursor IDE, и бот ответит с помощью AI
- **Изображения** - отправьте скриншот с ошибкой, кодом или настройками, бот проанализирует и даст решение
- **Аудио сообщения** - отправьте голосовое сообщение с вопросом, бот распознает и ответит

### Особенности:
- **Контекстная память** - бот помнит до 10 последних сообщений в разговоре для более осмысленного диалога
- **Специализация** - бот настроен как ассистент по Cursor IDE и помогает с:
  - Ошибками подключения и serialization errors
  - Настройкой AI-функций (Composer, Chat, Copilot++)
  - Проблемами с токенами API
  - Конфликтами с Python/Node.js окружением
  - Настройками workspace и .cursorrules
  - Проблемами с расширениями

Для остановки бота нажмите `Ctrl+C`

## Документация

- [Gemini API Documentation](https://ai.google.dev/gemini-api/docs)
- [Telegram Bot API](https://core.telegram.org/bots/api)

