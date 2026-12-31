# Smart Agro Farm — সর্বশেষ আপডেট

এই আপডেটে বর্তমান প্রজেক্টের আগের ফিচারগুলো রেখে নিচের পরিবর্তন করা হয়েছে।

## ১. ৩০ দিনের Automatic Login
- Register এবং Login সফল হলে ৩০ দিনের persistent cookie তৈরি হয়।
- Cookie HTTP-only এবং SameSite=Lax।
- APP_ENV=production হলে cookie Secure হবে (HTTPS প্রয়োজন)।
- বৈধ session থাকা অবস্থায় `/auth/login` খুললে সরাসরি `/dashboard`-এ পাঠায়।
- JWT-এর মেয়াদ ও browser cookie-এর মেয়াদ—দুটিই ৩০ দিন।

## ২. Logout
- Logout route cookie-টি delete করে।
- Account Delete হলে owner-এর user record মুছে যায়; তাই পুরোনো JWT থাকলেও পরবর্তী request-এ user আর authenticate হবে না।

## ৩. Active Navigation
- বর্তমান URL-এর section অনুযায়ী উপরের navigation link-এ `active` class এবং `aria-current=page` যুক্ত হয়।
- CSS-এ active link-এর আলাদা background ও text colour দেওয়া হয়েছে।

## ৪. Account deletion
- আগের confirmation + password check বজায় আছে।
- Farm-এর সঙ্গে যুক্ত staff login account-গুলোও মুছে ফেলার ব্যবস্থা রাখা হয়েছে।
- Farm-এর অন্যান্য record আগের deletion flow অনুযায়ী সরানো হয়।

## Render-এ প্রয়োজনীয় Environment Variable
Render → Web Service → Environment-এ:
- `APP_ENV` = `production`
- `SECRET_KEY` = নতুন random secret
- `DATABASE_URL` = বর্তমান Supabase connection string

`SECRET_KEY` বা `DATABASE_URL` GitHub-এ commit করবেন না। ZIP-এ নিরাপত্তার জন্য `.env`, `.env.docker`, `.git`, `.venv` এবং database backup রাখা হয়নি। নিজের local `.env` ফাইল আলাদা করে রেখে দিন।

## যাচাই
- Python source syntax compilation: successful
- Jinja HTML template parsing: successful
- Live Supabase/Render integration test এই পরিবেশে করা হয়নি।
