# Tarmeem — Productization Plan

## Product direction

حوّل المشروع إلى منصة أمن برمجيات قابلة للبيع باسم ظاهر بشري وخفيف: **Tarmeem**. المنتج يخدم فرق التطوير والأمن في دورة واضحة: Scan → Explain → Prioritize → Propose fix → Re-scan → Report. تبقى أسماء Python/Django الداخلية مستقرة حتى لا تنكسر الاستيرادات، بينما تكون هوية المنتج والـ copy والأقسام الظاهرة أكثر إنسانية وأقل اعتمادًا على كلمة AI.

## Architecture target

- Django REST Framework هو المصدر الوحيد للـ backend وواجهات API.
- React + TypeScript + Vite هو frontend مستقل داخل `frontend/` ويستهلك API versioned.
- Django يخدم SPA build في الإنتاج، مع fallback واضح للصفحات غير API.
- Multi-tenant access يبقى مفروضًا على مستوى organization/project في كل query.
- Scan jobs تبقى durable وتعمل عبر worker process، مع Redis/Celery adapter قابل للتفعيل بدل تنفيذ الفحص الثقيل داخل request.
- PostgreSQL هو production database؛ SQLite فقط للتطوير والاختبارات.
- أسرار OAuth والبريد لا تدخل المستودع؛ تستخدم environment/config declarations.
- Docker/IaC يمران عبر لغة تحليل مستقلة وpatch proposal آمن، ولا يتم تنفيذ كود المستخدم.

## Visual direction

### Candidate styles

- **Midnight Operations** (0.04): لوحة عمليات داكنة، حادة، كثيفة، مع cyan signal وamber/red severity.
- **Human Signals** (0.07): واجهة أمنية داكنة مع لمسات mint وcoral، لغة مباشرة ومرحة قليلًا دون طفولية.
- **Quiet Enterprise** (0.06): خلفيات فاتحة، جداول هادئة، ألوان مخاطر محسوبة، وواجهة أقل حركة.

### Chosen style: Human Signals

- **Design Movement:** Editorial security console؛ معلومات كثيفة لكن مع hierarchy واضح ومساحات تنفس.
- **Core Principles:** evidence first، action over decoration، readable under pressure، progressive disclosure.
- **Color Philosophy:** ink/navy للأساس، mint للإشارة الآمنة، amber للتنبيه، coral للخطر، violet للتفاصيل التحليلية.
- **Layout Paradigm:** sidebar ثابتة + content canvas بصفوف غير متناظرة؛ scanner workspace يأخذ المساحة الأكبر ويُحاط ببطاقات context.
- **Signature Elements:** signal-line gradients، severity chips، code window with line focus.
- **Interaction Philosophy:** كل نتيجة تقود إلى إجراء واضح: inspect, assign, patch, rescan, export.
- **Animation:** انتقالات قصيرة 160–240ms، shimmer فقط أثناء التحميل، لا motion يعيق قراءة الأمن.
- **Typography:** Inter/Manrope للواجهة، JetBrains Mono للكود والأرقام التقنية.
- **Brand Essence:** “اجعل الأمان مفهومًا قبل أن يصبح عائقًا.” Personality: واضح، إنساني، يقظ.
- **Brand Voice:** “الكود شغال. الأمان لسه بدّه كلمة.” و“لا نرمي إنذارًا؛ نعطيك الدليل والخطوة التالية.”
- **Wordmark & Logo:** علامة signal/check داخل قوس patch، مع wordmark Tarmeem.
- **Signature Brand Color:** `#62e6c4` mint signal.

## Product pages

1. `/login` تسجيل دخول احترافي مع session state وpassword reset.
2. `/signup` إنشاء حساب يفرض Gmail (`@gmail.com`) في النسخة الأولى، مع email verification contract.
3. `/app` Overview/dashboard: risk posture، recent scans، projects، queue health.
4. `/app/scan` scanner workspace بخيارات Python، JavaScript، TypeScript، IaC/Docker، مع editor، results، patch proposal، rescan.
5. `/about` صفحة تعريفية ببطاقات المنتج، workflow، architecture، team/mission copy، وحركات gradient محسوبة.

## Backend/API hardening

- إضافة API session bootstrap endpoint للـ React.
- توحيد error envelope وrequest ID في API v1.
- فرض Gmail validation في registration مع unique normalized email.
- جعل verification/reset يستخدم mail backend قابلًا للإنتاج؛ console backend فقط local.
- تشديد password reset والـ CSRF/CORS/session cookie production settings.
- إضافة scan input contract: filename/language/engine validation، الحجم، timeout، وidempotency.
- إضافة IaC/Docker language detection وengine selection وpatch proposal contract.
- توسيع قواعد IaC/Docker إلى مسار منظم قابل لإضافة taxonomy findings بدل regex scattered.
- مراجعة tenancy لكل project/scan/finding/report/integration endpoint.
- إضافة pagination/filter/sort وحدود واضحة للـ reports وfindings.
- إضافة health/readiness/metrics وstructured audit events للعمليات الحساسة.

## Frontend implementation

- إنشاء `frontend/` بـ React + TypeScript + Vite وReact Router.
- إنشاء typed API client، auth context، route guards، query/loading/error states.
- استخدام reusable components: AppShell, StatCard, FindingTable, CodeEditorPanel, EnginePicker, PatchDiff, EmptyState, Toast.
- استبدال inline JavaScript/template monolith بواجهة React قابلة للاختبار.
- إبقاء Django templates كـ compatibility shell أو redirect، لا كواجهة المنتج الجديدة.
- إضافة `frontend/public/manus-routes.json` وتحديثه مع المسارات.
- إضافة responsive behavior للهاتف والـ tablet، keyboard focus، reduced motion، وARIA labels.

## Naming policy

لن تتم إعادة تسمية modules الداخلية إلى أسماء مزاحية عشوائية لأنها تكسر imports وmigrations وCI. بدل ذلك، ستستخدم الهوية الظاهرة والـ UI copy اسم **Tarmeem** مع لغة بشرية خفيفة، وتبقى أسماء الملفات التقنية صريحة مثل `syntax_validator.py`, `scan_jobs.py`, و`provider_oauth.py`.

## Delivery stages

1. Baseline and API contracts.
2. Scanner engine expansion for IaC/Docker and patch proposals.
3. React foundation and auth flows.
4. Dashboard, scanner workspace, findings, projects, reports, About.
5. Production configuration, Docker/static serving, email/OAuth configuration contracts.
6. Full tests, typecheck, build, security checks, HTTP smoke tests, documentation.
7. Deployment preparation; public URL requires a chosen hosting target, domain/HTTPS settings, Gmail/SMTP credentials, and owner approval for publication.
