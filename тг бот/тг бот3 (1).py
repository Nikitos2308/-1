from aiogram import Bot, Dispatcher, Router
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.filters import CommandStart
import asyncio
import random
from datetime import datetime, timedelta
import re

# ⚠️ ВАЖНО: НИКОГДА не публикуйте реальный токен в открытых источниках!
# Для безопасности замените на свой токен от @BotFather
BOT_TOKEN = "8250136695:AAGIaO7JOMGH-ogNdYMxUjxOlmnW-mPEhWg"  # ОБЯЗАТЕЛЬНО ЗАМЕНИТЕ НА СВОЙ ТОКЕН!

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
router = Router()

# Глобальное хранилище состояний пользователей
user_state = {}

# Хранилище купленных билетов: {user_id: [билет1, билет2, ...]}
user_tickets = {}

# Справочник маршрутов с реальными данными
ROUTE_INFO = {
    "Москва → Санкт-Петербург": {
        "departure_station": "Москва Октябрьская (Ленинградский вокзал)",
        "arrival_station": "Санкт-Петербург-Главный (Московский вокзал)",
        "trains": {
            "Сапсан": (3.5, 4.0),
            "Невский экспресс": (4.5, 5.0),
            "Ласточка": (5.0, 6.0),
            "Гранд Экспресс": (7.5, 8.5),
            "Ночной экспресс": (8.0, 9.0),
            "Аврора": (7.0, 8.0)
        },
        "is_commuter": False,
        "schedule": ["05:30", "06:40", "07:45", "09:00", "10:15", "11:30", "13:00", "14:30", "16:00", "17:30", "19:00",
                     "21:00", "23:00"]
    },
    "Москва → Нижний Новгород": {
        "departure_station": "Восточный вокзал",
        "arrival_station": "Нижний Новгород-Московский",
        "trains": {
            "Ласточка": (3.83, 4.17),
            "Буревестник": (4.5, 5.5)
        },
        "is_commuter": False,
        "schedule": ["07:05", "08:35", "10:10", "12:40", "15:20", "18:00", "20:35"]
    },
    "Москва → Казань": {
        "departure_station": "Москва Казанская",
        "arrival_station": "Казань-Пассажирская",
        "trains": {
            "Ласточка": (11.5, 12.5),
            "Урал": (12.0, 13.0),
            "Волга": (11.0, 12.0)
        },
        "is_commuter": False,
        "schedule": ["08:00", "14:30", "22:00"]
    },
    "Москва → Сочи": {
        "departure_station": "Москва Курская",
        "arrival_station": "Адлер",
        "trains": {
            "Сочи": (26.0, 28.0),
            "Черноморец": (25.0, 27.0),
            "Двухэтажный": (24.0, 26.0)
        },
        "is_commuter": False,
        "schedule": ["10:00", "19:30"]
    },
    "Москва → Минск": {
        "departure_station": "Москва Белорусская",
        "arrival_station": "Минск-Пассажирский",
        "trains": {
            "Ласточка": (8.0, 9.0),
            "Беларусь": (9.0, 10.0)
        },
        "is_commuter": False,
        "schedule": ["07:20", "15:45", "22:10"]
    },
    "Москва → Симферополь": {
        "departure_station": "Москва Казанская",
        "arrival_station": "Симферополь",
        "trains": {
            "Таврия": (24.0, 26.0),
            "Гранд Сервис Экспресс": (23.0, 25.0),
            "Двухэтажный": (25.0, 27.0)
        },
        "is_commuter": False,
        "schedule": ["12:30", "20:00"]
    },
    "Москва → Мурманск": {
        "departure_station": "Москва Ленинградская",
        "arrival_station": "Мурманск",
        "trains": {
            "Обычный": (27.0, 29.0),
            "Арктика": (25.0, 27.0),
            "Двухэтажный": (26.0, 28.0)
        },
        "is_commuter": False,
        "schedule": ["09:00", "18:30"]
    },
    "Москва → Ярославль": {
        "departure_station": "Москва Ярославская",
        "arrival_station": "Ярославль-Главный",
        "trains": {
            "Экспресс": (3.5, 4.0),
            "Ласточка": (3.0, 3.5)
        },
        "is_commuter": False,
        "schedule": ["06:30", "09:15", "12:45", "16:20", "19:50"]
    },
    "Москва → Владимир": {
        "departure_station": "Москва Курская",
        "arrival_station": "Владимир",
        "trains": {
            "Ласточка": (1.8, 2.0),
            "Буревестник": (2.0, 2.3),
            "Экспресс": (1.9, 2.2)
        },
        "is_commuter": False,
        "schedule": ["06:00", "07:30", "09:00", "10:30", "12:00", "13:30", "15:00", "16:30", "18:00", "19:30", "21:00"]
    },
    "Москва → Калуга": {
        "departure_station": "Москва Курская",
        "arrival_station": "Калуга-1",
        "trains": {
            "Ласточка": (2.3, 2.5),
            "Стандарт плюс": (2.5, 2.8)
        },
        "is_commuter": False,
        "schedule": ["07:15", "10:45", "14:20", "18:00", "21:30"]
    },
    "Москва → Чехов": {
        "departure_station": "Москва-Пассажирская-Курская",
        "arrival_station": "Чехов",
        "trains": {
            "ЦППК": (1.33, 1.67),
            "Стандарт плюс": (1.17, 1.5),
            "Иволга": (1.25, 1.58)
        },
        "is_commuter": True,
        "schedule": ["05:45", "06:30", "07:15", "08:00", "08:45", "09:30", "10:15", "11:00", "11:45", "12:30",
                     "13:15", "14:00", "14:45", "15:30", "16:15", "17:00", "17:45", "18:30", "19:15", "20:00",
                     "20:45", "21:30", "22:15", "23:00"]
    },
    "Москва → Кубинка": {
        "departure_station": "Белорусский вокзал",
        "arrival_station": "Кубинка",
        "trains": {
            "ЦППК": (1.2, 1.5),
            "Стандарт плюс": (1.3, 1.7)
        },
        "is_commuter": True,
        "schedule": ["06:00", "07:20", "08:40", "10:00", "11:20", "12:40", "14:00", "15:20", "16:40", "18:00", "19:20",
                     "20:40", "22:00"]
    },
    "Москва → Домодедово": {
        "departure_station": "Москва-Павелецкая",
        "arrival_station": "Аэропорт Домодедово",
        "trains": {
            "Аэроэкспресс": (0.75, 0.92)
        },
        "is_commuter": True,
        "schedule": ["05:30", "06:00", "06:30", "07:00", "07:30", "08:00", "08:30", "09:00", "09:30", "10:00",
                     "10:30", "11:00", "11:30", "12:00", "12:30", "13:00", "13:30", "14:00", "14:30", "15:00",
                     "15:30", "16:00", "16:30", "17:00", "17:30", "18:00", "18:30", "19:00", "19:30", "20:00",
                     "20:30", "21:00", "21:30", "22:00", "22:30", "23:00", "23:30"]
    },
    "Москва → Подольск": {
        "departure_station": "Москва-Курская",
        "arrival_station": "Подольск",
        "trains": {
            "ЦППК": (0.67, 0.83),
            "Стандарт плюс": (0.75, 0.92),
            "Иволга": (0.7, 0.87)
        },
        "is_commuter": True,
        "schedule": ["05:30", "06:00", "06:30", "07:00", "07:30", "08:00", "08:30", "09:00", "09:30", "10:00",
                     "10:30", "11:00", "11:30", "12:00", "12:30", "13:00", "13:30", "14:00", "14:30", "15:00",
                     "15:30", "16:00", "16:30", "17:00", "17:30", "18:00", "18:30", "19:00", "19:30", "20:00",
                     "20:30", "21:00", "21:30", "22:00", "22:30", "23:00"]
    },
    "Москва → Дмитров": {
        "departure_station": "Москва Савёловская",
        "arrival_station": "Дмитров",
        "trains": {
            "ЦППК": (1.67, 2.0),
            "Ласточка": (1.5, 1.75),
            "Иволга": (1.58, 1.92)
        },
        "is_commuter": True,
        "schedule": ["06:00", "07:20", "08:40", "10:00", "11:20", "12:40", "14:00", "15:20", "16:40", "18:00", "19:20",
                     "20:40", "22:00"]
    },
    "Москва → Люберцы": {
        "departure_station": "Москва Казанская",
        "arrival_station": "Люберцы",
        "trains": {
            "ЦППК": (0.33, 0.42),
            "Стандарт плюс": (0.35, 0.47),
            "Иволга": (0.37, 0.5)
        },
        "is_commuter": True,
        "schedule": ["05:30", "06:00", "06:30", "07:00", "07:30", "08:00", "08:30", "09:00", "09:30", "10:00",
                     "10:30", "11:00", "11:30", "12:00", "12:30", "13:00", "13:30", "14:00", "14:30", "15:00",
                     "15:30", "16:00", "16:30", "17:00", "17:30", "18:00", "18:30", "19:00", "19:30", "20:00",
                     "20:30", "21:00", "21:30", "22:00", "22:30", "23:00"]
    },
    "Москва → Пушкино": {
        "departure_station": "Ярославский вокзал",
        "arrival_station": "Пушкино",
        "trains": {
            "Иволга": (0.42, 0.58),
            "Рэкс": (0.45, 0.67),
            "Экспресс": (0.5, 0.75),
            "ЦППК": (0.58, 0.83)
        },
        "is_commuter": True,
        "schedule": ["05:45", "06:30", "07:15", "08:00", "08:45", "09:30", "10:15", "11:00", "11:45", "12:30",
                     "13:15", "14:00", "14:45", "15:30", "16:15", "17:00", "17:45", "18:30", "19:15", "20:00",
                     "20:45", "21:30", "22:15", "23:00"]
    },
    "Москва → Сергиев Посад": {
        "departure_station": "Ярославский вокзал",
        "arrival_station": "Сергиев Посад",
        "trains": {
            "Иволга": (1.0, 1.33),
            "ЦППК": (1.25, 1.5)
        },
        "is_commuter": True,
        "schedule": ["06:00", "07:20", "08:40", "10:00", "11:20", "12:40", "14:00", "15:20", "16:40", "18:00", "19:20",
                     "20:40", "22:00"]
    },
    "Москва → Тула": {
        "departure_station": "Москва-Пассажирская-Курская",
        "arrival_station": "Тула-1",
        "trains": {
            "Фирменный экспресс": (2.0, 2.25),
            "Ласточка": (2.17, 2.42),
            "Стандарт плюс": (2.33, 2.5)
        },
        "is_commuter": True,
        "schedule": ["06:30", "08:15", "10:00", "11:45", "13:30", "15:15", "17:00", "18:45", "20:30", "22:15"]
    },
    "Москва → Серпухов": {
        "departure_station": "Москва-Пассажирская-Курская",
        "arrival_station": "Серпухов",
        "trains": {
            "Стандарт плюс": (1.58, 1.92),
            "ЦППК": (1.75, 2.0)
        },
        "is_commuter": True,
        "schedule": ["06:00", "07:20", "08:40", "10:00", "11:20", "12:40", "14:00", "15:20", "16:40", "18:00", "19:20",
                     "20:40", "22:00"]
    },
    "Москва → Зеленоград": {
        "departure_station": "Москва Октябрьская (Ленинградский вокзал)",
        "arrival_station": "Зеленоград",
        "trains": {
            "Ласточка": (0.58, 0.83),
            "Иволга": (0.67, 0.92)
        },
        "is_commuter": True,
        "schedule": ["06:00", "07:20", "08:40", "10:00", "11:20", "12:40", "14:00", "15:20", "16:40", "18:00", "19:20",
                     "20:40", "22:00"]
    },
    "Москва → Клин": {
        "departure_station": "Москва Октябрьская (Ленинградский вокзал)",
        "arrival_station": "Клин",
        "trains": {
            "ЦППК": (1.5, 1.83),
            "Ласточка": (1.33, 1.67)
        },
        "is_commuter": True,
        "schedule": ["06:30", "08:15", "10:00", "11:45", "13:30", "15:15", "17:00", "18:45", "20:30"]
    },
    "Москва → Петрозаводск": {
        "departure_station": "Москва Октябрьская (Ленинградский вокзал)",
        "arrival_station": "Петрозаводск-Пассажирский",
        "trains": {
            "Карелия": (13.0, 14.0),
            "Ласточка": (12.0, 13.0),
            "Обычный": (14.0, 15.0)
        },
        "is_commuter": False,
        "schedule": ["08:30", "16:45", "22:10"]
    },
    "Москва → Ташкент": {
        "departure_station": "Москва Казанская",
        "arrival_station": "Ташкент",
        "trains": {
            "Ташкент": (60.0, 65.0),
            "Сырдарья": (62.0, 67.0)
        },
        "is_commuter": False,
        "schedule": ["19:05"]
    },
    "Москва → Сухум": {
        "departure_station": "Москва Курский вокзал",
        "arrival_station": "Сухум",
        "trains": {
            "Сухуми": (38.0, 42.0),
            "Черноморец": (40.0, 44.0)
        },
        "is_commuter": False,
        "schedule": ["15:20"]
    },
    "Москва → Рязань": {
        "departure_station": "Москва Казанская",
        "arrival_station": "Рязань-1",
        "trains": {
            "Ласточка": (2.5, 3.0),
            "Экспресс": (3.0, 3.5),
            "Стандарт": (3.5, 4.0)
        },
        "is_commuter": False,
        "schedule": ["06:45", "09:30", "12:15", "15:40", "18:20", "21:00"]
    },
    "Москва → Улан-Батор": {
        "departure_station": "Москва Ярославская",
        "arrival_station": "Улан-Батор",
        "trains": {
            "Улан-Батор": (88.0, 94.0),
            "Монголия": (90.0, 96.0)
        },
        "is_commuter": False,
        "schedule": ["19:55"]
    },
    "Москва → Владивосток": {
        "departure_station": "Москва Ярославская",
        "arrival_station": "Владивосток",
        "trains": {
            "Россия": (166.0, 170.0),
            "Владивосток": (168.0, 172.0),
            "Дальний Восток": (170.0, 174.0)
        },
        "is_commuter": False,
        "schedule": ["14:05", "23:55"]
    },
    "Москва → Саратов": {
        "departure_station": "Москва Павелецкая",
        "arrival_station": "Саратов-Пассажирский",
        "trains": {
            "Саратов": (15.0, 16.5),
            "Волга": (16.0, 17.5),
            "Экспресс": (14.5, 16.0)
        },
        "is_commuter": False,
        "schedule": ["08:20", "14:45", "20:10"]
    },
    # ===== НОВЫЕ МАРШРУТЫ =====
    "Москва → Железнодорожная": {
        "departure_station": "Москва Казанская",
        "arrival_station": "Железнодорожная",
        "trains": {
            "ЦППК": (1.33, 1.67),
            "Стандарт плюс": (1.25, 1.5),
            "Иволга": (1.17, 1.42)
        },
        "is_commuter": True,
        "schedule": ["05:45", "06:30", "07:15", "08:00", "08:45", "09:30", "10:15", "11:00", "11:45", "12:30",
                     "13:15", "14:00", "14:45", "15:30", "16:15", "17:00", "17:45", "18:30", "19:15", "20:00",
                     "20:45", "21:30", "22:15", "23:00"]
    },
    "Москва → Апрелевка": {
        "departure_station": "Москва Курская",
        "arrival_station": "Апрелевка",
        "trains": {
            "ЦППК": (1.17, 1.5),
            "Стандарт плюс": (1.0, 1.33),
            "Иволга": (0.92, 1.25)
        },
        "is_commuter": True,
        "schedule": ["06:00", "07:20", "08:40", "10:00", "11:20", "12:40", "14:00", "15:20", "16:40", "18:00", "19:20",
                     "20:40", "22:00"]
    },
    "Москва → Тверь": {
        "departure_station": "Москва Октябрьская (Ленинградский вокзал)",
        "arrival_station": "Тверь",
        "trains": {
            "Ласточка": (1.83, 2.17),
            "Экспресс": (2.0, 2.33),
            "Стандарт": (2.33, 2.67)
        },
        "is_commuter": False,
        "schedule": ["06:15", "08:00", "10:30", "13:00", "15:30", "18:00", "20:30"]
    },
    "Москва → Аэропорт Внуково": {
        "departure_station": "Москва-Киевская",
        "arrival_station": "Аэропорт Внуково",
        "trains": {
            "Экспресс": (0.67, 0.83)
        },
        "is_commuter": True,
        "schedule": ["06:00", "07:00", "08:00", "09:00", "10:00", "11:00", "12:00", "13:00", "14:00", "15:00",
                     "16:00", "17:00", "18:00", "19:00", "20:00", "21:00", "22:00", "23:00"]
    },
    "Москва → Аэропорт Шереметьево": {
        "departure_station": "Москва Савёловская",
        "arrival_station": "Аэропорт Шереметьево",
        "trains": {
            "Аэроэкспресс": (0.58, 0.75)
        },
        "is_commuter": True,
        "schedule": ["05:30", "06:30", "07:30", "08:30", "09:30", "10:30", "11:30", "12:30", "13:30", "14:30",
                     "15:30", "16:30", "17:30", "18:30", "19:30", "20:30", "21:30", "22:30", "23:30"]
    },
    # ===== НОВЫЕ МАРШРУТЫ (добавлены по запросу) =====
    "Москва → Захарово": {
        "departure_station": "Москва Курская",
        "arrival_station": "Захарово",
        "trains": {
            "ЦППК": (1.83, 2.17),
            "Стандарт плюс": (1.67, 2.0),
            "Иволга": (1.5, 1.83)
        },
        "is_commuter": True,
        "schedule": ["06:30", "09:15", "12:00", "14:45", "17:30", "20:15", "22:00"]
    },
    "Москва → Балашиха": {
        "departure_station": "Москва Курская",
        "arrival_station": "Балашиха",
        "trains": {
            "ЦППК": (0.75, 0.92),
            "Стандарт плюс": (0.67, 0.83),
            "Иволга": (0.58, 0.75)
        },
        "is_commuter": True,
        "schedule": ["05:30", "06:30", "07:30", "08:30", "09:30", "10:30", "11:30", "12:30", "13:30", "14:30",
                     "15:30", "16:30", "17:30", "18:30", "19:30", "20:30", "21:30", "22:30", "23:30"]
    },
    "Москва → Яганово": {
        "departure_station": "Москва Павелецкая",
        "arrival_station": "Яганово",
        "trains": {
            "ЦППК": (1.25, 1.58),
            "Стандарт плюс": (1.08, 1.42),
            "Иволга": (1.0, 1.33)
        },
        "is_commuter": True,
        "schedule": ["06:15", "08:45", "11:15", "13:45", "16:15", "18:45", "21:15"]
    }
}


# Утилита для создания клавиатуры
def create_keyboard(buttons, one_time=True):
    keyboard = []
    max_buttons_per_row = 2
    for i in range(0, len(buttons), max_buttons_per_row):
        row = [KeyboardButton(text=btn) for btn in buttons[i:i + max_buttons_per_row]]
        keyboard.append(row)
    if "❌ Отмена" not in buttons:
        keyboard.append([KeyboardButton(text="❌ Отмена")])
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True, one_time_keyboard=one_time)


# Расчёт времени прибытия с учётом типа поезда
def calculate_arrival(departure_date: str, departure_time: str, route_name: str, train_name: str) -> tuple:
    """Возвращает (дата_прибытия, время_прибытия, длительность_в_пути)"""
    route = ROUTE_INFO[route_name]
    train_info = route["trains"][train_name]
    duration_hours = random.uniform(train_info[0], train_info[1])

    departure_dt = datetime.strptime(f"{departure_date} {departure_time}", "%d.%m.%Y %H:%M")
    arrival_dt = departure_dt + timedelta(hours=duration_hours)
    arrival_date = arrival_dt.strftime("%d.%m.%Y")
    arrival_time = arrival_dt.strftime("%H:%M")

    hours = int(duration_hours)
    minutes = int((duration_hours - hours) * 60)
    duration_str = f"{hours} ч {minutes} мин" if minutes > 0 else f"{hours} ч"

    return arrival_date, arrival_time, duration_str


# Форматирование билета для сохранения и отображения
def format_ticket(state, route_data, train_type, train_name, train_number, wagon, seat, price):
    ticket_text = f"""
🎫 БИЛЕТ №{random.randint(100000, 999999)}

👤 Пассажир: {state['fio']}
🚆 Маршрут: {state['route']}

🚉 Отправление:
   Станция: {route_data['departure_station']}
   Дата: {state['date']} в {state['time']}

🚉 Прибытие:
   Станция: {route_data['arrival_station']}
   Дата: {state['arrival_date']} в {state['arrival_time']}

⏱ В пути: {state['duration']}
🚂 {train_type}
   Название: «{train_name}»
   № поезда: {train_number}
🏠 Вагон: {wagon}, место: {seat}
💰 Стоимость: {price} ₽
"""
    return ticket_text.strip()


# Старт
@router.message(CommandStart())
async def start(message: Message):
    user_id = message.from_user.id
    user_state.pop(user_id, None)  # Очистка предыдущего состояния

    # Инициализация хранилища билетов для пользователя
    if user_id not in user_tickets:
        user_tickets[user_id] = []

    await message.answer(
        "🚂 Демо-бот ж/д билетов РЖД\n\n"
        "Выберите действие:",
        reply_markup=create_keyboard(["🎫 Купить билет", "🎫 Мои билеты"], one_time=False)
    )


# Обработчик главного меню
@router.message(lambda msg: msg.text == "🎫 Купить билет")
async def buy_ticket_start(message: Message):
    user_id = message.from_user.id
    user_state[user_id] = {"step": "fio"}
    await message.answer(
        "👤 Введите ФИО (фамилия имя отчество):\n"
        "Пример: Иванов Иван Иванович",
        reply_markup=create_keyboard(["❌ Отмена"], one_time=False)
    )


@router.message(lambda msg: msg.text == "🎫 Мои билеты")
async def show_tickets(message: Message):
    user_id = message.from_user.id

    # Инициализация если нет билетов
    if user_id not in user_tickets or not user_tickets[user_id]:
        await message.answer(
            "📭 У вас пока нет купленных билетов.\n"
            "Нажмите «🎫 Купить билет», чтобы приобрести первый!",
            reply_markup=create_keyboard(["🎫 Купить билет"], one_time=False)
        )
        return

    # Формирование списка билетов
    tickets_text = "🎫 Ваши билеты:\n\n"
    for i, ticket in enumerate(user_tickets[user_id], 1):
        # Извлекаем ФИО и маршрут для краткого отображения
        try:
            fio = ticket.split('👤 Пассажир: ')[1].split('\n')[0]
            route = ticket.split('🚆 Маршрут: ')[1].split('\n')[0]
            date = ticket.split('Дата: ')[1].split(' в')[0]
            tickets_text += f"Билет #{i}\n👤 {fio}\n🚆 {route}\n📅 {date}\n\n"
        except Exception:
            tickets_text += f"Билет #{i}: [данные недоступны]\n\n"

    tickets_text += "⚠️ Это демо-билеты. Для реальной поездки используйте официальные сервисы РЖД."

    await message.answer(
        tickets_text,
        reply_markup=create_keyboard(["🎫 Купить билет", "🎫 Мои билеты"], one_time=False)
    )


# Обработчик отмены
@router.message(lambda msg: msg.text == "❌ Отмена")
async def cancel(message: Message):
    user_id = message.from_user.id
    user_state.pop(user_id, None)
    await message.answer(
        "❌ Операция отменена",
        reply_markup=create_keyboard(["🎫 Купить билет", "🎫 Мои билеты"], one_time=False)
    )


# Обработчик всех сообщений (только для активных сессий покупки билета)
@router.message()
async def handle_message(message: Message):
    # Пропускаем не-текстовые сообщения
    if not message.text:
        return

    user_id = message.from_user.id
    text = message.text.strip()

    # Если пользователь нажал кнопку главного меню вне процесса покупки - обрабатываем
    if text in ["🎫 Купить билет", "🎫 Мои билеты"] and user_id not in user_state:
        if text == "🎫 Купить билет":
            await buy_ticket_start(message)
        else:
            await show_tickets(message)
        return

    # Обрабатываем ТОЛЬКО если у пользователя есть активное состояние покупки
    if user_id not in user_state:
        # Игнорируем сообщения вне процесса покупки билета
        return

    # Инициализация хранилища билетов
    if user_id not in user_tickets:
        user_tickets[user_id] = []

    state = user_state[user_id]
    step = state.get("step", "fio")

    # Шаг 1: ФИО
    if step == "fio":
        # Исправленное регулярное выражение для кириллицы (включая Ё/ё)
        if len(text.split()) < 3 or not re.match(r'^[А-ЯЁа-яё]+ [А-ЯЁа-яё]+ [А-ЯЁа-яё]+$', text):
            await message.answer(
                "❌ Некорректное ФИО.\nПример: Иванов Иван Иванович",
                reply_markup=create_keyboard(["❌ Отмена"], one_time=False)
            )
            return

        state["fio"] = text
        state["step"] = "route"
        route_buttons = list(ROUTE_INFO.keys())
        await message.answer(
            "📍 Выберите маршрут:",
            reply_markup=create_keyboard(route_buttons, one_time=False)
        )

    # Шаг 2: Маршрут
    elif step == "route":
        if text not in ROUTE_INFO:
            await message.answer(
                "❌ Выберите маршрут из списка ниже",
                reply_markup=create_keyboard(list(ROUTE_INFO.keys()), one_time=False)
            )
            return

        state["route"] = text
        state["step"] = "train"
        route_data = ROUTE_INFO[text]
        train_buttons = list(route_data["trains"].keys())
        await message.answer(
            "🚄 Выберите тип поезда:",
            reply_markup=create_keyboard(train_buttons, one_time=False)
        )

    # Шаг 3: Тип поезда
    elif step == "train":
        route_data = ROUTE_INFO[state["route"]]
        if text not in route_data["trains"]:
            train_buttons = list(route_data["trains"].keys())
            await message.answer(
                "❌ Выберите тип поезда из списка",
                reply_markup=create_keyboard(train_buttons, one_time=False)
            )
            return

        state["train"] = text
        state["step"] = "date"
        dates = [(datetime.now() + timedelta(days=i)).strftime("%d.%m.%Y (%a)")
                 .replace("Mon", "Пн").replace("Tue", "Вт").replace("Wed", "Ср")
                 .replace("Thu", "Чт").replace("Fri", "Пт").replace("Sat", "Сб").replace("Sun", "Вс")
                 for i in range(1, 8)]
        await message.answer(
            "📅 Выберите дату отправления:",
            reply_markup=create_keyboard(dates, one_time=False)
        )

    # Шаг 4: Дата
    elif step == "date":
        match = re.search(r'(\d{2}\.\d{2}\.\d{4})', text)
        if not match:
            dates = [(datetime.now() + timedelta(days=i)).strftime("%d.%m.%Y (%a)")
                     .replace("Mon", "Пн").replace("Tue", "Вт").replace("Wed", "Ср")
                     .replace("Thu", "Чт").replace("Fri", "Пт").replace("Sat", "Сб").replace("Sun", "Вс")
                     for i in range(1, 8)]
            await message.answer(
                "❌ Выберите дату из списка",
                reply_markup=create_keyboard(dates, one_time=False)
            )
            return

        state["date"] = match.group(1)
        state["step"] = "time"
        route_data = ROUTE_INFO[state["route"]]
        times = route_data["schedule"]
        await message.answer(
            "⏰ Выберите время отправления:",
            reply_markup=create_keyboard(times, one_time=False)
        )

    # Шаг 5: Время и генерация билета
    elif step == "time":
        if not re.match(r'^([01]?[0-9]|2[0-3]):[0-5][0-9]$', text):
            route_data = ROUTE_INFO[state["route"]]
            times = route_data["schedule"]
            await message.answer(
                "❌ Выберите время из списка",
                reply_markup=create_keyboard(times, one_time=False)
            )
            return

        state["time"] = text

        # Используем выбранный пользователем поезд
        route_data = ROUTE_INFO[state["route"]]
        train_name = state["train"]

        # Расчет времени прибытия с учетом типа поезда
        arrival_date, arrival_time, duration = calculate_arrival(
            state["date"], state["time"], state["route"], train_name
        )
        state["arrival_date"] = arrival_date
        state["arrival_time"] = arrival_time
        state["duration"] = duration

        is_commuter = route_data["is_commuter"]

        if is_commuter:
            train_type = "Электропоезд"
            train_number = f"Э{random.randint(100, 999)}"
            wagon = random.randint(1, 12)
            seat = "без места" if random.random() > 0.35 else str(random.randint(1, 54))
            price = random.randint(120, 550)
        else:
            train_type = "Поезд дальнего следования"
            train_number = f"{random.randint(10, 999)}{random.choice(['С', 'Э', 'А', 'Й', 'У', 'В', 'М', 'Р', 'Д'])}"
            wagon = random.randint(1, 18)
            seat = random.randint(1, 40)
            # Динамическая цена в зависимости от типа поезда и маршрута
            if train_name == "Сапсан":
                price = random.randint(3500, 6500)
            elif train_name in ["Ласточка", "Невский экспресс", "Карелия"]:
                price = random.randint(2500, 4500)
            elif train_name in ["Ташкент", "Сырдарья"]:
                price = random.randint(8000, 12000)  # Международный маршрут
            elif train_name in ["Сухуми", "Черноморец"]:
                price = random.randint(5000, 7500)  # Курортный маршрут
            elif train_name in ["Улан-Батор", "Монголия"]:
                price = random.randint(15000, 22000)  # Длинный международный маршрут
            elif train_name == "Россия":
                price = random.randint(12000, 18000)  # Самый длинный маршрут России
            elif train_name in ["Владивосток", "Дальний Восток"]:
                price = random.randint(10000, 15000)  # Дальний Восток
            elif train_name in ["Саратов", "Волга", "Экспресс"]:
                price = random.randint(2500, 4500)  # Региональный маршрут
            elif train_name in ["Тверь", "Захарово", "Балашиха", "Яганово"]:
                price = random.randint(250, 850)  # Пригородные маршруты
            else:
                price = random.randint(1800, 3500)

        # Формирование билета
        ticket = format_ticket(state, route_data, train_type, train_name, train_number, wagon, seat, price)

        # Сохранение билета
        user_tickets[user_id].append(ticket)

        # Отправка билета пользователю
        full_ticket = f"{ticket}\n\n━━━━━━━━━━━━━━━━━━━━━━━\n⚠️ Это демо-билет. Для реальной покупки:\n• Дальнее следование: приложение РЖД или rzd.ru\n• Электрички: приложение «Транспорт Москвы»"

        await message.answer(
            full_ticket,
            reply_markup=create_keyboard(["🎫 Купить билет", "🎫 Мои билеты"], one_time=False)
        )
        user_state.pop(user_id, None)


# Запуск бота
async def main():
    dp.include_router(router)
    print("✅ Бот запущен. Нажмите Ctrl+C для остановки")
    print("⚠️ ОБЯЗАТЕЛЬНО замените BOT_TOKEN на свой токен от @BotFather перед запуском!")
    print("🔒 НИКОГДА не публикуйте реальный токен в открытых источниках (GitHub, чаты и т.д.)")
    try:
        await dp.start_polling(bot, handle_signals=True)
    finally:
        await bot.session.close()


if __name__ == "__main__":
    # Для корректной работы в Windows
    import sys

    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

    asyncio.run(main())