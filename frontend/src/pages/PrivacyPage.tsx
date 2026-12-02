import { LegalDocument } from '../components/LegalDocument'
import { privacyAr, privacyEn } from './legal/privacy'

export default function PrivacyPage() {
  return <LegalDocument en={privacyEn} ar={privacyAr} />
}
