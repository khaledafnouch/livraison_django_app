# تطبيق Livraison (Django + HTML/CSS/JS منفصل)

موقع ويب مبني بـ **Django** يدعم الأدوار الثلاثة:
1. **الحريف (Client):** تصفح المنتجات، إدارة السلة، تحديد نقطة GPS على Google Maps (مع إمكانية تحريك الدبوس أو استخدام الموقع الحالي)، إرسال الطلب، ومتابعة حالته.
2. **المزود (Vendor / Fournisseur):** إضافة منتجات جديدة وتحديد السعر والتوفر، واستقبال الطلبات وتحديث حالتها (`accepted` -> `preparing` -> `ready`).
3. **الموصّل (Livreur / Driver):** اختيار منطقة العمل (أو أكثر)، تفعيل حالة التوفر (`online`)، استعراض الطلبات الجاهزة في المنطقة المختارة، قبولها، فتح إحداثيات GPS مباشرة على Google Maps، وتحديث الحالة (`picked_up` -> `delivered`).

## فصل الملفات لسهولة التعديل
- **قوالب HTML (`templates/delivery_app/`):**
  - `base.html`: الهيكل العام والشريط العلوي والرسائل.
  - `home.html`: الصفحة الرئيسية التي توجه المستخدم أو تعرض نظرة عامة والمنتجات.
  - `client_portal.html`: واجهة الحريف والطلب وخريطة Google Maps.
  - `vendor_portal.html`: واجهة المزود لإدارة المنتجات والطلبات.
  - `driver_portal.html`: واجهة الـ livreur لاختيار المنطقة وإدارة طلبات المنطقة.
- **ملفات CSS (`static/css/`):**
  - `base.css`: الأنماط العامة، الألوان، الأزرار، البطاقات، والتجاوب مع الهاتف والحاسوب.
  - `client.css`: تنسيقات خاصة بقسم الحريف، السلة، وحاوية الخريطة.
  - `vendor.css`: تنسيقات خاصة بقسم المزود والنماذج وجدول/بطاقات الطلبات.
  - `driver.css`: تنسيقات خاصة بقسم الـ livreur واختيار المناطق وحالة التوفر.
- **ملفات JavaScript (`static/js/`):**
  - `main.js`: دوال مشتركة مثل قراءة CSRF token وعرض التنبيهات.
  - `client_map.js`: إدارة خريطة Google Maps، التقاط GPS، تحريك الدبوس، وحساب السلة وإرسال الطلب.
  - `vendor_dashboard.js`: إدارة إضافة المنتجات وتحديث الأسعار/التوفر وحالة الطلبات عبر AJAX/Fetch.
  - `driver_zones.js`: حفظ مناطق العمل وحالة الاتصال واستعراض طلبات المنطقة وتحديث حالتها.

## خطوات التشغيل السريعة
```bash
python -m venv venv
source venv/bin/activate  # على ويندوز: venv\Scripts\activate
pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py seed_demo_data
python manage.py runserver
```

ثم افتح المتصفح على `http://127.0.0.1:8000/` (ويمكنك إضافة مفتاح `GOOGLE_MAPS_API_KEY` في متغيرات البيئة لتفعيل الخريطة التفاعلية الكاملة، مع وجود وضع احتياطي يدوي لإدخال الإحداثيات إذا لم يُضف المفتاح بعد).
