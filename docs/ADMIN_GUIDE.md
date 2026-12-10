# Руководство администратора

## Требования
- PostgreSQL 14+ (без PostGIS), Python 3.11+, Ollama с `qwen2.5:7b`.
- Рекомендуется 16+ ГБ RAM, GPU ускоряет инференс; скорость зависит от конфигурации.

## Развёртывание
См. `README.md` в корне проекта. Создайте отдельного пользователя `gso_reader` с SELECT на `public.construction_objects`, задайте пароль через `.env`. **Не используйте суперпользователя PostgreSQL для FastAPI.**

## Конфигурация
`DATABASE_URL`, `OLLAMA_URL`, `OLLAMA_MODEL`, `CORS_ORIGINS`, `MAX_ROWS`, `MAX_TOKENS`, `MAX_HISTORY_MESSAGES` в `backend/.env`. Не коммитьте `.env` в Git. Секреты храните вне репозитория.

## Проверки
- `GET /api/health` — проверка доступности API и отображение настроенной модели.
- `ollama list` — модель установлена.
- `SELECT COUNT(*) FROM public.construction_objects;` — данные загружены.
- `POST /api/chat` через Swagger `/docs` — интеграция работает.

## Ошибки
- `geometry does not exist`: вы запустили старую схему; используйте `sql/schema.sql` из этого проекта.
- `relation construction_objects does not exist`: не выполнен schema.sql или выбрана другая БД.
- `permission denied`: проверьте GRANT SELECT для gso_reader.
- `502`: Ollama недоступен, модель не установлена или истёк таймаут.
- `422`: SQL отклонён валидатором либо PostgreSQL; переформулируйте вопрос, проверьте логи.
- CORS: добавьте origin сайта в CORS_ORIGINS; для HTTPS-сайта используйте HTTPS API.

## Промышленное развёртывание
Нужны TLS, аутентификация, rate limiting, мониторинг, резервные копии, политика обновления данных и журналирование без утечки конфиденциальных данных.
