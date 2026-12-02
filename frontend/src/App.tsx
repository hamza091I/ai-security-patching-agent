import { lazy, Suspense } from 'react'
import { Navigate, Route, Routes } from 'react-router'
import { AppShell } from './components/layout/AppShell'
import { RequireAuth } from './components/layout/RequireAuth'
import { SkeletonRows } from './components/ui/Bits'
import { useSession } from './data/session'
// The two pages every visitor lands on ship with the main bundle, so they download
// in parallel with React instead of after it (one less round trip on slow networks).
import Login from './pages/LoginPage'
import Signup from './pages/SignupPage'
import { usePageTitle } from './hooks/usePageTitle'

// Every page is its own JavaScript file, downloaded only when someone opens it.
const page = (load: () => Promise<{ default: React.ComponentType }>) => lazy(load)
const ForgotPassword = page(() => import('./pages/ForgotPasswordPage'))
const ResetPassword = page(() => import('./pages/ResetPasswordPage'))
const VerifyEmail = page(() => import('./pages/VerifyEmailPage'))
const CheckEmail = page(() => import('./pages/CheckEmailPage'))
const Terms = page(() => import('./pages/TermsPage'))
const Privacy = page(() => import('./pages/PrivacyPage'))
const Welcome = page(() => import('./pages/WelcomePage'))
const Onboarding = page(() => import('./pages/OnboardingPage'))
const About = page(() => import('./pages/AboutPage'))
const Contact = page(() => import('./pages/ContactPage'))
const NotFound = page(() => import('./pages/NotFoundPage'))
const Home = page(() => import('./pages/HomePage'))
const Scanner = page(() => import('./pages/ScannerPage'))
const Findings = page(() => import('./pages/FindingsPage'))
const Scans = page(() => import('./pages/ScansPage'))
const ScanDetail = page(() => import('./pages/ScanDetailPage'))
const Engines = page(() => import('./pages/EnginesPage'))
const Reviews = page(() => import('./pages/ReviewsPage'))
const Projects = page(() => import('./pages/ProjectsPage'))
const Integrations = page(() => import('./pages/IntegrationsPage'))
const Team = page(() => import('./pages/TeamPage'))
const ApiKeys = page(() => import('./pages/ApiKeysPage'))
const AuditLog = page(() => import('./pages/AuditLogPage'))
const Settings = page(() => import('./pages/SettingsPage'))

/** First visit goes to sign up; signed-in people go straight to their workspace. */
function Start() {
  const { data, isPending } = useSession()
  if (isPending) return null
  return <Navigate to={data?.authenticated ? '/app' : '/signup'} replace />
}

export function App() {
  usePageTitle()
  return (
    <Suspense fallback={<div className="page"><SkeletonRows rows={5} /></div>}>
      <Routes>
        <Route path="/" element={<Start />} />
        <Route path="/login" element={<Login />} />
        <Route path="/signup" element={<Signup />} />
        <Route path="/forgot-password" element={<ForgotPassword />} />
        <Route path="/reset-password" element={<ResetPassword />} />
        <Route path="/verify-email" element={<VerifyEmail />} />
        <Route path="/check-email" element={<CheckEmail />} />
        <Route path="/terms" element={<Terms />} />
        <Route path="/privacy" element={<Privacy />} />
        <Route path="/about" element={<About />} />
        <Route path="/contact" element={<Contact />} />
        <Route path="/welcome" element={<RequireAuth allowNoWorkspace><Welcome /></RequireAuth>} />
        <Route path="/onboarding" element={<RequireAuth allowNoWorkspace><Onboarding /></RequireAuth>} />
        <Route path="/app" element={<RequireAuth><AppShell /></RequireAuth>}>
          <Route index element={<Home />} />
          <Route path="scan" element={<Scanner />} />
          <Route path="findings" element={<Findings />} />
          <Route path="scans" element={<Scans />} />
          <Route path="scans/:id" element={<ScanDetail />} />
          <Route path="engines" element={<Engines />} />
          <Route path="reviews" element={<Reviews />} />
          <Route path="projects" element={<Projects />} />
          <Route path="integrations" element={<Integrations />} />
          <Route path="team" element={<Team />} />
          <Route path="keys" element={<ApiKeys />} />
          <Route path="audit" element={<AuditLog />} />
          <Route path="settings" element={<Settings />} />
        </Route>
        <Route path="*" element={<NotFound />} />
      </Routes>
    </Suspense>
  )
}
