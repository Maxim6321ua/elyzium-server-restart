# Перезапуск сервера — Elyzium

[English](README.md) · **Українська**

Перезапуск за розкладом кожні N годин із попередженнями в чат.

## Можливості
- Перезапуск за розкладом кожні N годин із попередженнями в чат.

## Встановлення
1. Відкрийте **Releases** праворуч і завантажте **`endstone_server_restart-1.0.0-py3-none-any.whl`** з останнього релізу.
2. Скопіюйте файл `.whl` у папку `plugins/` вашого сервера [Endstone](https://github.com/EndstoneMC/endstone).
3. Перезапустіть сервер. У консолі має з’явитися `Enabling server_restart`.

**Вимоги:** Endstone 0.11 або новіший, Bedrock Dedicated Server 1.26.60+, Python 3.10+.

### Інші плагіни Elyzium
- Інші плагіни не потрібні.

## Команди
| Команда | Що робить | Використання |
|---|---|---|
| `/restart` | Коли буде наступний перезапуск сервера | `/restart` |

## Дозволи
| Дозвіл | Що дає | За замовчуванням |
|---|---|---|
| `restart.info` | Дізнатися, через скільки перезапуск | усі |

Дозволи видаються будь-яким плагіном дозволів (на Elyzium — [elyzium-ranks](https://github.com/Maxim6321ua/elyzium-ranks), `/rank`).

## Налаштування
Стандартний конфіг — `src/endstone_server_restart/config.toml`; під час першого запуску він копіюється в `plugins/server_restart/config.toml` у папці сервера (правити там, потім перезапуск). Розділи/опції верхнього рівня: `interval_hours`, `warnings_seconds`, `messages`.

## Мови
Усі тексти — ключі `ely.*`: гравець з українською мовою гри бачить українську, решта — англійську. Серверні тексти беруться з `lang.json`, вшитого у wheel. Форми й перекладні повідомлення чату перекладає клієнт, тож встановіть пак ресурсів **Elyzium Texts** з [elyzium-i18n](https://github.com/Maxim6321ua/elyzium-i18n) (без нього гравці бачитимуть сирі ключі на кшталт `ely.arena.title`).

## Збірка з вихідників
```bash
pip install build
python -m build --wheel   # wheel з’явиться в dist/
```

---
Приватний репозиторій Timoxa Craft Studio (TCS). Частина набору плагінів Elyzium Network.
