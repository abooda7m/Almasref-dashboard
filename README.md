# 📊 لوحة تحكم المصرف - للإدارة والمحكمين

Dashboard تفاعلي باستخدام Streamlit لعرض التحليلات والإحصائيات.

##  التثبيت والتشغيل

###  تثبيت المكتبات

```bash
pip install -r requirements.txt
```

###  إعداد البيئة

أنشئ ملف `.env`:

```env
SUPABASE_URL=https://fdxulmwpwsxryxrvuian.supabase.co
SUPABASE_KEY=your-supabase-anon-key
```

### 3️⃣ التشغيل

```bash
streamlit run app.py
```

سيفتح المتصفح تلقائياً على: http://localhost:8501

---

##  الصفحات المتوفرة

###  نظرة عامة
- إحصائيات رئيسية
- توزيع المشاركات
- توزيع الفئات العمرية
- المشاركة في كل عدد

###  المتصدرين
- Top 10/20/50/100
- المراكز الثلاثة الأولى مميزة
- تحميل القائمة CSV

###  المتميزين
- المتميزون في كل عدد
- إحصائيات التميز
- قوائم تفصيلية

###  التحليلات
- توزيع النقاط
- متوسط النقاط لكل عدد
- العلاقة بين المشاركات والنقاط
- العلاقة بين العمر والنقاط

###  البيانات الكاملة
- جميع البيانات في جدول واحد
- فلترة وبحث متقدم
- تحميل CSV

---

##  الميزات

 واجهة عربية كاملة (RTL)  
 تحديث تلقائي كل 5 دقائق  
 رسوم بيانية تفاعلية  
 تحميل البيانات CSV  
 فلاتر وبحث متقدم  
 تصميم احترافي بألوان المصرف  

---

##  Deploy على Streamlit Cloud

###  ارفع على GitHub

```bash
git init
git add .
git commit -m "Admin Dashboard"
git push origin main
```

###  اذهب إلى Streamlit Cloud

https://streamlit.io/cloud

###  Deploy

- New app
- اختر Repository
- Main file: `app.py`
- أضف Secrets:
  ```
  SUPABASE_URL = "your-url"
  SUPABASE_KEY = "your-key"
  ```

###  Done!

سيكون متاح على: `https://your-app.streamlit.app`

---

##  البيانات

يتصل Dashboard مباشرة مع Supabase ويجلب:

- `users` → بيانات المستخدمين
- `leaderboard` → النقاط والمشاركات

---

##  الأمان

- لا تشارك ملف `.env`
- استخدم `anon key` وليس `service_role key`
- الـ Dashboard للقراءة فقط

---

##  المساعدة

### المشكلة: لا تظهر البيانات
**الحل:** تأكد من:
- ملف `.env` موجود
- الـ keys صحيحة
- الاتصال بالإنترنت

### المشكلة: خطأ في التثبيت
**الحل:**
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

---

##  ملاحظات

- البيانات تُحدّث تلقائياً كل 5 دقائق
- يمكن فرض التحديث من زر " تحديث البيانات"
- Dashboard للقراءة فقط (لا يعدل البيانات)

---

