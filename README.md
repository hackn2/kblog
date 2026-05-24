# ⚡ KBlog — Korporativ Blog Platformasi

**Django 4.2 · Google SSO · Yandex Maps · Telegram Bot · Pro Admin Panel**

---

## 🚀 Ishga tushirish (qadamma-qadam)

### 1. Virtual muhit yarating
```bash
python -m venv venv

# Windows:
venv\Scripts\activate

# Mac / Linux:
source venv/bin/activate
```

### 2. Kutubxonalarni o'rnating
```bash
pip install -r requirements.txt
```

### 3. .env faylini yarating
```bash
copy .env.example .env      # Windows
cp .env.example .env        # Mac/Linux
```
Keyin `.env` faylni oching va qiymatlarni to'ldiring (quyida ko'rsatilgan).

### 4. Ma'lumotlar bazasini yarating
```bash
python manage.py migrate
```

### 5. Superuser yarating
```bash
python manage.py createsuperuser
```

### 6. Serverni ishga tushiring
```bash
python manage.py runserver
```

Sayt: **http://127.0.0.1:8000**
Admin panel: **http://127.0.0.1:8000/panel/**
Django admin: **http://127.0.0.1:8000/django-admin/**

---

## 🔑 .env to'ldirish

```env
SECRET_KEY=django-insecure-change-this-key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

GOOGLE_CLIENT_ID=your-client-id.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=your-client-secret

TELEGRAM_BOT_TOKEN=1234567890:AAGxxxxxxxxxx
TELEGRAM_CHAT_ID=-1001234567890

YANDEX_MAPS_API_KEY=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx

SITE_URL=http://127.0.0.1:8000
```

---

## 🔐 Google SSO sozlash

1. [console.cloud.google.com](https://console.cloud.google.com) → yangi loyiha
2. **APIs & Services → OAuth consent screen** → External
3. **Credentials → Create → OAuth 2.0 Client ID → Web application**
4. Authorized redirect URIs:
   ```
   http://127.0.0.1:8000/accounts/google/login/callback/
   ```
5. Client ID va Secret ni `.env` ga yozing
6. `python manage.py runserver` dan keyin **http://127.0.0.1:8000/django-admin/** ga kiring:
   - **Sites** → `example.com` ni `127.0.0.1:8000` ga o'zgartiring
   - **Social applications → Add** → Provider: Google → Client id va Secret key → Chosen sites ga qo'shing → Save

---

## 🤖 Telegram Bot sozlash

1. [@BotFather](https://t.me/BotFather) → `/newbot` → token oling
2. Token ni `.env` ga yozing: `TELEGRAM_BOT_TOKEN=...`
3. Chat ID olish:
   - Botga `/start` yuboring
   - Brauzerda: `https://api.telegram.org/bot<TOKEN>/getUpdates`
   - JSON dan `"chat":{"id":...}` ni toping
4. `TELEGRAM_CHAT_ID=...` ga yozing (guruh uchun manfiy raqam)

**Bot buyruqlari:**
- `/start` — Xush kelibsiz
- `/postlar` — So'nggi 5 post (muallif + lavozim)
- `/xodimlar` — Xodimlar ro'yxati
- `/statistika` — Sayt statistikasi

---

## 🗺️ Yandex Maps sozlash

1. [developer.tech.yandex.ru](https://developer.tech.yandex.ru) → Get key → JavaScript API
2. Key ni `.env` ga yozing: `YANDEX_MAPS_API_KEY=...`
3. `blog/templates/blog/employees.html` da `YOUR_YANDEX_KEY` ni o'zingizning key bilan almashtiring

---

## 📁 Loyiha tuzilmasi

```
kblog/
├── manage.py
├── requirements.txt
├── .env.example
├── kblog/
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── context_processors.py
├── blog/
│   ├── models.py          ← Post, Category, Employee, Position, Comment
│   ├── views.py           ← Barcha viewlar + Telegram webhook
│   ├── urls.py
│   ├── forms.py
│   ├── admin.py
│   ├── templatetags/
│   │   └── blog_tags.py   ← author_position, author_avatar filtrlar
│   ├── migrations/
│   └── templates/blog/
│       ├── home.html
│       ├── post_detail.html
│       ├── category.html
│       ├── search.html
│       └── employees.html  ← Yandex Maps bilan
├── templates/
│   ├── base.html
│   ├── registration/
│   │   ├── login.html      ← Google SSO tugmasi
│   │   └── register.html
│   └── admin_panel/
│       ├── base.html       ← Sidebar layout
│       ├── dashboard.html  ← Statistika + grafiklar
│       ├── posts.html
│       ├── post_form.html
│       ├── employees.html
│       ├── employee_form.html
│       ├── categories.html
│       └── delete_confirm.html
└── static/
    └── css/
        ├── style.css       ← Asosiy (dark gold theme)
        └── admin.css       ← Admin panel
```
