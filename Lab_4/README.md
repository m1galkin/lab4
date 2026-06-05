# 🎲 Board Games API (Lab #4)

Финальная итерация системы управления коллекцией настольных игр. Основной упор сделан на автоматизированное документирование по стандарту OpenAPI, продвинутую конфигурацию сред и интеграцию механизмов безопасности (включая OAuth 2.0) непосредственно в Swagger UI.

## 🛠 Технологический стек

**Backend:** Python 3.12 + FastAPI.

**Docs:** OpenAPI + Swagger UI.

**Security:** JWT, Bcrypt, HttpOnly Cookies, Yandex OAuth 2.0.

**Database:** PostgreSQL + SQLAlchemy.

**DevOps:** Docker + Docker Compose.

## ⚙️ Конфигурация среды (.env)

| Переменная | Описание | Значение для теста |
| :--- | :--- | :--- |
| `ENVIRONMENT` | Режим работы приложения | `development` / `production` |
| `YANDEX_CLIENT_ID` | ID приложения в Яндекс ID | `ваш_client_id` |
| `SECRET_KEY` | Секретный ключ для подписи | `your_super_secret_key` |

## 🚀 Запуск и проверка

**1. Сборка и старт:**

```bash
docker-compose up -d --build

2. Автоматическое создание таблиц:

В данной версии таблицы (users, boardgames и др.) создаются автоматически при старте приложения благодаря миграциям или Base.metadata.create_all в main.py.

3. Доступ к документации:

Swagger UI: http://localhost:4200/api/docs

OpenAPI JSON: http://localhost:4200/openapi.json

🔒 Тестирование авторизации в Swagger
Для проверки защищенных эндпоинтов (управление играми) выполните шаги:

Перейдите в секцию Auth -> POST /auth/login.

После успешного выполнения браузер получит HttpOnly Cookie.

Используйте кнопку Authorize (иконка замка) в верхней части страницы для визуального подтверждения.

Теперь все запросы к Board Games будут проходить успешно, так как браузер будет автоматически прикреплять вашу куку к защищенным запросам.

📊 Примеры данных (Board Games)
Пример регистрации типичной настольной игры в вашей коллекции:

JSON
{
  "title": "Мрачная Гавань (Gloomhaven)",
  "description": "Кооперативная игра в жанре dungeon crawler",
  "min_players": 1,
  "max_players": 4,
  "playtime_minutes": 120
}
🛡 Безопасность и архитектура
Tags Grouping: Эндпоинты разделены на логические группы: Auth и Board Games.

Automatic Ownership: При создании игры owner_id извлекается из JWT-токена в куках. Пользователь физически не может создать запись для другого человека.

Status Codes: Документированы все коды ответов: 201 (Created), 401 (Unauthorized), 403 (Forbidden), 404 (Not Found), 422 (Validation Error).

OAuth 2.0 Flow: Детально описан процесс Authorization Code Grant для эндпоинтов Яндекса (включая защиту от CSRF через параметр state).

📋 Полезные команды
Логи приложения: docker-compose logs -f boardgames_api

Остановка системы: docker-compose down

Проверка таблиц в БД: docker-compose exec boardgames_postgres psql -U postgres -d boardgames_db -c "\dt"