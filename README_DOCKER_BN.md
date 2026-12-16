# Smart Agro Farm — Docker Setup (বাংলা)

এই সেটআপে FastAPI ও PostgreSQL Docker Compose দিয়ে চালানো যাবে। PostgreSQL data `postgres_data` volume-এ এবং cattle photo/upload `uploads_data` volume-এ থাকবে।

## ১. প্রয়োজনীয় সফটওয়্যার
- Docker Desktop (Windows হলে WSL 2 backend চালু রাখুন)
- Docker Desktop চালু থাকতে হবে

## ২. Environment file তৈরি
Project root-এ PowerShell খুলে:

```powershell
Copy-Item .env.docker.example .env.docker
notepad .env.docker
```

`SECRET_KEY` ও `POSTGRES_PASSWORD`-এ নিজের শক্তিশালী secret/password দিন। Password-এ আপাতত URL special character (`@`, `:`, `/`, `#`) এড়িয়ে চলুন। `.env.docker` কারও সঙ্গে share করবেন না।

## ৩. Container চালু

```powershell
docker compose --env-file .env.docker up --build -d
```

Status:

```powershell
docker compose --env-file .env.docker ps
```

Log:

```powershell
docker compose --env-file .env.docker logs -f web
```

Browser:
- App: http://localhost:8000
- Health: http://localhost:8000/health
- API docs: http://localhost:8000/docs

## ৪. গুরুত্বপূর্ণ: আগের PostgreSQL database/data

Compose প্রথমবার চালালে নতুন, খালি PostgreSQL database তৈরি হয়। আগের Windows PostgreSQL database-এর user/farm/cattle ও অন্যান্য records এতে নিজে থেকে আসবে না। বর্তমান project ZIP-এ migration version script নেই, তাই fresh database-এ `alembic upgrade head` চালিয়ে schema তৈরি হবে—এমন নিশ্চয়তা নেই।

আগের database ব্যবহার করতে হলে আগে Windows-এর PostgreSQL থেকে backup নিন (pgAdmin → database-এ right-click → Backup; Format: Plain), তারপর নতুন Docker database-এ restore করুন (pgAdmin → Docker database-এ right-click → Restore নয়; Plain SQL হলে Query Tool দিয়ে SQL file খুলে execute করুন)। বিকল্পভাবে `pg_dump`/`psql` ব্যবহার করতে পারেন।

Docker PostgreSQL host port `5433`-এ প্রকাশ করা হয়েছে, যাতে আপনার Windows PostgreSQL-এর `5432` port-এর সঙ্গে সংঘর্ষ না হয়। pgAdmin থেকে Docker database connect করতে:
- Host: `localhost`
- Port: `5433`
- Database: `.env.docker`-এর `POSTGRES_DB`
- Username/Password: `.env.docker`-এর `POSTGRES_USER` / `POSTGRES_PASSWORD`

**আগের database backup না নিয়ে volume মুছবেন না।** `docker compose down -v` দিলে Docker database volume-এর data মুছে যাবে। সাধারণ বন্ধ করার জন্য `docker compose down` ব্যবহার করুন।

## ৫. দরকারি Commands

```powershell
# Stop containers (data থাকবে)
docker compose --env-file .env.docker down

# আবার চালু
docker compose --env-file .env.docker up -d

# Web container-এর shell
docker compose --env-file .env.docker exec web sh

# Database logs
docker compose --env-file .env.docker logs -f db
```

## ৬. Troubleshooting
- Docker daemon error: Docker Desktop চালু করুন।
- Port 8000 busy: অন্য app বন্ধ করুন বা compose-এর `8000:8000` mapping পরিবর্তন করুন।
- Database connection error: `docker compose ps` এবং `docker compose logs db web` দেখুন।
- Login page আসে কিন্তু পুরনো data নেই: আগের PostgreSQL database backup/restore করা হয়নি।
