# MTProto Auto Proxies ⚡ | خادم ومستودع بروكسيات تيليجرام التلقائي

**المستودع الرسمي:** [moshraheem-sudo/mtproto-auto-proxies](https://github.com/moshraheem-sudo/mtproto-auto-proxies)  
**المطور:** محمد شهيد الاعاجيبي (Mohammed Shaheed Al-Aajeebi)  
**المصادر المباشرة:** قناة تليجرام العالمية [ProxyMTProto](https://t.me/s/ProxyMTProto)، وقوائم [iWizard/MTProxy_list](https://github.com/iwizard7/MTProxy_list) المُتحقّق منها، وتغذيات `dubblebyte` و`zakky8` و`tgmtproxy` و`shablin` و`ALIILAPRO` و`SoliSpirit` و`whoahaow` و`kort0881` و`Surfboardv2ray` و`V2RAYCONFIGSPOOL` و`pengvench` و`tgproxy.l1979`
**دورية التحديث:** سحابياً كل عشر دقائق عبر GitHub Actions  

---

## 🇸🇦 نبذة عن المستودع (العربية)

مستودع أوتوماتيكي سحابي لجلب واستخراج أحدث وأسرع بروكسيات تيليجرام **MTProto** الحية والواقعية من قناة `ProxyMTProto` الرسمية ومن تغذيات خام مباشرة. يستخدم iWizard فحص اتصال MTProto حقيقياً، لذا يمكن الاعتماد على `verified.txt` كجسر فعلي عند حظر التطبيقات، مع استخدام `stable.txt` و`best.txt` للخيارات الأكثر ثباتاً. كما يدمج مستودع `dubblebyte` وقوائم `zakky8` المخصصة لمقاومة الرقابة.

### 🛡️ حل مشكلة حظر تيليجرام في العراق والشرق الأوسط:
نظراً لحظر نطاقات `t.me` لدى أغلب مزودي خدمة الإنترنت المحليين في العراق، تعمل **خوادم GitHub Actions في السحابة الدولية** كجسر آمن؛ حيث تقوم بسحب البروكسيات من تليجرام في بيئة مفتوحة عالمياً، وتصفيتها وحفظها في هذا المستودع كملف نصي خام `proxies.txt`، مما يتيح لكافة المستخدمين والبرامج في العراق الوصول الفوري للبروكسيات وتحديثها دون أي حظر أو انقطاع!

### 🌟 أبرز المميزات:
1. **جلب مستمر لأحدث 50+ سيرفر واقعي:** الخوارزمية تتنقل عبر الصفحات السابقة `?before=` وتضمن استخراج أكثر من 50 سيرفر جديد دون إهمال.
2. **تغذيات خارجية مباشرة:** دمج روابط البث المباشر التي يقدّمها المستخدم، مع الحفاظ على تغذية SoliSpirit المُتحقّق منها.
3. **استخراج متقدم للمفاتيح:** قراءة البيانات المنظمة (`Server:`, `Port:`, `Secret:`) والروابط المباشرة وأزرار الاتصال التفاعلية.
4. **تحديث تلقائي كل عشر دقائق:** يتم تشغيل المهام المجدولة تلقائياً وتحديث ملف `proxies.txt` فور توفر بروكسيات جديدة.
5. **تكامل متقدم مع تطبيق سطح المكتب:** يغذي مباشرة تطبيق [MTProxy Desk](https://github.com/moshraheem-sudo/MTProxy-Desk) كمصدر ثانوي متوازي وموثوق مع التكرار الصفري (Deduplication).
6. **فحص MTProxy فعلي:** تُجرى ثلاث محاولات handshake حقيقية لكل بروكسي، ويُنشَر النشط (نجاحان أو أكثر) والغير مستقر (نجاح واحد)، بينما تُستبعَد القوائم التي تفشل في جميع المحاولات.

---

## 📡 رابط التغذية المباشر الخام (Live Raw Feed)

يمكن لأي برنامج أو تطبيق تليجرام استيراد القوائم الحية مباشرة من الروابط الدائمة:
```text
https://raw.githubusercontent.com/moshraheem-sudo/mtproto-auto-proxies/main/proxies.txt
https://raw.githubusercontent.com/moshraheem-sudo/mtproto-auto-proxies/main/verified.txt
https://raw.githubusercontent.com/moshraheem-sudo/mtproto-auto-proxies/main/stable.txt
https://raw.githubusercontent.com/moshraheem-sudo/mtproto-auto-proxies/main/best.txt
```

- `proxies.txt`: القائمة الموحدة من جميع المصادر.
- `verified.txt`: بروكسيات iWizard التي نجحت في فحص MTProto الحقيقى في آخر تشغيل.
- `stable.txt`: بروكسيات iWizard التي نجحت خلال آخر 24 ساعة.
- `best.txt`: أفضل 20 بروكسي وفق ثبات النجاح وزمن الاستجابة.

تُفحص القوائم الأربعة دورياً كل عشر دقائق بواسطة دالة Python داخل `scraper.py`.
الفحص يفتح اتصالاً حقيقياً ويرسل رأس MTProxy المشفر، ولا يعتمد على
وجود رابط فقط. لا تغيّر الدالة مفاتيح المصدر الرسمية ولا بيانات الاعتماد.

---

## 🇬🇧 English Overview

**MTProto Auto Proxies** is a high-performance automated Telegram MTProto proxy scraper running on GitHub Actions. It combines live servers from [ProxyMTProto](https://t.me/s/ProxyMTProto) with direct raw feeds, including iWizard's real MTProto health-checked lists, then publishes clean, deduplicated feeds every 10 minutes.

### Key Specifications:
- **Cloud Runner Bypass:** Solves ISP censorship in regions where `t.me` is blocked (e.g. Iraq) by running the scraper in the cloud and publishing via GitHub Raw.
- **Guaranteed 50+ Latest Servers:** Traverses historical pages using `?before=` pagination until at least 50 fresh unique servers are collected.
- **Multiple External Sources:** Includes iWizard's working, stable, best and all feeds plus the direct live feeds.
- **Canonical Deduplication:** Normalizes `(server, port, secret)` keys across `tg://proxy` and `https://t.me/proxy`.
- **Primary Consumer:** Serves as the real-time failover source for [MTProxy Desk](https://github.com/moshraheem-sudo/MTProxy-Desk).

---

## 👨‍💻 المطور / Developer

- **الاسم:** محمد شهيد الاعاجيبي (Mohammed Shaheed Al-Aajeebi)
- **GitHub:** [@moshraheem-sudo](https://github.com/moshraheem-sudo)
- **تطبيق سطح المكتب المرافق:** [MTProxy Desk Desktop App](https://github.com/moshraheem-sudo/MTProxy-Desk)
