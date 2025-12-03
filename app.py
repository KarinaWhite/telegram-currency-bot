# app.py
import telebot
from config import TOKEN, CURRENCIES
from extensions import APIException, CurrencyConverter

# Инициализация бота
bot = telebot.TeleBot(TOKEN)


# --- Обработка команд /start и /help ---
@bot.message_handler(commands=['start', 'help'])
def handle_start_help(message: telebot.types.Message):
    text = (
        '👋 Привет! Я бот-конвертер валют.\n\n'
        'Чтобы узнать цену, отправьте мне сообщение в следующем формате:\n'
        '<имя_валюты_которую_продаёте> <имя_валюты_которую_покупаете> <количество_продаваемой_валюты>\n\n'
        '**Пример:** `доллар рубль 100`\n'
        '(Это покажет, сколько рублей стоит **100 долларов**)\n\n'
        'Для просмотра списка доступных валют используйте команду /values.'
    )
    bot.reply_to(message, text)


# --- Обработка команды /values ---
@bot.message_handler(commands=['values'])
def handle_values(message: telebot.types.Message):
    text = '💰 Доступные валюты:\n'
    for name in CURRENCIES:
        # Выводим имя (как его вводит пользователь) и его API-код
        text += f'* {name.capitalize()} ({CURRENCIES[name]})\n'
    bot.reply_to(message, text)


# --- Обработка запросов на конвертацию ---
@bot.message_handler(content_types=['text'])
def handle_convert(message: telebot.types.Message):
    try:
        # Разбиваем сообщение на части и приводим к нижнему регистру для удобства
        values = message.text.lower().split()

        # Проверка на корректное количество аргументов
        if len(values) != 3:
            raise APIException('Неверное количество параметров.\n'
                               'Ожидается 3 параметра: <из_валюты> <в_валюту> <количество>.')

        # Распаковка параметров
        base, quote, amount = values

        # Получение суммы через статический метод класса CurrencyConverter
        total_quote = CurrencyConverter.get_price(base, quote, amount)

    # --- 1. Обработка собственно написанного исключения APIException ---
    except APIException as e:
        # Отправка текста ошибки, сгенерированного в классе CurrencyConverter
        bot.reply_to(message, f'Ошибка пользователя: **{e.__class__.__name__}**\n{e}')

    # --- 2. Обработка других неожиданных ошибок ---
    except Exception as e:
        # Отправка текста любой другой непредвиденной ошибки
        bot.reply_to(message, f'Непредвиденная ошибка: **{e.__class__.__name__}**\n{e}')

    # --- 3. Вывод результата ---
    else:
        # Форматирование итогового сообщения
        # Приводим 'amount' к float для правильного отображения (мы уверены, что он корректен, так как он прошел проверки)
        base_amount = float(amount)

        # Получаем правильные имена валют для отображения
        base_name = base.capitalize()
        quote_name = quote.capitalize()

        text = (
            f'**{base_amount:,.2f} {base_name}** стоит **{total_quote:,.2f} {quote_name}**'
        )
        bot.reply_to(message, text)


# Запуск бота
print('Бот запущен. Нажмите Ctrl+C для остановки.')
bot.polling(none_stop=True)