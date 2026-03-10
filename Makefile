.PHONY: help run makemigrations migrate createsuperuser shell freeze docker-build docker-up docker-down logs ps

help:
	@echo "make run             - run django locally"
	@echo "make makemigrations  - create migrations"
	@echo "make migrate         - apply migrations"
	@echo "make createsuperuser - create admin user"
	@echo "make shell           - django shell"
	@echo "make freeze          - generate backend/requirements.txt"
	@echo "make docker-build    - build docker images"
	@echo "make docker-up       - start services"
	@echo "make docker-down     - stop services"
	@echo "make logs            - docker logs"
	@echo "make ps              - docker ps (compose)"

run:
	cd backend && python3 manage.py runserver

makemigrations:
	cd backend && python3 manage.py makemigrations

migrate:
	cd backend && python3 manage.py migrate

createsuperuser:
	cd backend && python3 manage.py createsuperuser

shell:
	cd backend && python3 manage.py shell

freeze:
	cd backend && python3 -m pip freeze > requirements.txt

docker-build:
	docker compose build

docker-up:
	docker compose up -d

docker-down:
	docker compose down

logs:
	docker compose logs -f

ps:
	docker compose ps
