# 🎬 MOVIES - Django Backend for Movie Streaming App

نظام متكامل لإدارة تطبيق أفلام باستخدام Django، يدعم المستخدمين والضيوف، ويوفر ميزات متقدمة مثل التفعيل العائلي، التقييم، التعليقات، والمزيد.

---

## 🚀 الميزات الأساسية

- ✅ تسجيل دخول وتسجيل جديد للمستخدمين باستخدام JWT Authentication
- 👥 دعم للمستخدمين المسجلين والضيوف
- 🧒 وضع الطفل: فلترة المحتوى حسب الفئة العمرية
- 👨‍👩‍👧‍👦 المشاهدة الجماعية: تفعيل جلسات مشاهدة مشتركة
- ⭐️ تقييم الأفلام وإضافة التعليقات
- 📊 إحصائيات ومتابعة النشاط
- 🖼️ رفع صور الملفات الشخصية
- 📂 إدارة ملفات الوسائط والملفات الثابتة

---

## 🛠️ التقنيات المستخدمة

| التقنية | الوصف |
|--------|-------|
| Django | إطار العمل الأساسي للباك-إند |
| Django REST Framework | لبناء واجهات API |
| JWT (JSON Web Tokens) | للمصادقة الآمنة |
| SQLite | قاعدة البيانات الافتراضية |
| JavaScript / CSS | للواجهات التفاعلية |
| GitHub | لإدارة النسخ والتعاون |

---

## 📦 التثبيت والتشغيل

```bash
# استنساخ المشروع
git clone https://github.com/ayahjeziahoms/MOVIES.git
cd MOVIES

# إنشاء بيئة افتراضية
python -m venv myenv
source myenv/bin/activate  # أو myenv\Scripts\activate على Windows

# تثبيت المتطلبات
pip install -r requirements.txt

# تشغيل السيرفر
python manage.py runserver
