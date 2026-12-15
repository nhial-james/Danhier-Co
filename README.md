# Danhier & Co. Consultants website

Website for **Danhier & Co. Consultants**, Juba, South Sudan (serving Kenya): health-IT, insurance case management and vetting, digital build, careers, proposals and policy.

Built on the Belgrade Webflow template (exported as static HTML/CSS/JS), with a small PHP handler for the forms.

## Contents

| Path | What it is |
|---|---|
| `index.html`, `about.html`, `services.html`, `who-we-serve.html`, `packages.html`, `contact.html`, `privacy-policy.html`, `terms-of-service.html`, `404.html` | Main pages |
| `services/` | 11 service pages |
| `who-we-serve/` | 10 sector pages |
| `packages/` | 11 package pages, each with an enquiry form |
| `css/belgrade.css` | Template styles plus Danhier brand additions |
| `js/fmc.js` | Site behaviour: forms, package filters, WhatsApp links, cookie notice |
| `api/` | PHP form handler (`contact.php`) and settings (`config.php`) |
| `_site_tools/` | Build scripts (Python). **Not part of the live site; do not upload it.** |

## Editing content

All copy lives in `_site_tools/content.py`. Replace the `[PLACEHOLDERS]`, then rebuild:

```
cd _site_tools
python build_images.py   # only if photos change (downloads from Pexels)
python build_site.py
```

## Deploying

1. Upload everything except `_site_tools/`, `README.md` and `.gitignore` to the web root of **PHP 8+ hosting**.
2. Edit `api/config.php`: `recipient` (where enquiries are emailed), `from_email` (an address on your domain) and `storage_dir` (private folder, outside the web root, for the enquiry CSV log).
3. Send a test enquiry and check the email arrives.

Photos: Pexels licence.
