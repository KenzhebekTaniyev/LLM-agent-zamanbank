🏦 Zaman Bank — AI-помощник для умных финансов

Интеллектуальная банковская система на базе FastAPI, PostgreSQL, Elasticsearch, LLM и React.
Сервис объединяет аналитику, безопасность и персональные рекомендации на основе AI.

🚀 Запуск проекта
```bash
docker compose up -d --build
```
2️⃣ Создание индекса знаний в Elasticsearch
```bash
python3 create_knowledge_index.py
```
3️⃣ Открытие API-документации
```bash
http://zaman_backend:8000/docs
```
🧩 Активные сервисы

Сервис	Назначение	Порт
 - 🧠 zaman_llm	LLM-сервис: логика общения и reasoning	8090
 - ⚙️ zaman_backend	Основной API (FastAPI + маршрутизация)	8000
 - 💬 zaman_gradio	Веб-чат для пользователей	7860
 - 🗄️ zaman_postgres	База данных PostgreSQL с pgvector	5432
 - 🔎 zaman_elasticsearch	Хранилище поиска и эмбеддингов	9200
 - 📊 zaman_kibana	Интерфейс для мониторинга Elasticsearch	5601
 - 🧠 Архитектура системы

🔧 Основные компоненты
 - LLM Agent — ядро принятия решений и вызова инструментов
 - User Knowledge Memory — хранение и обновление привычек клиента
 - Collective Intelligence Memory — агрегирование анонимных инсайтов
 - Core Banking Knowledge — проверенные банковские данные и правила
 - Elasticsearch — объединённый поиск (bm25 + эмбеддинги)
![Alt text](README/architectura.png)

🗃️ База данных
 - PostgreSQL — надёжное хранилище данных
 - pgvector — семантический поиск и векторные эмбеддинги
 - Redis — кэширование и быстрый доступ к чату
![Alt text](README/database.png)

🧩 Память LLM
 - Краткосрочная память — последние сообщения и контекст
 - Долгосрочная память — поиск по RAG, данным клиента и БД
 - Checkpoints / Store — сохранение состояния для непрерывного диалога
![Alt text](README/LLM_memory.png)

👤 Знания пользователя
 - Отслеживает цели, привычки и действия
 - Обучается на истории чатов
 - Персонализирует рекомендации
![Alt text](README/user_knowledge.png)

🛡️ Безопасность
✅ Безопасная авторизация
✅ Шифрование данных
✅ Анонимизация пользователей
✅ Ограничение доступа LLM к базе данных

📖 Лицензия
Проект распространяется под лицензией MIT © Zaman AI Team