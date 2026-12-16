# AutumnMath
Requirements:
Python3

Installation command in terminal
pip3 install -r requirements.txt

Execute Program:
python3 AutumnMath.py

## HSA Receipts web app (`hsa_web/`)
A phone-first web app for saving HSA receipts to Google Drive, served at **peaccion.com/hsa/** and
**hsa.peaccion.com** (see `hsa_pages.py`). It's static HTML/JS: receipts are kept in the browser, read
with Tesseract.js in the browser, and uploaded straight to Google. The server never sees them.

On a phone, open the site in Safari → Share → **Add to Home Screen** so it opens like an app.

Setup (once):
1. Google Cloud Console (same project as the iPhone app) → Credentials → Create OAuth client ID →
   **Web application**. Authorized redirect URIs: `https://hsa.peaccion.com/` and `https://peaccion.com/hsa/`
   (www.peaccion.com/hsa/ redirects to peaccion.com/hsa/). Make sure the **Google Sheets API** is enabled too.
2. Put the client ID in `hsa_web/config.js`, and add a SHA-256 hash of each allowed Google account there.
3. For a second person using their own Google account ("Use a Folder Shared with You" in Settings): share the
   "HSA Receipts" folder with them in Drive, enable the **Google Picker API**, and create an **API key**
   restricted to the Google Picker API and the websites `https://peaccion.com/*`, `https://hsa.peaccion.com/*`
   and `https://docs.google.com/*`. Put it in `config.js` as `pickerApiKey`. If the sign-in setup is in Testing,
   add their account under Test users.
4. For hsa.peaccion.com: an `A` record for `hsa` → the server's IP, and the server's nginx/HTTPS
   certificate must include `hsa.peaccion.com`.

Tests: `python -m unittest tests.test_hsa_pages`, and open `tests/test_hsa_web.html` in Chrome.
