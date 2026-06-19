.PHONY: up down logs seed reseed restart ps build pack packs provider clean

# Bring up the whole stack (postgres + chromadb + backend + frontend).
up:
	docker compose up --build

# Bring up in the background.
upd:
	docker compose up --build -d

down:
	docker compose down

# Wipe volumes too (fresh demo).
clean:
	docker compose down -v

logs:
	docker compose logs -f --tail=100

ps:
	docker compose ps

build:
	docker compose build

# Re-run the Python seeder (reads ACTIVE_PACK).
seed:
	docker compose run --rm backend python -m scripts.seed

# Fresh data for the current pack: wipe DB volume, restart, reseed on boot.
reseed: clean upd

restart:
	docker compose restart backend frontend

# Inspect the active theme / provider via the API.
pack:
	curl -s localhost:8000/meta/pack | python3 -m json.tool

packs:
	curl -s localhost:8000/meta/packs | python3 -m json.tool

provider:
	curl -s localhost:8000/meta/provider | python3 -m json.tool
