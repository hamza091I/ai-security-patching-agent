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
  intro: 'هاي الصفحة بتوضّح شو البيانات اللي بيحتفظ فيها ترميم، وليش، ولأي مدة، وشو بتقدر تعمل فيها.',
  sections: [
    { heading: 'شو بنحتفظ فيه', body: ['بيانات الحساب: اسمك، إيميلك، كلمة سر مشفّرة (عمرنا ما بنخزّن كلمة السر نفسها)، وإعدادات التحقق بخطوتين.', 'بيانات مساحة العمل: الكود اللي بتفحصه، النتائج والإصلاحات، مشاريعك، أعضاء فريقك، ومفاتيح الـ API (مخزّنة كقيم مشفّرة بس).', 'سجلات تقنية: وقت الطلب، عنوان الـ IP ورقم الطلب، عشان نحمي الخدمة ونصلّح الأخطاء.'] },
    { heading: 'ليش بنحتفظ فيها', body: ['عشان نشغّل الخدمة ونحميها، ونبعتلك إيميلات الحساب (تأكيد، استرجاع كلمة السر، دعوات، تنبيهات الثغرات الخطيرة)، ونرد على رسائلك. ما بنبيع بياناتك وما بنستخدم كودك لتدريب نماذج ذكاء اصطناعي.'] },
    { heading: 'لأي مدة', body: ['عمليات الفحص، ومعها الكود اللي لصقته، بتنحذف تلقائياً بعد 180 يوم. بيانات الحساب بتضل لحد ما تحذف حسابك. السجلات بتضل لـ 30 يوم كحد أقصى.'] },
    { heading: 'مين كمان بيشوفها', body: ['بس الخدمات اللي بنحتاجها لتشغيل ترميم: مزوّد الاستضافة (Render)، مزوّد الشبكة والحماية (Cloudflare)، وخدمة البريد من جوجل لإرسال الإيميلات. إذا ربطت GitHub أو GitLab بنتبادل معهم البيانات نيابة عنك. كل واحد فيهم بيعالج البيانات حسب سياسة الخصوصية تبعته.'] },
    { heading: 'كيف بنحميها', body: ['البيانات بتنتقل عبر HTTPS. كلمات السر مشفّرة بـ Argon2. توكنات المزوّدين وأسرار التحقق بخطوتين مشفّرة. كل مساحة عمل معزولة عن غيرها بقاعدة البيانات، والإجراءات الحساسة بتنسجّل بسجل التدقيق.'] },
    { heading: 'خياراتك', body: ['من الإعدادات بتقدر تنزّل كل البيانات اللي عنا عنك، أو تحذف حسابك. وبتقدر تراسلنا عشان نصحّح بياناتك أو نحذفها.'] },
    { heading: 'ملفات تعريف الارتباط (الكوكيز)', body: ['بنستخدم بس الكوكيز الضرورية عشان تضل مسجّل دخول ونحمي النماذج من التزوير. ما في كوكيز إعلانات أو تتبّع. بنحفظ اختيار اللغة بمتصفحك.'] },
    { heading: 'التعديلات', body: ['إذا تغيّرت هاي السياسة تغيير مهم، بنبلّغك قبل ما يصير ساري.'] },
  ],
}
