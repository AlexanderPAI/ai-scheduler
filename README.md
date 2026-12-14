# AI Scheduler

Личный AI-планировщик для управления задачами, расписанием, заметками и финансами через диалог.

**Статус проекта — 0.1.0, начальный этап разработки.** Подготовлены модели конфигурации для OpenRouter и PostgreSQL, Dockerfile и Docker Compose. При запуске приложение выводит `Starting scheduler` и завершает работу. Оно пока не загружает конфигурацию автоматически, не подключается к базе и не отправляет запросы в LLM.

## Что запланировано

- Ведение задач с приоритетами и сроками.
- Составление и пересмотр плана дня с учётом занятых интервалов внутреннего календаря.
- Обзор календаря за выбранный период с подсчётом событий и их общей продолжительности.
- Сохранение заметок через диалог.
- Ручной учёт доходов, расходов и накоплений, анализ расходов по категориям и прогресса по целям накоплений.

Подробнее о проекте — в [концепции](docs/base_concept.md), [рабочем варианте архитектуры MVP](docs/arch_v2.md) и [первом наброске архитектуры](docs/arch.md).

## Быстрый запуск

Выполняйте команды из корня репозитория. Для локального запуска нужны Python 3.15 и [uv](https://docs.astral.sh/uv/). Для запуска в контейнерах достаточно Docker с Compose.

### 1. Настройте окружение

Создайте `.env` в корне проекта. Замените пароль на собственный. Для проверки запуска можно оставить `API_KEY` пустым.

```dotenv
API_KEY=
POSTGRES_HOST=127.0.0.1
POSTGRES_PORT=5432
POSTGRES_DB=scheduler
POSTGRES_USER=scheduler
POSTGRES_PASSWORD=replace_me
```

Создайте `src/ai_scheduler/config/config.yaml`. Оба файла исключены из Git.

```yaml
providers:
  - provider_name: openrouter
    max_tokens: 4096
    stream: false
```

Для OpenRouter также можно указать `base_url` и `temperature`. Каждый элемент `providers` содержит параметры одного провайдера на одном уровне с `provider_name`.

### 2. Запустите приложение

**Локально**

```bash
uv sync --frozen
uv run python -m src.ai_scheduler.app
```

Чтобы отдельно запустить PostgreSQL для локальной разработки, выполните `docker compose up -d postgres`. База доступна на `127.0.0.1` по порту из `POSTGRES_PORT`.

**В Docker вместе с PostgreSQL**

```bash
docker compose up --build -d
docker compose logs ai_scheduler
docker compose ps -a
```

Compose ждёт готовности PostgreSQL перед запуском приложения. Для текущей версии ожидаемые состояния — `Exited (0)` для `ai_scheduler` и `healthy` для `postgres`. Внутри сети Compose приложение использует адрес `postgres:5432`. После изменения YAML пересоберите образ той же командой запуска.

Для остановки выполните `docker compose down`. Данные PostgreSQL 17 сохраняются в томе `postgres_data`. Изменение пароля в `.env` не меняет пароль пользователя в уже созданной базе.

## Проверка конфигурации

Модуль [config.py](src/ai_scheduler/config/config.py) загружает настройки при импорте. Чтобы отдельно проверить оба файла и сборку URL без вывода секретов, выполните после `uv sync`:

```bash
uv run python -c 'from src.ai_scheduler.config.config import app, env; print([p.provider_name for p in app.providers], env.postgres_url.scheme)'
```

Для примера выше команда выведет `['openrouter'] postgresql`. Она проверяет формат настроек без подключения к внешним сервисам.

| Поле | Источник |
| --- | --- |
| `app.providers` | Список провайдеров из `config.yaml` |
| `env.api_key` | Переменная `API_KEY` |
| `env.postgres` | Параметры подключения из переменных `POSTGRES_*` |
| `env.postgres_url` | Значение `DATABASE_URL`, если задано, иначе URL из `env.postgres` |

При запуске через Compose переменные `POSTGRES_DB`, `POSTGRES_USER` и `POSTGRES_PASSWORD` нужны контейнеру базы даже при заданном `DATABASE_URL`.

## Лицензия

[MIT](LICENSE)
