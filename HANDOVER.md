# AITU Gaming Hub — Runbook передачи и эксплуатации

**Сервер:** `34.62.219.81` (4 GB RAM)  
**Каталог проекта:** `~/projects/aitu-gaming-hub`  
**Стек:** FastAPI + Aiogram 3 (`--workers 1`), PostgreSQL 16, Redis 7, Caddy 2, Vue 3 SPA (собирается в GitHub Actions и публикуется в `ghcr.io`).

---

## 1. Перезапуск и обновление контейнеров

```bash
cd ~/projects/aitu-gaming-hub

# Проверить статус и логи
docker compose ps
docker compose logs -f --tail=100 app

# Перезапустить сервисы (без пересборки на VPS)
docker compose restart app

# Подтянуть свежий образ из GHCR и применить изменения
docker compose pull app
docker compose up -d --remove-orphans
docker image prune -f
```

> **Важно:** Сборка Vue/Docker выполняется в GitHub Actions при push в `main`. Не запускайте `docker compose build` на VPS (4 GB RAM).

---

## 2. Бэкап и восстановление PostgreSQL

```bash
cd ~/projects/aitu-gaming-hub

# Создать бэкап
mkdir -p ~/backups
docker compose exec -T postgres pg_dump -U "${POSTGRES_USER:-postgres}" "${POSTGRES_DB:-aitu_gaming_hub}" \
  | gzip > ~/backups/aitu_hub_$(date +%F_%H%M).sql.gz

# Восстановить из бэкапа
gunzip -c ~/backups/aitu_hub_YYYY-MM-DD_HHMM.sql.gz \
  | docker compose exec -T postgres psql -U "${POSTGRES_USER:-postgres}" -d "${POSTGRES_DB:-aitu_gaming_hub}"
```

---

## 3. Смена `BOT_TOKEN` и `HEAD_ADMIN`

1. **Смена токена бота (`BOT_TOKEN`):**
   - Получите новый токен у `@BotFather`.
   - Обновите `BOT_TOKEN=...` и при необходимости `BOT_USERNAME=...` в `~/projects/aitu-gaming-hub/.env`.
   - Перезапустите приложение:
     ```bash
     cd ~/projects/aitu-gaming-hub && docker compose up -d --force-recreate app
     ```
2. **Смена главного администратора (`HEAD_ADMIN`):**
   - Новый владелец должен один раз запустить бота командой `/start`.
   - Назначьте ему роль `head_admin` через скрипт или SQL:
     ```bash
     docker compose exec -T app python update_admin.py <NEW_TELEGRAM_ID>
     # или напрямую через PostgreSQL:
     docker compose exec -T postgres psql -U "${POSTGRES_USER:-postgres}" -d "${POSTGRES_DB:-aitu_gaming_hub}" \
       -c "UPDATE users SET role='head_admin', is_verified=true WHERE telegram_id=<NEW_TELEGRAM_ID>;"
     ```
   - При необходимости разжалуйте прежнего администратора в админ-панели или через SQL (`role='student'`).

---

## 4. Отвязка или смена домена при передаче клуба

1. В DNS нового домена укажите A-запись на IP нового сервера (или текущего VPS `34.62.219.81`).
2. В `Caddyfile` замените домен `aitu-gaming-hub.y-not-devs.com` на новый (и удалите старый блок редиректа `aitu-gaming.y-not-devs.com`).
3. В `.env` обновите `WEBAPP_URL=https://<новый-домен>` (и `WEBHOOK_URL`, если используется webhook).
4. Примените конфигурацию:
   ```bash
   cd ~/projects/aitu-gaming-hub
   docker compose up -d --force-recreate app caddy
   ```
5. В `@BotFather` → `Bot Settings` → `Menu Button` / `Domain` обновите URL на новый домен.

