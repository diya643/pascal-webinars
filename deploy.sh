#!/bin/zsh
# Build and push the webinars pages to the personal Vercel preview (pascal-webinar-preview). / opens /webinars.
set -e
cd ${0:A:h}
python3 build.py
cat > site/vercel.json <<'JSON'
{
  "cleanUrls": true,
  "trailingSlash": false,
  "redirects": [{ "source": "/", "destination": "/webinars", "permanent": false }],
  "headers": [
    { "source": "/(.*)", "headers": [{ "key": "X-Robots-Tag", "value": "noindex, nofollow" }] },
    { "source": "/_next/static/(.*)", "headers": [{ "key": "Cache-Control", "value": "public, max-age=31536000, immutable" }] }
  ]
}
JSON
cd site
[ -d .vercel ] || vercel link --yes --project pascal-webinar-preview --scope ithinkmotomotolikesyou
vercel deploy --prod --yes
