# Iranian Payment Gateways — Codex Skill

## اسکیل اتصال درگاه پرداخت ایرانی به Django و Next.js

**Iranian Payment Gateways** یک اسکیل برای Codex است که به اتصال، بررسی، رفع خطا و تست درگاه پرداخت در پروژه‌های Python و Django کمک می‌کند. مسیر پرداخت شامل ایجاد درخواست، بازگشت از درگاه، تأیید سمت سرور و جلوگیری از تحویل تکراری سفارش است. برای پروژه‌های Django + Next.js، پردازش مالی در بک‌اند انجام می‌شود.

درگاه‌های این مخزن شامل **زرین‌پال، آیدی‌پی، وندار، نکست‌پی، پی‌پینگ و آقای پرداخت** هستند. پیاده‌سازی هر درگاه در شاخهٔ مخصوص آن قرار دارد. راهنمای حاضر روی `master`، نقطهٔ شروع انتخاب و نصب است.

[English installation and usage guide](docs/USAGE.en.md) · [مجوز Apache-2.0](LICENSE) · [منابع و مجوز لوگوها](docs/assets/SOURCES.md)

## انتخاب درگاه و برنچ مناسب

| لوگو | درگاه و نسخهٔ پیاده‌سازی‌شده | شاخه | راهنمای فنی |
| --- | --- | --- | --- |
| <img src="https://github.com/ZarinPal.png?size=80" width="48" alt="لوگوی زرین‌پال Zarinpal"> | زرین‌پال — v4 | [zarinpal](https://github.com/phantomf4321/Iranian-payment-gateways-skill/tree/zarinpal) | [Zarinpal API](https://github.com/phantomf4321/Iranian-payment-gateways-skill/blob/zarinpal/.agents/skills/iranian-payment-gateways/references/zarinpal-api.md) |
| <img src="docs/assets/idpay.svg" width="48" alt="لوگوی آیدی‌پی IDPay"> | آیدی‌پی — v1.1 | [gateway/idpay](https://github.com/phantomf4321/Iranian-payment-gateways-skill/tree/gateway/idpay) | [راهنمای IDPay](https://github.com/phantomf4321/Iranian-payment-gateways-skill/blob/gateway/idpay/.agents/skills/iranian-payment-gateways/references/providers/idpay.md) |
| <img src="docs/assets/vandar.png" width="48" alt="لوگوی وندار Vandar"> | وندار — IPG v3 | [gateway/vandar](https://github.com/phantomf4321/Iranian-payment-gateways-skill/tree/gateway/vandar) | [راهنمای Vandar](https://github.com/phantomf4321/Iranian-payment-gateways-skill/blob/gateway/vandar/.agents/skills/iranian-payment-gateways/references/providers/vandar.md) |
| <img src="docs/assets/nextpay.png" width="48" alt="لوگوی نکست‌پی NextPay"> | نکست‌پی — Classic HTTP | [gateway/nextpay](https://github.com/phantomf4321/Iranian-payment-gateways-skill/tree/gateway/nextpay) | [راهنمای NextPay](https://github.com/phantomf4321/Iranian-payment-gateways-skill/blob/gateway/nextpay/.agents/skills/iranian-payment-gateways/references/providers/nextpay.md) |
| <img src="docs/assets/payping.png" width="42" alt="لوگوی پی‌پینگ PayPing"> | پی‌پینگ — v3 | [gateway/payping](https://github.com/phantomf4321/Iranian-payment-gateways-skill/tree/gateway/payping) | [راهنمای PayPing](https://github.com/phantomf4321/Iranian-payment-gateways-skill/blob/gateway/payping/.agents/skills/iranian-payment-gateways/references/providers/payping.md) |
| <img src="https://github.com/aqayepardakht.png?size=80" width="48" alt="لوگوی آقای پرداخت Aqaye Pardakht"> | آقای پرداخت — v2 JSON | [gateway/aqayepardakht](https://github.com/phantomf4321/Iranian-payment-gateways-skill/tree/gateway/aqayepardakht) | [راهنمای Aqaye Pardakht](https://github.com/phantomf4321/Iranian-payment-gateways-skill/blob/gateway/aqayepardakht/.agents/skills/iranian-payment-gateways/references/providers/aqayepardakht.md) |

- `master` راهنمای عمومی و پیاده‌سازی پایهٔ زرین‌پال را دارد.
- `zarinpal` شاخهٔ اختصاصی زرین‌پال است.
- هر شاخهٔ `gateway/<provider>` شامل زرین‌پال و **یک درگاه اضافه** است؛ هر پنج درگاه اضافه در یک شاخه تجمیع نشده‌اند.
- در شاخه‌های `gateway/*`، مقدار پیش‌فرض `PAYMENTS_PROVIDER` برابر `zarinpal` است. درگاه جدید را با تنظیم صریح آن در Django فعال کنید. در نسخهٔ پایهٔ `master` و `zarinpal` این انتخاب‌گر وجود ندارد.
- برای هر URL mount یک درگاه فعال تنظیم می‌شود. ارائهٔ هم‌زمان چند درگاه، نیازمند تنظیمات و مسیرهای مجزا در برنامهٔ مقصد است. هنگام تغییر درگاه، تراکنش‌های باز و تنظیمات قبلی را تا پایان تأیید یا تطبیق مالی نگه دارید.

نکست‌پی در این مخزن از قرارداد Classic HTTP و آقای پرداخت از v2 استفاده می‌کنند. سازگاری حساب پذیرندگی خود را با همین نسخه بررسی کنید. منابع رسمی و revisionهای بررسی‌شده در راهنمای هر شاخه ثبت شده‌اند.

## نصب اسکیل در Codex

### روش اول — نصب با Skill Installer

اگر اسکیل رسمی `skill-installer` در محیط Codex شما موجود است، این درخواست را بدهید. استفاده از `ref` جداگانه، نام شاخهٔ دارای `/` را دقیق مشخص می‌کند.

```text
Use $skill-installer to install from repository
phantomf4321/Iranian-payment-gateways-skill
with ref gateway/idpay
and path .agents/skills/iranian-payment-gateways.
Preserve any existing installation and report conflicts before replacing it.
```

برای درگاه دیگر، `ref` را از جدول بالا جایگزین کنید. نام اسکیل در همهٔ شاخه‌ها `iranian-payment-gateways` است. پس از نصب، طبق راهنمای نصب‌کننده یک نشست جدید Codex باز کنید تا اسکیل کشف شود.

### روش دوم — نصب داخل پروژه

این نمونه شاخهٔ آیدی‌پی را دریافت می‌کند. مقصد دستور آخر ریشهٔ **پروژهٔ Django شما** است.

```sh
git clone --branch gateway/idpay --single-branch \
  https://github.com/phantomf4321/Iranian-payment-gateways-skill.git \
  iranian-payment-gateways-idpay
cd /path/to/your-django-project
mkdir -p .agents/skills
```

تمام پوشهٔ `.agents/skills/iranian-payment-gateways` از checkout دریافت‌شده را به `.agents/skills/` پروژه کپی کنید. پیش از کپی، وجود نسخهٔ قبلی را بررسی کنید و فایل‌های محلی را حفظ کنید. تنها کپی کردن `SKILL.md` کافی نیست؛ اسکریپت‌ها، referenceها و assetها نیز لازم هستند.

سپس همان پروژه را در Codex باز کنید. اجرای Codex در checkout خود این مخزن نیز اسکیل محلی را در مسیر کشف قرار می‌دهد. نصب اسکیل، مرحلهٔ سازگار کردن قالب‌های پرداخت با برنامه را جایگزین نمی‌کند.

## نمونهٔ استفاده و پرامپت فارسی و انگلیسی

```text
Use $iranian-payment-gateways to integrate IDPay into this Django project.
Inspect existing orders, payments, authentication and settings first.
Use the gateway/idpay branch assets and verify the flow with mocked HTTP tests.
```

```text
با $iranian-payment-gateways درگاه وندار را به این پروژهٔ Django و Next.js وصل کن.
ابتدا مدل سفارش، قیمت سمت سرور، احراز هویت و جریان فعلی پرداخت را بررسی کن.
از منابع شاخهٔ gateway/vandar استفاده کن و callback و جلوگیری از تحویل تکراری را تست کن.
```

```text
Use $iranian-payment-gateways to audit duplicate fulfillment risks in my Zarinpal callbacks.
```

```text
با $iranian-payment-gateways علت UNKNOWN شدن پرداخت‌های پی‌پینگ را بررسی کن.
مسیر callback، مبلغ ذخیره‌شده و نتیجهٔ تأیید سرور را با تست شبیه‌سازی‌شده بررسی کن.
```

درخواست خود را با نام درگاه، فریم‌ورک، نوع کار و رفتار مورد انتظار بیان کنید. کلید واقعی پذیرندگی، شمارهٔ کارت یا بدنهٔ خام پاسخ مالی را در پرامپت نگذارید.

## تنظیمات درگاه‌ها در Django

محیط توسعهٔ مرجع از **Python 3.12+، Django 5.2 و httpx** استفاده می‌کند. وابستگی‌های توسعه در `requirements-dev.txt` پین شده‌اند. فایل `.env` خودکار بارگذاری نمی‌شود؛ مقادیر باید با تنظیم‌خوان پروژه به Django settings منتقل شوند.

| درگاه | مقدار `PAYMENTS_PROVIDER` در شاخهٔ gateway | متغیر اعتبارنامه | متغیر محیط آزمایشی | واحد API و callback |
| --- | --- | --- | --- | --- |
| زرین‌پال | `zarinpal` | `ZARINPAL_MERCHANT_ID` | `ZARINPAL_SANDBOX` | IRR، `GET /payments/callback/` |
| آیدی‌پی | `idpay` | `IDPAY_API_KEY` | `IDPAY_SANDBOX` | IRR، `GET` یا `POST /payments/callback/idpay/` |
| وندار | `vandar` | `VANDAR_API_KEY` | `VANDAR_SANDBOX` | IRR، `GET /payments/callback/vandar/` |
| نکست‌پی | `nextpay` | `NEXTPAY_API_KEY` | `NEXTPAY_SANDBOX=false` | تومان، `POST /payments/callback/nextpay/` |
| پی‌پینگ | `payping` | `PAYPING_TOKEN` | `PAYPING_SANDBOX=false` | تومان، `GET` یا `POST /payments/callback/payping/` |
| آقای پرداخت | `aqayepardakht` | `AQAYEPARDAKHT_PIN` | `AQAYEPARDAKHT_SANDBOX` | تومان، `POST /payments/callback/aqayepardakht/` |

مبالغ داخل مدل‌ها همیشه **عدد صحیح ریال، IRR** هستند. آداپتورهای تومانی فقط در مرز API تبدیل می‌کنند و مبلغ غیرقابل‌تقسیم بر ده را پیش از ایجاد تراکنش رد می‌کنند. قیمت از سفارش سمت سرور گرفته می‌شود.

برای نمونه، تنظیمات آیدی‌پی در پروژهٔ مقصد به این شکل است. این کد به assetهای شاخهٔ `gateway/idpay` وابسته است.

```python
import os
from payments.payment_adapter import parse_bool

PAYMENTS_PROVIDER = "idpay"
IDPAY_API_KEY = os.environ["IDPAY_API_KEY"]
IDPAY_SANDBOX = parse_bool(os.environ["IDPAY_SANDBOX"])
PAYMENT_CALLBACK_URL = os.environ["PAYMENT_CALLBACK_URL"]
PAYMENT_CURRENCY = "IRR"
PAYMENT_MIN_AMOUNT_IRR = int(os.environ.get("PAYMENT_MIN_AMOUNT_IRR", "10000"))
PAYMENT_MAX_AMOUNT_IRR = int(os.environ.get("PAYMENT_MAX_AMOUNT_IRR", "1000000000000"))
PAYMENTS_ORDER_LOADER = "shop.payment_hooks.load_order"
PAYMENTS_FULFILL = "shop.payment_hooks.fulfill"
```

`shop.payment_hooks` باید در پروژهٔ شما پیاده‌سازی شود. `PAYMENTS_ORDER_LOADER` الزامی است؛ مالکیت، قفل سفارش، قیمت ریالی و وضعیت قابل‌پرداخت بودن را بررسی می‌کند. `PAYMENTS_FULFILL` اختیاری و مخصوص تغییرات همان دیتابیس است. برای اثرات بیرونی از رویداد پایدار `FulfillmentEvent` و مصرف‌کنندهٔ idempotent استفاده کنید.

`bool("false")` در Python برابر `True` است؛ از `parse_bool` استفاده کنید. نکست‌پی و پی‌پینگ در این آداپتورها sandbox مستند ندارند و حالت `true` را رد می‌کنند. وندار کلید آزمایشی جداگانه با همان میزبان دارد. آقای پرداخت در حالت آزمایشی از PIN مستند `sandbox` استفاده می‌کند.

در شاخه‌های gateway، نمونهٔ هر درگاه در مسیر زیر است. مقدار `<provider>` را با نام شاخه جایگزین کنید.

```text
.agents/skills/iranian-payment-gateways/assets/templates/django/providers/examples/<provider>/.env.example
```

نمونهٔ زرین‌پال در `assets/templates/django/.env.example` قرار دارد. اعتبارنامه‌های نمونه فقط برای بررسی آفلاین هستند. callback عملیاتی باید HTTPS ثابت، دامنهٔ ثبت‌شده و مسیر منطبق با برنامه، از جمله اسلش انتهایی، داشته باشد.

## ادغام با پروژهٔ موجود و Next.js

1. مدل‌ها و مسیرهای فعلی سفارش و پرداخت را پیدا کنید. اگر اجزای معادل وجود دارند، assetها را با همان ساختار سازگار کنید.
2. برای برنامهٔ جدید، پوشهٔ `assets/templates/django` را به‌عنوان `payments` کپی کنید و `payments.apps.PaymentsConfig` را به `INSTALLED_APPS` اضافه کنید. `payments.urls` را زیر `/payments/` قرار دهید.
3. hookهای مالکیت، قفل سفارش و تحویل را پیاده کنید. migrationها را با schema موجود تطبیق دهید و سپس از فرمان migrate پروژهٔ خود استفاده کنید. ارتقا به شاخه‌های gateway شامل migration `0002_hosted_checkout` است.
4. فقط `order_reference` را از فرانت‌اند به `POST /payments/initiate/` بفرستید. در احراز هویت session، cookie و CSRF معتبر لازم است. پاسخ شامل `payment_id`، `status` و در صورت آماده بودن، `redirect_url` است.
5. درگاه به callback بک‌اند برمی‌گردد. بک‌اند تراکنش ذخیره‌شده را پیدا می‌کند و با API درگاه تأیید می‌کند. callback عمومی فقط دریافت درخواست را اعلام می‌کند.
6. Next.js نتیجهٔ نهایی را از `GET /payments/<payment_id>/` با دسترسی کاربر مالک دریافت می‌کند. `UNKNOWN` نیازمند پیگیری و تطبیق است. فلگ موفقیت مرورگر جای نتیجهٔ تأیید سرور را نمی‌گیرد.

اعتبارنامه‌ها فقط در بک‌اند می‌مانند. از متغیرهای عمومی Next.js برای آن‌ها استفاده نکنید. برای مبدأهای جدا، CORS، CSRF و سیاست cookie را در زیرساخت احراز هویت برنامه تنظیم کنید.

[راهنمای کامل ادغام Django و Next.js](.agents/skills/iranian-payment-gateways/references/django-integration.md) · [چرخهٔ پرداخت](.agents/skills/iranian-payment-gateways/references/payment-lifecycle.md) · [امنیت](.agents/skills/iranian-payment-gateways/references/security.md)

## تست، اعتبارسنجی و توسعه

فرمان‌ها را از ریشهٔ checkout **شاخهٔ انتخاب‌شده** اجرا کنید.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python -m pytest -q
.venv/bin/ruff check .
.venv/bin/ruff format --check .
.venv/bin/python -m django check --settings=tests.settings
.venv/bin/python -m django makemigrations --check --dry-run --settings=tests.settings
```

تست پیش‌فرض از SQLite استفاده می‌کند و دو تست هم‌زمانی PostgreSQL را skip می‌کند. روش اجرای کامل با PostgreSQL و هر سه validator در [راهنمای توسعه](docs/DEVELOPMENT.md) آمده است. همهٔ فراخوانی‌های درگاه در تست‌ها شبیه‌سازی می‌شوند.

| شاخه | تست موفق در آخرین اجرای محلی با PostgreSQL |
| --- | ---: |
| `zarinpal`، پیاده‌سازی پایه | 141 |
| `gateway/idpay` | 185 |
| `gateway/vandar` | 184 |
| `gateway/nextpay` | 182 |
| `gateway/payping` | 184 |
| `gateway/aqayepardakht` | 190 |

این اعداد مربوط به اجرای ۱ دسامبر ۲۰۲۶ هستند؛ نتیجهٔ اجرای بعدی را از خروجی همان اجرا یا CI بخوانید. تست‌های شبیه‌سازی‌شده، تأیید پذیرندگی یا تراکنش زنده محسوب نمی‌شوند.

## پرسش‌های متداول

### آیا نصب از master همهٔ درگاه‌ها را فعال می‌کند؟

برای پنج درگاه اضافه، شاخهٔ همان درگاه را نصب کنید. `master` شامل آداپتور پایهٔ زرین‌پال و راهنمای انتخاب است.

### آیا این اسکیل برای Next.js بدون Django هم آداپتور دارد؟

asset اجرایی مرجع برای Python/Django است. در ترکیب Django و Next.js، فرانت‌اند آغاز پرداخت و نمایش وضعیت را انجام می‌دهد. ادغام بک‌اند دیگر نیازمند پیاده‌سازی سازگار با قرارداد درگاه است.

### آیا credential واقعی برای توسعه لازم است؟

برای تست‌های مخزن و validatorها credential واقعی لازم نیست. برای پذیرندگی عملیاتی، کلید معتبر، تأیید حساب، تنظیمات دامنه و هر محدودیت شبکه یا IP درگاه لازم است.

### چرا پرداخت UNKNOWN می‌شود؟

قطع ارتباط، پاسخ ناقص یا نتیجهٔ تأیید غیرقطعی ممکن است وضعیت را `UNKNOWN` کند. اطلاعات ذخیره‌شده و شواهد درگاه را تطبیق دهید. ایجاد مجدد خودکار یا فرض موفقیت، راه رفع این وضعیت نیست. [راهنمای رفع خطا](.agents/skills/iranian-payment-gateways/references/troubleshooting.md)

### چگونه شاخه یا نسخهٔ نصب‌شده را تغییر بدهم؟

نسخهٔ فعلی و تغییرات محلی را ثبت کنید، شاخهٔ مقصد و راهنمای آن را بررسی کنید و پس از پشتیبان‌گیری، پوشهٔ کامل اسکیل را به‌روزرسانی کنید. تغییر assetهای نصب‌شده داخل برنامه به بررسی تنظیمات، migrationها و تست برنامه نیز نیاز دارد.

## محدوده و مجوز

اسکیل ایجاد و تأیید پرداخت و الگوهای یکپارچه‌سازی را پوشش می‌دهد. بازپرداخت، تسویه، برداشت وجه، تقسیم پرداخت و مدیریت اشتراک دوره‌ای در آداپتورهای فعلی پیاده‌سازی نشده‌اند. برای استفادهٔ عملیاتی، محدودیت‌های پذیرندگی، نرخ درخواست، TLS، `DEBUG=False`، worker تحویل و تطبیق مالی را با نیاز برنامه بررسی کنید.

کد با مجوز **Apache-2.0** منتشر شده است. منشأ validator رسمی در [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) آمده است. نشان‌های تجاری متعلق به صاحبان آن‌ها هستند؛ نمایش آن‌ها برای شناسایی درگاه‌های پشتیبانی‌شده است.
