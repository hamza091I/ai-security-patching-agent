# Productization TODO — Tarmeem

## Outcome 1 — React product shell and route contract

- [ ] إنشاء frontend React + TypeScript + Vite داخل مجلد مستقل، مع build يعمل ويخدم من Django في الإنتاج.
- [ ] توفير الصفحات `/login` و`/signup` و`/app` و`/app/scan` و`/about` مع route guard وحالة loading/error/empty قابلة للاستخدام.
- [ ] توفير `manus-routes.json` كامل ومتزامن مع الصفحات.
- [ ] إزالة اعتماد dashboard على inline JavaScript مع الحفاظ على API compatibility.

## Outcome 2 — Human product identity

- [ ] تطبيق اسم العرض Tarmeem ولغة بشرية خفيفة في الـ UI والـ About والـ onboarding.
- [ ] عدم إعادة تسمية modules الداخلية التي تعتمد عليها imports/migrations؛ تكون أسماء الملفات التقنية ثابتة وواضحة.
- [ ] تطبيق visual system داكنًا مقروءًا، responsive، accessible، مع reduced-motion.

## Outcome 3 — Authentication and account safety

- [ ] فرض email مطلوب وGmail فقط في signup، مع normalized uniqueness ورسائل خطأ واضحة.
- [ ] توفير login/logout/session bootstrap للـ React.
- [ ] توفير verification وpassword reset عبر mail backend قابل للإنتاج، مع fallback محلي واضح.
- [ ] تشديد CSRF/session/security headers وrate limits وإخفاء تفاصيل وجود الحساب.

## Outcome 4 — Scanner workspace

- [ ] توفير engine picker للخيارات Python وJavaScript وTypeScript وIaC/Docker، بدون select-only UX.
- [ ] تمرير filename/language/engine إلى API بعقد typed والتحقق من الحجم والامتداد.
- [ ] عرض findings، severity، CWE، evidence، diagnostics، patch proposal، rescan status، وrequires-review.
- [ ] دعم polling لـ scan jobs مع progress/retry/failure states.

## Outcome 5 — IaC and Docker scanning

- [ ] إضافة language detection ومسار rules منظم لـ Dockerfile وTerraform وKubernetes YAML وCompose YAML.
- [ ] اكتشاف مجموعة عملية من misconfigurations ذات severity وrecommendation وline evidence.
- [ ] إنشاء patch proposals محافظة لا تنفذ الكود ولا تعدل الملفات تلقائيًا.
- [ ] إضافة اختبارات إيجابية وسلبية وعدم كسر Python/JS/TS.

## Outcome 6 — Backend/API product hardening

- [ ] توحيد API v1 error envelope وrequest IDs والـ pagination والـ filtering.
- [ ] مراجعة ownership/tenant scoping على projects/scans/findings/reports/integrations.
- [ ] تحسين health/readiness/metrics/audit logs وidempotency وtimeouts.
- [ ] تحديث OpenAPI وREADME بعقود React والـ production environment.

## Outcome 7 — Product surfaces

- [ ] بناء Overview dashboard ببطاقات risk posture وrecent scans وqueue health.
- [ ] بناء Findings/Projects/Reports/Integrations/Settings sections قابلة للاستخدام من React.
- [ ] بناء About page ببطاقات workflow والـ architecture والـ mission مع انتقالات لونية محسوبة.

## Outcome 8 — Production readiness

- [ ] فصل development/test/production settings مع PostgreSQL وRedis/Celery configuration.
- [ ] تحديث Docker image لتثبيت وبناء React وتشغيل Django/Gunicorn مع health endpoint.
- [ ] إعداد mail/OAuth/allowed hosts/CORS/HTTPS عبر environment declarations فقط.
- [ ] توثيق ما يلزم من Gmail/SMTP وGitHub OAuth وpublic HTTPS قبل النشر.

## Outcome 9 — Verification and delivery

- [ ] تشغيل Django checks، migrations، test suite، coverage، Bandit، pip-audit، frontend typecheck، frontend build.
- [ ] تشغيل HTTP smoke tests لمسارات auth/dashboard/scan/health.
- [ ] مراجعة عدم وجود secrets أو debug production defaults.
- [ ] عمل commit واضح ورفع النسخة إلى GitHub بعد نجاح الفحوصات، ثم نشرها فقط بعد تأكيد المستخدم.
