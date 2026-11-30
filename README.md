# Pascal Webinars: pages for pascalailabs.com

New **Webinars** section for the live site, built in the new design system (same patterns as live `/events`, `/events/hong-kong-2026` and the homepage FAQ).

**Preview:** https://pascal-webinar-preview.vercel.app/webinars
**Needed live by:** Tuesday 1 December 2026, 1:00 pm IST

This repo is a static mock-up of the live site. It uses the live Tailwind CSS bundles, fonts, nav and footer, so the markup can be ported into the Next.js app class for class.

## What needs to go live

1. **Nav, Resources menu:** add `Webinars` → `/webinars` after `Events`, on desktop and mobile.
2. **Top banner:** replace "Pascal AI x Eagle Alpha — Live Webinar / Get Access →" with
   `Pascal AI x Kotak Investment Banking — Webinar / Watch Now →`, linking to `/webinars/building-an-ai-ready-investment-bank`. The markup is the same as the live banner; only the copy and link change.
3. **`/webinars` hub page:** dark hero, three on-demand cards (Kotak IB, Eagle Alpha, GenAI), CTA band, FAQ.
   - The Eagle Alpha and GenAI cards currently link to `/news`, because the live `/webinar/<id>` route returns 404. Point them at their real pages if those exist.
4. **`/webinars/building-an-ai-ready-investment-bank`:** in this order:
   1. hero
   2. video with a 5:15 free preview and a sign-up gate
   3. disclaimer
   4. about
   5. speakers
   6. 14 chapters
   7. sign-up form
   8. hosted by
   9. CTA
   10. FAQ

## Files

| Path | What it is |
|---|---|
| `site/webinars/index.html` | Built hub page (open this to copy markup) |
| `site/webinars/building-an-ai-ready-investment-bank/index.html` | Built Kotak webinar page |
| `build.py` | Generator. All copy (chapters, FAQs, disclaimer, card text) lives here |
| `_src/webinars.css` | The extra CSS these pages need (player, gate, chapters, banner, disclaimer) |
| `_src/webinar.js` | Preview, gate and sign-up logic |
| `_src/chrome.js` | Stand-in for the live React nav (dark/light swap, dropdowns, mobile menu, FAQ accordion). **Not needed in Next.js**, where the existing components do this |
| `_src/media/` | Video preview, poster, card images, speaker photos, logos |
| `_src/live/` | Copies of the live CSS, fonts and page HTML, used only for the mock-up |

Rebuild with `python3 build.py`. The output goes to `site/`.

## How the video gate works (`_src/webinar.js`)

- The player plays `kotak-ib-preview.mp4`, a 5:15 clip cut from 3:43.5–8:58.7 of the full recording. Its `data-preview-start="223.5"` and `data-preview-len="315"` attributes map chapter times onto the clip.
- When the preview ends, or a visitor clicks a locked chapter, the gate overlay shows and points to the sign-up form.
- The form posts JSON to **`/api/mail`** with `formType: "webinar_access_request"` and `webinar: "kotak-ib-ai-ready-investment-bank"`, plus name, email, organization and jobTitle, with reCAPTCHA v3. This is the same contract as the event and Academy forms.
  - **The backend needs to accept this formType** and send the recording link.
  - On any host other than pascalailabs.com, the form skips the POST and just unlocks.
- After sign-up, the unlock state is stored in `localStorage` (`pascal-webinar:kotak-ib-ai-ready-investment-bank`).
- **The full recording is not hosted yet.** `data-full-src=""` on the player is empty. The full 51-minute mp4 is about 700 MB, so it is not in this repo; I'll share it separately.
  - Once it's hosted (S3/CloudFront, Vimeo or similar), put the URL in `data-full-src`. The player then switches to the full video after sign-up.
  - Until then, people who sign up are told the recording is on its way by email.

## Notes for the port

- Some arbitrary Tailwind classes aren't in the current live build, so `_src/webinars.css` sets their values directly (for example the `#031B1E` video band and the `1152px` max width). In the Next.js repo the JIT build will generate them, and those overrides can be dropped.
- Below 768px, the live site's JS swaps some footer classes. `webinars.css` copies that with media queries. Not needed in Next.js.
- The preview site sends `X-Robots-Tag: noindex`. The live pages should be indexable, with the title/description in each page's `<head>` and the VideoObject JSON-LD.
