# Put Tarmeem online (free) / نشر ترميم على الإنترنت (مجانًا)

You need about 15 minutes. Everything happens in the browser.

## 1. Gmail app password (so sign-up emails arrive)

1. Open https://myaccount.google.com and sign in as **tarmeem.official@gmail.com**.
2. Left menu: **Security**. Turn on **2-Step Verification** if it is off.
3. In the search box at the top type **App passwords** and open it.
4. Name it `Tarmeem`, press **Create**, copy the 16 letters. Keep them for step 2.

## 2. Render (hosting)

1. Open https://render.com and press **Get Started** then **GitHub**. Sign in with your GitHub account.
2. When GitHub asks what Render may see, choose **Only select repositories** and pick `ai-security-patching-agent`.
3. In Render: **New +** (top right) then **Blueprint**. Pick the `ai-security-patching-agent` repository.
4. Render shows 3 items (`tarmeem`, `tarmeem-redis`, `tarmeem-db`) and asks for 3 values:
   - `EMAIL_HOST_PASSWORD`: paste the 16 letters from step 1.
   - `DEMO_EMAIL`: your email (you can sign in with it right away).
   - `DEMO_PASSWORD`: a strong password, 12+ characters with capitals, numbers and a symbol.
5. Press **Apply**. The first build takes 5 to 10 minutes. When `tarmeem` says **Live**, open
   **https://tarmeem.onrender.com** (Render shows the exact link at the top of the service).
   If the name `tarmeem` is taken, Render adds a few letters (for example `tarmeem-6wm0.onrender.com`).
   That works without changes. If the demo account is missing, its password was too short: change
   `DEMO_PASSWORD` in the service's **Environment** tab and press **Save, rebuild, and deploy**.

## Free plan notes

- After 15 minutes without visitors the site sleeps; the next visit takes about a minute.
- The free database is deleted after 30 days. Upgrade it to **Basic** in Render before then to keep data.
- Every merge to `main` on GitHub updates the live site automatically.

## Later: your own domain (optional)

Buy the domain (for example `tarmeem.app`), add it in Render under `tarmeem` > **Settings** > **Custom Domains**,
and point it through Cloudflare. Add the domain to `DJANGO_ALLOWED_HOSTS` in Render's **Environment** tab.
