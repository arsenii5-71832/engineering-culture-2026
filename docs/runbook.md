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
{"status":"ok","version":"0.1.1"}
```

Перевірка через утиліту healthcheck (код виходу `0` при HTTP `200`, інакше `1`):

```bash
python3 tools/healthcheck.py http://127.0.0.1:8000
```

Перегляд лічильників метрик у пам'яті процесу:

```bash
curl http://127.0.0.1:8000/metrics
```

## Де логи

Сервіс пише структуровані JSON-логи у `stdout` / `stderr` процесу. Для запущеного контейнера:

```bash
docker logs -f <container_id_or_name>
```

Фільтрація помилок `404` / `500` у JSON-логах:

```bash
grep '"status": 404' service2.log | head -n 5
grep '"level": "error"' service2.log | jq .
```

## Як відкотити реліз

Повна інструкція та результати репетиції відкату описані в [rollback.md](rollback.md). Щоб швидко повернутися на попередню стабільну версію `v0.1.0`:

```bash
docker stop <current_container>
docker run -d --rm --name rollback-check -p 8000:8000 ghcr.io/arsenii5-71832/engineering-culture-2026:v0.1.0
curl http://127.0.0.1:8000/health
```

## Сервіс віддає 500

1. Порахувати кількість відповідей `500` у логах:

```bash
grep -c '"status": 500' incident.log
```

2. Подивитися першу помилку та клас винятку:

```bash
grep '"status": 500' incident.log | head -n 1
```

3. Якщо помилка пов'язана з новим релізом або зміною — відкотитися на попередній стабільний образ:

```bash
docker stop <current_container>
docker run -d --rm --name rollback-check -p 8000:8000 ghcr.io/arsenii5-71832/engineering-culture-2026:v0.1.0
```
