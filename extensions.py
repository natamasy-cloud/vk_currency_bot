import requests
import json

class APIException(Exception):
    """Класс для обработки ошибок API"""
    pass

class CurrencyConverter:
    """Класс для конвертации валют"""
    
    # Словарь с доступными валютами
    currencies = {
        "евро": "EUR",
        "доллар": "USD",
        "рубль": "RUB"
    }
    
    @staticmethod
    def get_price(base: str, quote: str, amount: str) -> float:
        """
        Получает цену конвертации валюты
        
        Параметры:
        base - валюта, которую конвертируем
        quote - валюта, в которую конвертируем
        amount - количество конвертируемой валюты
        
        Возвращает:
        float - сконвертированная сумма
        """
        
        # Приводим к нижнему регистру
        base = base.lower()
        quote = quote.lower()
        
        # Проверка на одинаковые валюты
        if base == quote:
            raise APIException(f"Нельзя переводить одинаковые валюты: {base}")
        
        # Проверка существования базовой валюты
        if base not in CurrencyConverter.currencies:
            raise APIException(f"Валюта '{base}' не поддерживается.\n"
                             f"Доступные валюты: {', '.join(CurrencyConverter.currencies.keys())}")
        
        # Проверка существования целевой валюты
        if quote not in CurrencyConverter.currencies:
            raise APIException(f"Валюта '{quote}' не поддерживается.\n"
                             f"Доступные валюты: {', '.join(CurrencyConverter.currencies.keys())}")
        
        # Проверка корректности количества
        try:
            amount_float = float(amount.replace(',', '.'))
            if amount_float <= 0:
                raise APIException("Количество должно быть положительным числом")
        except ValueError:
            raise APIException(f"Не удалось обработать количество '{amount}'. "
                             f"Введите число (например, 100 или 0.5)")
        
        # Получаем коды валют
        base_code = CurrencyConverter.currencies[base]
        quote_code = CurrencyConverter.currencies[quote]
        
        try:
            # Запрос к API для получения курса валют
            url = f"https://api.exchangerate-api.com/v4/latest/{base_code}"
            response = requests.get(url, timeout=10)
            
            # Проверка успешности запроса
            if response.status_code != 200:
                raise APIException(f"Ошибка при получении курса валют. "
                                 f"Код ошибки: {response.status_code}")
            
            # Парсинг JSON ответа
            data = json.loads(response.text)
            
            # Получение курса конвертации
            if quote_code not in data['rates']:
                raise APIException(f"Курс для валюты {quote} не найден")
            
            rate = data['rates'][quote_code]
            total = rate * amount_float
            
            # Округляем до 2 знаков после запятой
            return round(total, 2)
            
        except requests.exceptions.RequestException as e:
            raise APIException(f"Ошибка сети при обращении к API: {str(e)}")
        except json.JSONDecodeError as e:
            raise APIException(f"Ошибка при обработке ответа API: {str(e)}")
        except KeyError as e:
            raise APIException(f"Неожиданный формат ответа от API: {str(e)}")
        except Exception as e:
            raise APIException(f"Неизвестная ошибка при получении курса: {str(e)}")