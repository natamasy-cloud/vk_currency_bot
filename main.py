import vk_api
from vk_api.longpoll import VkLongPoll, VkEventType
from config import TOKEN
from extensions import APIException, CurrencyConverter

# Инициализация бота
vk_session = vk_api.VkApi(token=TOKEN)
longpoll = VkLongPoll(vk_session)

# Доступные валюты
AVAILABLE_CURRENCIES = {
    "евро": "EUR",
    "доллар": "USD", 
    "рубль": "RUB"
}

def send_message(user_id: int, message: str):
    """Отправка сообщения пользователю"""
    try:
        vk_session.method('messages.send', {
            'user_id': user_id,
            'message': message,
            'random_id': 0
        })
    except Exception as e:
        print(f"Ошибка при отправке сообщения: {e}")

def show_help(user_id: int):
    """Показывает справку по использованию бота"""
    help_text = """
🤖 **Бот для конвертации валют**

**Доступные валюты:**
• Евро (EUR)
• Доллар (USD)
• Рубль (RUB)

**Как использовать:**
Отправьте сообщение в формате:
`<исходная валюта> <целевая валюта> <количество>`

**Примеры:**
• `евро доллар 100` - конвертировать 100 евро в доллары
• `рубль доллар 5000` - конвертировать 5000 рублей в доллары
• `доллар евро 50.5` - конвертировать 50.5 долларов в евро

**Команды:**
• `/start` или `/help` - показать эту справку
• `/values` - показать доступные валюты

Для конвертации используйте названия валют:
евро, доллар, рубль
"""
    send_message(user_id, help_text)

def show_values(user_id: int):
    """Показывает список доступных валют"""
    values_text = "💰 **Доступные валюты:**\n\n"
    for currency in AVAILABLE_CURRENCIES.keys():
        values_text += f"• {currency.capitalize()}\n"
    values_text += f"\nВсего доступно: {len(AVAILABLE_CURRENCIES)} валют"
    send_message(user_id, values_text)

def process_currency_command(user_id: int, text: str):
    """Обрабатывает команду конвертации валюты"""
    try:
        # Разделяем введенную строку на части
        parts = text.lower().split()
        
        # Проверяем количество аргументов
        if len(parts) != 3:
            raise APIException(
                "Неверный формат команды!\n"
                "Требуется 3 параметра: <валюта1> <валюта2> <количество>\n"
                f"Вы ввели {len(parts)} параметр(ов).\n\n"
                "Пример правильного ввода:\n"
                "евро доллар 100"
            )
        
        base, quote, amount = parts
        
        # Получаем сконвертированную сумму
        result = CurrencyConverter.get_price(base, quote, amount)
        
        # Формируем ответ
        response_text = (
            f"💱 **Результат конвертации:**\n\n"
            f"{amount} {base.capitalize()} = {result} {quote.capitalize()}\n\n"
            f"📊 Курс: 1 {base.capitalize()} = {round(result / float(amount.replace(',', '.')), 2)} {quote.capitalize()}"
        )
        
        send_message(user_id, response_text)
        
    except APIException as e:
        # Отправляем пользователю понятное сообщение об ошибке
        send_message(user_id, f"❌ **Ошибка:**\n{str(e)}")
    except Exception as e:
        # Обработка непредвиденных ошибок
        error_message = f"⚠️ **Непредвиденная ошибка:**\n{str(e)}\n\nПожалуйста, попробуйте позже."
        send_message(user_id, error_message)
        print(f"Непредвиденная ошибка для пользователя {user_id}: {e}")

def main():
    """Основная функция бота"""
    print("Бот запущен и готов к работе...")
    
    try:
        for event in longpoll.listen():
            if event.type == VkEventType.MESSAGE_NEW and event.to_me:
                user_id = event.user_id
                message_text = event.text.strip()
                
                print(f"Получено сообщение от {user_id}: {message_text}")
                
                # Обработка команд
                if message_text.lower() in ["/start", "/help"]:
                    show_help(user_id)
                elif message_text.lower() == "/values":
                    show_values(user_id)
                else:
                    process_currency_command(user_id, message_text)
                    
    except KeyboardInterrupt:
        print("\nБот остановлен пользователем")
    except Exception as e:
        print(f"Критическая ошибка в работе бота: {e}")
        raise

if __name__ == "__main__":
    main()