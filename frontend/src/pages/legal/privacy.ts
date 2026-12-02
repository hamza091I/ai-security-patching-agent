import type { LegalText } from '../../components/LegalDocument'

const UPDATED = '2026-12-02'

export const privacyEn: LegalText = {
  title: 'Privacy Policy', updated: UPDATED,
  intro: 'This page says what data Tarmeem keeps, why, for how long, and what you can do about it.',
  sections: [
    { heading: 'What we keep', body: ['Account details: your name, email, a hashed password (we never store the password itself), and your two-factor settings.', 'Workspace data: the code you scan, the findings and fixes, your projects, team members and API keys (stored only as hashes).', 'Technical logs: request time, IP address and a request id, so we can keep the service secure and fix errors.'] },
    { heading: 'Why we keep it', body: ['To run the service, keep it secure, send you account emails (confirmation, password reset, invites, critical-finding alerts), and answer your messages. We do not sell your data and we do not use your code to train AI models.'] },
    { heading: 'How long', body: ['Scans, including the code you pasted, are deleted automatically after 180 days. Account data stays until you delete your account. Logs are kept for up to 30 days.'] },
    { heading: 'Who else sees it', body: ['Only the services we need to run Tarmeem: our hosting provider (Render), our network and security provider (Cloudflare), and Google’s email service for sending emails. If you connect GitHub or GitLab, we exchange data with them on your behalf. Each of them processes data under its own privacy terms.'] },
    { heading: 'How we protect it', body: ['Data travels over HTTPS. Passwords use Argon2 hashing. Provider tokens and two-factor secrets are encrypted. Every workspace is isolated from the others in the database, and sensitive actions are recorded in an audit log.'] },
    { heading: 'Your choices', body: ['From Settings you can download everything we hold about you, or delete your account. You can also write to us to correct or remove your data.'] },
    { heading: 'Cookies', body: ['We use only the cookies needed to keep you signed in and protect forms from forgery. No advertising or tracking cookies. We save your language choice in your browser.'] },
    { heading: 'Changes', body: ['If this policy changes in a way that matters, we will tell you before it takes effect.'] },
  ],
}

export const privacyAr: LegalText = {
  title: 'سياسة الخصوصية', updated: UPDATED,
  intro: 'توضّح هذه الصفحة البيانات التي يحتفظ بها ترميم، وسبب ذلك، ومدة الاحتفاظ بها، وما يمكنك فعله بشأنها.',
  sections: [
    { heading: 'البيانات التي نحتفظ بها', body: ['بيانات الحساب: اسمك، وبريدك الإلكتروني، وكلمة مرور مشفّرة (لا نخزّن كلمة المرور نفسها أبدًا)، وإعدادات التحقق بخطوتين.', 'بيانات مساحة العمل: الكود الذي تفحصه، والنتائج والإصلاحات، ومشاريعك، وأعضاء فريقك، ومفاتيح API (نخزّنها بصيغة مشفّرة فقط).', 'السجلات التقنية: وقت الطلب وعنوان IP ورقم الطلب، لحماية الخدمة وإصلاح الأخطاء.'] },
    { heading: 'سبب الاحتفاظ بها', body: ['لتشغيل الخدمة وحمايتها، ولإرسال رسائل الحساب إليك (التأكيد، واسترجاع كلمة المرور، والدعوات، وتنبيهات الثغرات الحرجة)، وللرد على رسائلك. لا نبيع بياناتك، ولا نستخدم كودك لتدريب نماذج الذكاء الاصطناعي.'] },
    { heading: 'مدة الاحتفاظ', body: ['تُحذف عمليات الفحص، بما فيها الكود الذي لصقته، تلقائيًا بعد 180 يومًا. تبقى بيانات الحساب حتى تحذف حسابك. وتُحفظ السجلات مدة أقصاها 30 يومًا.'] },
    { heading: 'من يطّلع عليها أيضًا', body: ['الخدمات التي نحتاجها لتشغيل ترميم فقط: مزوّد الاستضافة (Render)، ومزوّد الشبكة والحماية (Cloudflare)، وخدمة البريد من Google لإرسال الرسائل. وإذا ربطت GitHub أو GitLab فإننا نتبادل البيانات معهما نيابةً عنك. ويعالج كل منهم البيانات وفق سياسة الخصوصية الخاصة به.'] },
    { heading: 'كيف نحميها', body: ['تنتقل البيانات عبر HTTPS. وتُشفَّر كلمات المرور باستخدام Argon2. وتُشفَّر توكنات المزوّدين وأسرار التحقق بخطوتين. كل مساحة عمل معزولة عن غيرها داخل قاعدة البيانات، وتُسجَّل الإجراءات الحساسة في سجل التدقيق.'] },
    { heading: 'خياراتك', body: ['يمكنك من صفحة الإعدادات تنزيل كل البيانات التي نحتفظ بها عنك، أو حذف حسابك. ويمكنك أيضًا مراسلتنا لتصحيح بياناتك أو حذفها.'] },
    { heading: 'ملفات تعريف الارتباط', body: ['نستخدم فقط ملفات تعريف الارتباط الضرورية لإبقائك مسجّلًا للدخول ولحماية النماذج من التزوير. لا توجد ملفات إعلانية أو للتتبع. ونحفظ اختيارك للغة في متصفحك.'] },
    { heading: 'التعديلات', body: ['إذا عدّلنا هذه السياسة تعديلًا جوهريًا، فسنبلغك قبل سريانه.'] },
  ],
}
