## Запуск проекта

Из корня проекта:

```bash
docker compose up --build
````

## Миграции

Миграции применяются автоматически при запуске backend.

Вручную:

```bash
docker compose exec backend python manage.py migrate
```

## Суперпользователь

```bash
docker compose exec backend python manage.py createsuperuser
```

## Права доступа

* Неавторизованный пользователь: только чтение
* Авторизованный пользователь: создание постов/комментариев, лайки
* Автор объекта: может редактировать и удалять только свои посты и комментарии
* Суперпользователь: доступ в Django admin

## Тесты

Запуск тестов приложения:

```bash
docker compose exec backend python manage.py test posts
```