# ✈️ Airline Reservation System

**Live demo:** [https://nightmareoff077.pythonanywhere.com/](https://nightmareoff077.pythonanywhere.com/)

## О проекте
Веб-приложение для поиска и бронирования авиабилетов. Пользователи могут искать рейсы, бронировать места, просматривать свои бронирования.

## Стек технологий
- Python 3.x
- Django
- SQLite
- HTML/CSS

## Основные возможности
- Поиск рейсов по направлениям и датам
- Регистрация и авторизация пользователей
- Бронирование билетов
- Личный кабинет с историей бронирований
- Админ-панель для управления рейсами

## Запуск проекта локально

```bash
# Клонировать репозиторий
git clone https://github.com/abeke09340/airline_project.git
cd airline_project

# Создать виртуальное окружение
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Установить зависимости
pip install -r requirements.txt

# Применить миграции
python manage.py migrate

# Создать суперпользователя
python manage.py createsuperuser

# Запустить сервер
python manage.py runserver
