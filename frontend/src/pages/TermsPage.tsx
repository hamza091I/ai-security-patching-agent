import { LegalDocument } from '../components/LegalDocument'
import { termsAr, termsEn } from './legal/terms'

export default function TermsPage() {
  return <LegalDocument en={termsEn} ar={termsAr} />
}
