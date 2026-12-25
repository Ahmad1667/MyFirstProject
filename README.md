# MyFirstProject API

API محلي لإدارة المستخدمين باستخدام FastAPI وSQLite.

## التشغيل على الجهاز
من Ubuntu/WSL، داخل مجلد المشروع:

```bash
cd ~/Projects/MyFirstProject
docker compose up -d --build
```

واجهة API: http://127.0.0.1:8000/docs
فحص الصحة: http://127.0.0.1:8000/health
الخدمة محلية فقط، وقاعدة البيانات المستخدمة هي data/users.db خارج الحاوية.

لإيقاف الحاوية: `docker compose down`؛ يبقى مجلد data على الجهاز.

## الاختبارات
```bash
cd ~/Projects/MyFirstProject
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
pytest -q
```

