import asyncio
from aiogram import Bot, Dispatcher,F

from aiogram.filters import CommandStart, Command
from aiogram.types import Message

import random

import aiohttp  # Импортируем библиотеку для асинхронных HTTP-запросов

from config import TOKEN, WEATHER_API_KEY





bot = Bot(token=TOKEN)
dp = Dispatcher()


@dp.message(Command('photo'))
async def photo(message: Message):
    list = ['https://img.freepik.com/premium-photo/cute-little-cat-kitty-baby-animal_853115-5758.jpg','https://klike.net/uploads/posts/2022-06/1654842644_4.jpg',
'https://fikiwiki.com/uploads/posts/2022-02/1644845170_28-fikiwiki-com-p-nyashnie-kotiki-milie-kartinki-29.jpg']
    rand_photo = random.choice(list)
    await message.answer_photo(photo=rand_photo, caption='Это супер крутая картинка')

#Прописываем хендлер и варианты ответов:

@dp.message(F.photo)
async def react_photo(message: Message):
    list = ['Ого, какая фотка!', 'Непонятно, что это такое', 'Не отправляй мне такое больше']
    rand_answ = random.choice(list)
    await message.answer(rand_answ)


@dp.message(F.text == "что такое ИИ?")
async def aitext(message: Message):
    await message.answer('Искусственный интеллект — это свойство искусственных интеллектуальных систем выполнять творческие функции, которые традиционно считаются прерогативой человека; наука и технология создания интеллектуальных машин, особенно интеллектуальных компьютерных программ')



@dp.message(Command('help'))
async def help(message: Message):
    await message.answer("Этот бот умеет выполнять команды:\n/start\n/help\n/weather")



async def main():
    await dp.start_polling(bot)



@dp.message(CommandStart())
async def start(message: Message):
    await message.answer("Приветики, я бот!")

    # ========== НОВАЯ ФУНКЦИОНАЛЬНОСТЬ: ПОГОДА ==========
@dp.message(Command('weather'))
async def cmd_weather(message: Message):
        """
        Обработчик команды /weather.
        Просит пользователя ввести название города.
        """
        await message.answer("Напишите мне название города, и я пришлю сводку о погоде!")

@dp.message(F.text & ~(F.text.startswith('/')))  # Фильтруем текстовые сообщения, не начинающиеся с '/'
async def get_city_and_send_weather(message: Message):
        """
        Этот хендлер будет реагировать на текстовые сообщения (названия городов),
        которые пользователь отправляет после команды /weather.
        """
        city_name = message.text.strip()

        # Вызываем функцию для получения данных о погоде
        weather_data = await get_weather(city_name)

        # Отправляем результат пользователю
        await message.answer(weather_data)

async def get_weather(city_name: str) -> str:
        """
        Асинхронная функция для запроса погоды у OpenWeatherMap API.
        """
        # Формируем URL для запроса к API. Параметр units=metric означает, что температура будет в градусах Цельсия.
        url = f"http://api.openweathermap.org/data/2.5/weather?q={city_name}&appid={WEATHER_API_KEY}&units=metric&lang=ru"

        try:
            # Создаем асинхронную сессию и выполняем запрос
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as response:
                    data = await response.json()

                    # Проверяем код ответа API
                    if response.status != 200:
                        error_message = data.get('message', 'Неизвестная ошибка')
                        return f"Ошибка при запросе погоды: {error_message.capitalize()}."

                    # Извлекаем нужные данные из JSON-ответа
                    city = data['name']
                    country = data['sys']['country']
                    temp = round(data['main']['temp'])  # Округляем температуру
                    feels_like = round(data['main']['feels_like'])
                    humidity = data['main']['humidity']
                    weather_description = data['weather'][0]['description'].capitalize()

                    # Формируем удобочитаемый ответ
                    weather_report = (
                        f"🌍 Погода в {city}, {country}:\n"
                        f"🌡️ Температура: {temp}°C (ощущается как {feels_like}°C)\n"
                        f"💧 Влажность: {humidity}%\n"
                        f"☁️  Описание: {weather_description}"
                    )

                    return weather_report

        except aiohttp.ClientConnectorError:
            return "❌ Ошибка соединения. Не удалось связаться с сервером погоды."
        except Exception as e:
            return f"⚠️ Произошла непредвиденная ошибка: {str(e)}"

async def main():
        await dp.start_polling(bot)

if __name__ == "__main__":
        asyncio.run(main())


