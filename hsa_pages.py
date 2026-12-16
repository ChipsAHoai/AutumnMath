"""HSA Receipts: the web app, plus its home page and privacy policy.

- The web app (the hsa_web folder) is served at /hsa/, and at the root of hsa.peaccion.com.
- Google requires the home page and privacy policy before the app's Google sign-in can be put
  "In production". They're plain HTML (not NiceGUI pages) so they load fast and Google can read them.
"""
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles

WEB_DIR = Path(__file__).resolve().parent / "hsa_web"
SUBDOMAIN = "hsa."  # hsa.peaccion.com shows the app at its root

STYLE = """
body{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;max-width:720px;
margin:40px auto;padding:0 20px;line-height:1.6;color:#1f2937}
h1{color:#0B6E69}h2{margin-top:1.8em;color:#0B3B36}a{color:#0E8A5F}code{background:#f1f5f9;padding:1px 4px;border-radius:4px}
"""


def _page(title: str, body: str) -> str:
    return (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width, initial-scale=1">'
            f'<title>{title}</title><style>{STYLE}</style></head><body>{body}</body></html>')


HOME = _page("HSA Receipts", """
<h1>HSA Receipts</h1>
<p>HSA Receipts is a private app for one household, on the web and on iPhone. It scans Health Savings
Account receipts, reads the provider, amount and date on the device, and saves them as PDFs in the owner's
own Google Drive, in a folder for each year, with a Google Sheet log.</p>
<p>It isn't available to the public.</p>
<p><a href="/hsa-receipts/privacy">Privacy policy</a></p>
""")

PRIVACY = _page("HSA Receipts – Privacy Policy", """
<h1>HSA Receipts – Privacy Policy</h1>
<p><em>Last updated: December 15, 2026</em></p>
<p>HSA Receipts is a private app for one household, used in a web browser and on iPhone. It is used only by
its owners to keep track of their own Health Savings Account receipts.</p>

<h2>What the app does with your data</h2>
<ul>
<li><strong>Receipt photos and details</strong> (provider, amount, date, category, notes) are saved on your
device (in the app, or in your web browser's storage) and uploaded to <strong>your own Google Drive</strong>.</li>
<li>The app reads the text on the receipt <strong>on your device</strong>: the iPhone app uses Apple's built-in
text recognition, and the web app uses the open-source Tesseract.js reader, which runs in your browser.
Receipt images are not sent anywhere else to be read.</li>
<li>The app keeps a receipt log in a Google Sheet in your own Google Drive.</li>
</ul>

<h2>Google account access</h2>
<ul>
<li>The app asks only for the <code>drive.file</code> permission. It can see and change <strong>only the files
and folders it creates</strong>. It cannot see anything else in your Google Drive.</li>
<li>The app uses your Google sign-in only to upload, list and download those files.</li>
<li>The app's use of information received from Google APIs follows the
<a href="https://developers.google.com/terms/api-services-user-data-policy">Google API Services User Data Policy</a>,
including the Limited Use requirements.</li>
</ul>

<h2>What the app does not do</h2>
<ul>
<li>Its servers never receive your receipts or Google data. The web page is delivered from peaccion.com,
but your receipts go only between your device and Google.</li>
<li>It has no analytics, tracking or ads.</li>
<li>It does not sell or share your data with anyone.</li>
<li>It does not use Google data for anything except the features above.</li>
</ul>

<h2>Deleting your data</h2>
<ul>
<li>Delete a receipt in the app to remove it from your device.</li>
<li>Delete the "HSA Receipts" folder in Google Drive to remove the uploaded copies.</li>
<li>You can remove the app's access at any time at
<a href="https://myaccount.google.com/permissions">myaccount.google.com/permissions</a>.</li>
</ul>

<h2>Contact</h2>
<p>Use the support email shown on the app's Google sign-in screen.</p>
""")


def register(app: FastAPI) -> None:
    @app.middleware("http")
    async def hsa_subdomain(request: Request, call_next):
        """hsa.peaccion.com/... is served from /hsa/..., and its /privacy is the privacy policy."""
        host = request.headers.get("host", "").lower()
        path = request.scope["path"]
        if host.startswith("www.") and (path == "/hsa" or path.startswith("/hsa/")):
            # Google sign-in only returns to registered addresses, and the app's saved receipts belong to
            # one address, so the app lives at peaccion.com/hsa/ without www.
            query = request.url.query
            return RedirectResponse(f"https://{host[4:]}{path}" + (f"?{query}" if query else ""), status_code=301)
        if host.startswith(SUBDOMAIN) and not path.startswith(("/hsa/", "/hsa-receipts")):
            new = "/hsa-receipts/privacy" if path.rstrip("/") == "/privacy" else "/hsa" + path
            request.scope["path"] = new
            request.scope["raw_path"] = new.encode()
        response = await call_next(request)
        if request.scope["path"].startswith("/hsa/"):
            # Phones check for a newer version every time (the app also works offline through its service worker).
            response.headers["Cache-Control"] = "no-cache"
            response.headers["X-Content-Type-Options"] = "nosniff"
            response.headers["Referrer-Policy"] = "no-referrer"
        return response

    @app.get("/hsa", include_in_schema=False)
    def hsa_app_slash() -> RedirectResponse:
        return RedirectResponse("/hsa/")

    app.mount("/hsa/", StaticFiles(directory=WEB_DIR, html=True), name="hsa_web")

    @app.get("/hsa-receipts", response_class=HTMLResponse, include_in_schema=False)
    def hsa_home() -> str:
        return HOME

    @app.get("/hsa-receipts/privacy", response_class=HTMLResponse, include_in_schema=False)
    def hsa_privacy() -> str:
        return PRIVACY
