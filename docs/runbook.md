# Runbook

## Як запустити

Запуск опублікованого контейнера версії `v0.1.0`:

```bash
docker run --rm -p 8000:8000 ghcr.io/arsenii5-71832/engineering-culture-2026:v0.1.0
```

## Як перевірити, що сервіс живий

```bash
curl http://127.0.0.1:8000/health
```

Очікувана відповідь:

```json
{"status":"ok","version":"0.1.0"}
```

## Де логи

Сервіс пише логи у `stdout` / `stderr` процесу. Для запущеного контейнера:

```bash
docker logs -f <container_id_or_name>
```

## Як відкотити реліз

Повна інструкція та результати репетиції відкату описані в [rollback.md](rollback.md). Щоб швидко повернутися на попередню стабільну версію `v0.1.0`:

```bash
docker stop <current_container>
docker run -d --rm --name rollback-check -p 8000:8000 ghcr.io/arsenii5-71832/engineering-culture-2026:v0.1.0
curl http://127.0.0.1:8000/health
```
