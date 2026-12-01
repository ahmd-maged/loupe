# Loupe

A single-page magazine about design, technology, culture, creators and work.

- `index.html` is the whole English site: articles, styles, fonts and images are all inside it. No build step.
- `ar/index.html` is the Arabic site (right-to-left), served at `/ar/`. It is generated: after changing `index.html` or the translations in `tools/ar-content/`, run `python3 tools/build_ar.py`.
- The language button in the header switches between the two and keeps you on the same page.
- `supabase/migrations/` creates the `subscribers` table that stores newsletter sign-ups.
- Site settings (name, email, social links, Supabase URL and publishable key) are in the `SITE` object near the top of the script in `index.html`.

## Deploy

Vercel deploys this repository as a static site. Every push to `main` goes live.

## Newsletter sign-ups

Sign-ups are in the Supabase dashboard under Table Editor → `subscribers`.
Visitors can only add an address; reading the list needs your Supabase login.
