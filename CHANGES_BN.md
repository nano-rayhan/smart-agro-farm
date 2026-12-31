# Smart Agro Farm – নতুন পরিবর্তন

## ১) Account স্থায়ীভাবে Delete
- Header-এর `Account Settings` থেকে Delete Account পেজে যাওয়া যাবে।
- Owner-কে বর্তমান password দিতে হবে এবং `DELETE` লিখতে হবে।
- Owner-এর Farm এবং ওই Farm-এর cattle, milk, sales, income, expenses, medical, vaccination, feed, staff, salary ও weight history মুছে যাবে।
- Cattle photo ফাইলও local `app/uploads/cattle` ফোল্ডার থেকে সরানোর চেষ্টা করা হবে।
- অন্য Owner-এর ডেটা delete query-তে অন্তর্ভুক্ত হয় না।

## ২) Cattle Type
- Gender-এর পরিবর্তে `cattle_type` ব্যবহার করা হয়েছে।
- অপশন: `ষাঁড়`, `গাভী`, `বলদ`।
- Milk production form-এর cattle selection এখন শুধু `গাভী` দেখায়।

## ৩) Database migration – অবশ্যই আগে করতে হবে
এই সংস্করণের কোড deploy/run করার আগে বিদ্যমান PostgreSQL database-এ
`migrations/manual_cattle_type_migration.sql` একবার চালাতে হবে।

Supabase:
1. Supabase Dashboard → SQL Editor → New query.
2. SQL ফাইলের সম্পূর্ণ content paste করে Run.
3. তারপর নতুন কোড GitHub-এ push করে Render deploy করো.

Local PostgreSQL:
- pgAdmin → Query Tool দিয়ে একই SQL চালানো যায়.

Migration-এর আগে database backup রাখবে. SQL script পুরোনো `gender` column-কে `cattle_type`-এ rename করে:
- `male` → `ষাঁড়`
- `female` → `গাভী`

আগের `male` রেকর্ডের মধ্যে যদি কোনো বলদ থাকে, migration শেষে সেগুলো Edit করে `বলদ` নির্বাচন করতে হবে। পুরোনো gender data দিয়ে ষাঁড় ও বলদ আলাদা করে বোঝা সম্ভব নয়।

## ৪) গুরুত্বপূর্ণ নিরাপত্তা
- `.env`, `.git`, `.venv` এই ZIP-এ রাখা হয়নি।
- `.env.example`-এ কোনো বাস্তব credential নেই।
- ZIP-এ থাকা আগের `.env.example`-এ বাস্তব Supabase connection credential ছিল। Supabase database password rotate করে Render-এর `DATABASE_URL` update করতে হবে। `SECRET_KEY`-ও নতুন করে তৈরি করে Render-এ update করো।
- Public GitHub repository-তে credential আগে commit হয়ে থাকলে শুধু file delete করলেই Git history থেকে মুছে যায় না; credentials rotate করাই জরুরি।

## ৫) Validation
Python source files syntax compile check করা হয়েছে। এই environment-এ project dependencies/database credentials নেই, তাই live PostgreSQL/Render integration test করা হয়নি।
