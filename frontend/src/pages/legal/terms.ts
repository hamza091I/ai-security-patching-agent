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
  intro: 'هاي الشروط بتشرح قواعد استخدام ترميم. لما تعمل حساب يعني إنك موافق عليها. اقرأها، كتبناها قصيرة وواضحة.',
  sections: [
    { heading: 'شو هو ترميم', body: ['ترميم بيفحص الكود وملفات الإعدادات عشان يلاقي مشاكل أمنية، بيشرحها، وبيقترح إصلاحات. الإصلاحات المقترحة مجرد اقتراحات: ما بيتطبق إشي على كودك إلا إذا شخص من فريقك وافق عليه.'] },
    { heading: 'حسابك', body: ['لازم تستخدم إيميل حقيقي وتأكّده. حافظ على كلمة السر وفعّل التحقق بخطوتين. أنت مسؤول عن أي إشي بصير من حسابك.', 'اللي بينشئ مساحة العمل هو مالكها، وهو اللي بيقرر مين ينضم وشو دور كل شخص.'] },
    { heading: 'الكود اللي بتفحصه', body: ['افحص بس كود إنت مالكه أو مسموحلك تفحصه. ممنوع تستخدم ترميم للهجوم على أنظمة غيرك.', 'كل حقوق الكود إلك. إنت بتعطينا إذن نخزّنه ونعالجه بس عشان نقدّملك الخدمة.'] },
    { heading: 'الاستخدام العادل', body: ['ممنوع تحاول تخرّب الخدمة أو تضغط عليها أو تتجاوز حدودها أو حمايتها. ممنوع تبيع الوصول للخدمة بدون اتفاق مكتوب معنا. ممكن نوقف أو نحدّ الحسابات اللي بتعرّض الخدمة أو الزبائن الثانيين للخطر.'] },
    { heading: 'ما في ضمان إنه نلاقي كل إشي', body: ['الفحص الأمني بيقلل الخطر بس ما بيقدر يلاقي كل مشكلة، وبعض النتائج ممكن تكون إنذار كاذب. راجع الإصلاحات المقترحة واختبرها قبل ما تنشرها. ترميم بيتقدّم "كما هو".'] },
    { heading: 'المسؤولية', body: ['بالحد اللي بيسمح فيه القانون، ترميم مش مسؤول عن الخسائر غير المباشرة أو الأرباح الضايعة أو فقدان البيانات الناتج عن استخدام الخدمة أو عدم القدرة على استخدامها.'] },
    { heading: 'إنهاء حسابك', body: ['بتقدر تحذف حسابك بأي وقت من الإعدادات. ممكن نسكّر حسابات بتخالف هاي الشروط، وبنحكيلك السبب لما نقدر.'] },
    { heading: 'التعديلات', body: ['إذا غيّرنا هاي الشروط تغيير مهم، بنبلّغك بالإيميل أو جوّا التطبيق قبل ما يصير التغيير ساري.'] },
  ],
}
