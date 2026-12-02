import type { LegalText } from '../../components/LegalDocument'

const UPDATED = '2026-12-02'

export const termsEn: LegalText = {
  title: 'Terms of Service', updated: UPDATED,
  intro: 'These terms explain the rules for using Tarmeem. By creating an account you agree to them. Please read them; they are written to be short and plain.',
  sections: [
    { heading: 'What Tarmeem is', body: ['Tarmeem scans source code and configuration files for security problems, explains them, and suggests fixes. Suggested fixes are proposals: nothing is applied to your code unless a person in your workspace approves it.'] },
    { heading: 'Your account', body: ['You must give a real email address and confirm it. Keep your password safe and turn on two-factor sign-in. You are responsible for what happens under your account.', 'The person who creates a workspace is its owner and decides who joins and what role they have.'] },
    { heading: 'Code you scan', body: ['Only scan code that you own or are allowed to test. Do not use Tarmeem to attack other people’s systems.', 'You keep all rights to your code. You give us permission to store and process it only to provide the service to you.'] },
    { heading: 'Fair use', body: ['Do not try to break, overload, or get around the limits or security of the service. Do not resell access without our written agreement. We may limit or suspend accounts that put the service or other customers at risk.'] },
    { heading: 'No guarantee of finding everything', body: ['Security scanning reduces risk but cannot find every problem, and some findings may be false alarms. Review suggested fixes and test them before you ship. Tarmeem is provided “as is”.'] },
    { heading: 'Liability', body: ['To the extent the law allows, Tarmeem is not liable for indirect losses, lost profits, or data loss caused by using or not being able to use the service.'] },
    { heading: 'Ending your account', body: ['You can delete your account at any time from Settings. We may close accounts that break these terms, and will tell you why when we can.'] },
    { heading: 'Changes', body: ['If we change these terms in a way that matters, we will tell you by email or in the app before the change takes effect.'] },
  ],
}

export const termsAr: LegalText = {
  title: 'شروط الاستخدام', updated: UPDATED,
  intro: 'توضّح هذه الشروط قواعد استخدام ترميم. بإنشائك حسابًا فإنك توافق عليها. نرجو قراءتها؛ فقد كتبناها موجزة وواضحة.',
  sections: [
    { heading: 'ما هو ترميم', body: ['يفحص ترميم الكود المصدري وملفات الإعدادات بحثًا عن المشكلات الأمنية، ويشرحها، ويقترح إصلاحات لها. الإصلاحات المقترحة مجرد اقتراحات: لا يُطبَّق أي شيء على كودك إلا بموافقة شخص من مساحة عملك.'] },
    { heading: 'حسابك', body: ['يجب أن تستخدم بريدًا إلكترونيًا حقيقيًا وأن تؤكّده. حافظ على سرية كلمة مرورك وفعّل التحقق بخطوتين. أنت مسؤول عمّا يحدث من خلال حسابك.', 'مُنشئ مساحة العمل هو مالكها، وهو من يقرّر من ينضم إليها ودور كل عضو.'] },
    { heading: 'الكود الذي تفحصه', body: ['لا تفحص إلا الكود الذي تملكه أو المسموح لك باختباره. يُمنع استخدام ترميم لمهاجمة أنظمة الآخرين.', 'تحتفظ بكامل حقوقك في الكود. وتمنحنا إذنًا بتخزينه ومعالجته لغرض تقديم الخدمة لك فقط.'] },
    { heading: 'الاستخدام العادل', body: ['يُمنع محاولة تعطيل الخدمة أو إغراقها بالطلبات أو تجاوز حدودها أو وسائل حمايتها. ويُمنع بيع الوصول إلى الخدمة دون اتفاق مكتوب معنا. يحق لنا تقييد أو إيقاف الحسابات التي تعرّض الخدمة أو العملاء الآخرين للخطر.'] },
    { heading: 'لا ضمان لاكتشاف كل شيء', body: ['يقلّل الفحص الأمني المخاطر لكنه لا يكتشف كل مشكلة، وقد تكون بعض النتائج إنذارات خاطئة. راجع الإصلاحات المقترحة واختبرها قبل نشرها. تُقدَّم خدمة ترميم "كما هي".'] },
    { heading: 'المسؤولية', body: ['في الحدود التي يسمح بها القانون، لا يتحمل ترميم المسؤولية عن الخسائر غير المباشرة أو فوات الأرباح أو فقدان البيانات الناتج عن استخدام الخدمة أو تعذّر استخدامها.'] },
    { heading: 'إنهاء حسابك', body: ['يمكنك حذف حسابك في أي وقت من صفحة الإعدادات. ويحق لنا إغلاق الحسابات المخالفة لهذه الشروط، مع إبلاغك بالسبب متى أمكن ذلك.'] },
    { heading: 'التعديلات', body: ['إذا عدّلنا هذه الشروط تعديلًا جوهريًا، فسنبلغك بالبريد الإلكتروني أو داخل التطبيق قبل سريان التعديل.'] },
  ],
}
