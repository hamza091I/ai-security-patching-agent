// Browser smoke test: opens the real app and walks the main flows in English and Arabic.
// Run against a running server:  BASE=http://127.0.0.1:8000 DEMO_EMAIL=... DEMO_PASSWORD=... node e2e/smoke.mjs
import { createRequire } from 'node:module'

// require() also finds a globally installed Playwright (CI installs it on the fly).
const { chromium } = createRequire(import.meta.url)('playwright')

const BASE = process.env.BASE || 'http://127.0.0.1:8000'
const EMAIL = process.env.DEMO_EMAIL
const PASSWORD = process.env.DEMO_PASSWORD
const steps = []
const check = (ok, what) => { steps.push(`${ok ? 'ok  ' : 'FAIL'} ${what}`); if (!ok) throw new Error(what) }

const browser = await chromium.launch()
const page = await browser.newPage({ viewport: { width: 1280, height: 860 } })
const errors = []
page.on('pageerror', (e) => errors.push(String(e)))
try {
  await page.goto(`${BASE}/`)
  await page.waitForURL('**/signup'); check(true, 'first visit lands on sign up')

  const email = `e2e${Date.now()}@example.com`
  await page.fill('input[name=name]', 'Test Person'); await page.fill('input[name=email]', email)
  await page.fill('input[name=password]', 'Correct-Horse-42!')
  await page.click('button[type=submit]')
  await page.waitForURL('**/check-email'); check(true, 'new accounts must confirm their email')
  await page.goto(`${BASE}/app`); await page.waitForURL('**/check-email'); check(true, 'the app stays locked until confirmed')
  await page.click('text=Sign out and start over'); await page.waitForURL('**/login')

  await page.fill('input[name=email]', EMAIL); await page.fill('input[name=password]', PASSWORD)
  await page.click('button[type=submit]'); await page.waitForURL('**/app', { timeout: 15000 }); check(true, 'confirmed account signs in')

  await page.goto(`${BASE}/app/scan`); await page.click('aside button.btn-primary')
  await page.waitForSelector('.finding', { timeout: 30000 })
  check(await page.locator('.finding').count() > 3, 'scanning the Python sample finds problems')
  await page.click('.finding-head >> nth=0')
  check(await page.locator('.patch').count() > 0, 'a finding shows its patch')

  await page.goto(`${BASE}/app/findings`); await page.waitForSelector('.finding-row'); check(true, 'findings list loads')

  await page.click('.topbar button:has-text("العربية")')
  check((await page.getAttribute('html', 'dir')) === 'rtl', 'Arabic switches the page to right-to-left')
  check(await page.locator('h1', { hasText: 'الثغرات' }).count() === 1, 'page title is translated')
  for (const path of ['/app', '/app/engines', '/about', '/terms', '/privacy', '/contact']) {
    await page.goto(`${BASE}${path}`); await page.waitForLoadState('networkidle')
    check((await page.locator('main, #main').count()) > 0, `opens ${path} in Arabic`)
  }
  // Scroll animations must never leave content hidden.
  await page.goto(`${BASE}/about`); await page.waitForLoadState('networkidle')
  if (process.env.CHECK_GSAP === '1') {
    check(await page.evaluate(() => Boolean(window.gsap && window.ScrollTrigger)), 'GSAP loads from cdnjs (integrity hash matches)')
  }
  await page.evaluate(async () => { for (let y = 0; y <= document.body.scrollHeight; y += 300) { window.scrollTo(0, y); await new Promise((r) => setTimeout(r, 100)) } })
  await page.waitForTimeout(1200)
  const hidden = await page.evaluate(() => [...document.querySelectorAll('.flip, .panel, .stat')].filter((el) => getComputedStyle(el).opacity !== '1').length)
  check(hidden === 0, `everything is visible after scrolling (${hidden} still hidden)`)
  check(errors.length === 0, `no JavaScript errors (${errors.join(' | ')})`)
} finally {
  console.log(steps.join('\n'))
  await browser.close()
}
