# extensions.py
import requests
import json
from config import CURRENCIES, API_URL


# 1. Пользовательское исключение
class APIException(Exception):
    """Собственно написанное исключение для обработки ошибок API и ввода пользователя."""
    pass


# 2. Класс для конвертации валют со статическим методом
class CurrencyConverter:
    @staticmethod
    def get_price(base: str, quote: str, amount: str):
        """
        Статический метод для получения цены одной валюты в другой.

        :param base: Имя валюты, цену которой надо узнать (например, 'доллар').
        :param quote: Имя валюты, цену в которой надо узнать (например, 'рубль').
        :param amount: Количество переводимой валюты (например, '10').
        :return: Рассчитанная сумма.
        """
        # --- 1. Проверка доступности валют ---
        if base not in CURRENCIES:
            raise APIException(f'Не удалось обработать валюту "{base}".\n'
                               f'Проверьте список доступных валют командой /values.')

        if quote not in CURRENCIES:
            raise APIException(f'Не удалось обработать валюту "{quote}".\n'
                               f'Проверьте список доступных валют командой /values.')

        if base == quote:
            raise APIException(f'Невозможно конвертировать одинаковые валюты "{base}".')

        # --- 2. Проверка количества ---
        try:
            amount = float(amount)
        except ValueError:
            raise APIException(f'Не удалось обработать количество "{amount}".\n'
                               f'Количество должно быть числом.')

        if amount <= 0:
            raise APIException('Количество должно быть положительным числом.')

        # --- 3. Получение курса валют через API ---
        # Получаем API-коды
        base_ticker = CURRENCIES[base]
        quote_ticker = CURRENCIES[quote]

        # Формируем URL запроса. Получаем курс относительно базовой валюты (base)
        url = f'{API_URL}{base_ticker}'

        try:
            # Отправка запроса с использованием библиотеки requests
            response = requests.get(url)
            response.raise_for_status()  # Вызывает исключение HTTPError для плохих ответов (4xx или 5xx)
        except requests.exceptions.RequestException as e:
            # Ошибка сети или HTTP
            raise APIException(f'Ошибка при выполнении запроса к API: {e}')

        # --- 4. Парсинг ответа с использованием библиотеки json ---
        try:
            data = response.json()
        except json.JSONDecodeError:
            # Ошибка парсинга JSON
            raise APIException('Ошибка: Не удалось декодировать ответ API (некорректный JSON).')

        # --- 5. Расчет суммы ---
        try:
            # Извлекаем курс обмена
            rate = data['rates'][quote_ticker]
        except KeyError:
            # Ошибка, если API не вернуло нужный курс
            raise APIException(f'Ошибка: Не удалось найти курс для "{quote_ticker}" в ответе API.')

        # Расчет итоговой суммы
        total_quote = amount * rate

        return total_quote