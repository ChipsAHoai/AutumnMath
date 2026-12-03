"""Home page and privacy policy for the HSA Receipts iPhone app.

Google requires both links before the app's Google sign-in can be put "In production".
They're plain HTML (not NiceGUI pages) so they load fast and Google can read them.
"""
from fastapi import FastAPI
from fastapi.responses import HTMLResponse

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
<p>HSA Receipts is a private iPhone app for one household. It scans Health Savings Account receipts,
reads the provider, amount and date on the phone, and saves them as PDFs in the owner's own Google Drive,
in a folder for each year, with a Google Sheet log.</p>
<p>It isn't available in the App Store.</p>
<p><a href="/hsa-receipts/privacy">Privacy policy</a></p>
""")

PRIVACY = _page("HSA Receipts – Privacy Policy", """
<h1>HSA Receipts – Privacy Policy</h1>
<p><em>Last updated: December 3, 2026</em></p>
<p>HSA Receipts is a private iPhone app for one household. It is used only by its owners to keep track of
their own Health Savings Account receipts.</p>

<h2>What the app does with your data</h2>
<ul>
<li><strong>Receipt photos and details</strong> (provider, amount, date, category, notes) are saved on your
iPhone and uploaded to <strong>your own Google Drive</strong>.</li>
<li>The app reads the text on the receipt <strong>on your phone</strong>, using Apple's built-in text
recognition. Receipt images are not sent anywhere else to be read.</li>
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
<li>It has no servers of its own. Your data goes only between your iPhone and Google.</li>
<li>It has no analytics, tracking or ads.</li>
<li>It does not sell or share your data with anyone.</li>
<li>It does not use Google data for anything except the features above.</li>
</ul>

<h2>Deleting your data</h2>
<ul>
<li>Delete a receipt in the app to remove it from your phone.</li>
<li>Delete the "HSA Receipts" folder in Google Drive to remove the uploaded copies.</li>
<li>You can remove the app's access at any time at
<a href="https://myaccount.google.com/permissions">myaccount.google.com/permissions</a>.</li>
</ul>

<h2>Contact</h2>
<p>Use the support email shown on the app's Google sign-in screen.</p>
""")


def register(app: FastAPI) -> None:
    @app.get("/hsa-receipts", response_class=HTMLResponse, include_in_schema=False)
    def hsa_home() -> str:
        return HOME

    @app.get("/hsa-receipts/privacy", response_class=HTMLResponse, include_in_schema=False)
    def hsa_privacy() -> str:
        return PRIVACY
