# Layers public website

Guard pairing is paused in the public dashboard. For a local test, run
`python tools/build_staging.py ../guard-demo --emulator` with a fresh output path
outside this site. Keep the resulting dashboard off public hosting. The sibling
`layers/services/guard-sync/STAGING.md` describes the emulator setup, Windows
transport, Android profiles and test sequence. No legacy device records are imported.

Static product pages and the Firebase-powered Guard parent dashboard, hosted
under the existing `www.thelayersapp.com` domain.

## December 2026 product status

On December 17 the shared database was locked for Guard device paths and Classroom rooms. Keep guardPaused enabled until authenticated pairing and the replacement database are verified. The descriptions below cover normal operation.
Keep support and beta enquiries available. The dashboard groups devices by
child, handles requests and coordinates shared time while open. Chrome imports
reviewed domains manually. Background sync and remote policy remain disabled.
The October audit below is historical where it differs from that handoff.

## Start here: current product scope

Windows and Android are the active native application platforms. **Native Mac
apps are discontinued.** The owner has no Mac test devices and intends to
remove the old app folders; missing Mac source is not a reason to restore it
or add a Mac testing/release task. Mac browsers can still use the parent web
dashboard and supported browser extensions. Layers Talk is legacy compatibility
code, not an active offer.

See the [system guide](https://github.com/susume/layers/blob/main/docs/SYSTEM.md) and
[architecture](https://github.com/susume/layers/blob/main/docs/architecture.md) for Guard data flows and Firebase environments.
Use the [current system handoff](https://github.com/susume/layers/blob/main/docs/HANDOFF.md)
for repository ownership, active products, verification and outstanding work.
The [product audit](docs/product-audit-2026-10-03.md) records the website claims.

## Edit the current product pages

- `tools/build_site.py`: English content, shared page shell and navigation.
- `tools/localized_content.py`: Japanese, Chinese and Vietnamese summaries.
- `assets/tokens.css`: shared visual tokens and font.
- `assets/site.css` / `assets/site.js`: public-page layouts and enhancements.
- `assets/dashboard-theme.css`: dashboard appearance only.
- `src/product-demo.jsx` / `src/demo-state.mjs`: interactive React product
  walkthrough and isolated sample device state.
- `assets/product-demo.css`: device frames and platform-specific app previews.
- `src/teacher-demo.jsx` / `src/teacher-state.mjs`: interactive Windows Teacher
  toolbar over sample slides, with isolated timer and classroom state.
- `assets/teacher-demo.css`: source-matched native Teacher palette and layout.
- `src/browser-guard-demo.jsx` / `src/browser-guard-state.mjs`: extension Parent
  Controls, popup and sample browsing, with shared transient rules and alerts.
- `assets/browser-guard-demo.css`: extension-matched dark theme and browser frame.
- `content/articles/`: retained journal body/header content.
- `tools/refresh_supporting_pages.py`: journal generation, assistant prompt,
  access labels, sitemap, robots and extensionless localized aliases.

Generate after a content change:

```powershell
python tools/build_site.py
python tools/refresh_supporting_pages.py
```

The static deployment serves generated HTML and the checked-in React bundle
directly. After editing the demo, run `npm ci` then `npm run build:demo`; there is
no runtime CDN dependency or client-side JSX compiler. Firebase logic and
selectors remain in `dashboard.html`; the page builder does not rewrite them.

Preserve the interactive phone/laptop hero and app walkthrough on the home and
Guard Family pages when updating content. They share transient sample state and
never connect to Firebase, sign in, or issue real device commands. The parent web
preview follows `dashboard.html`, the Android Controller uses its dark purple
theme, and the Windows child window follows `windows_ui.py`.

The Teacher page has its own React bundle, loaded only on `teacher.html`.
Preserve its floating toolbar, tool windows and interactive slide annotation.
Captions, dictionary results, microphone levels and student connections use
sample data; timers and drawing work locally. It never records audio, sends
links to real students, or connects to classroom services. `build:demo` builds
all previews; generated bundles and their React licence files are committed.

Browser Guard loads its own React bundle only on `guard.html`. Its preview follows
`chrome_extension_home` and stays separate from Guard Family. Website rules,
per-site schedules, bedtime, scanning settings and alerts update sample browsing
and the popup. The sample PIN is 1234. Content examples are preclassified harmless
placeholders; no page scanning, Chrome permissions, system hardening, browsing
history, account or extension storage is accessed. Sample site visits never fetch
the entered domain. Preserve this interaction when editing the Browser Guard page.

## Preview and verify

Use Node.js 24.22.1 (selected by `.node-version`), or a patched version allowed
by `package.json`; `.npmrc` rejects installs on older runtimes. The October
2026 security baseline excludes Node 20 and
older Node 22/24/26 releases. If this site is built on Render, set its
`NODE_VERSION` to the patched version too: that variable overrides the file.
Rebuild the site to refresh the build environment's certificate store.

```powershell
python -m http.server 8765 --bind 127.0.0.1
python tools/check_site.py
node --test tests/*.test.mjs
```

The checker also accepts a Node executable as its first argument. Test mail
preparation locally; do not send a real test message or create a customer account
just to inspect the page.

Current content decisions and implementation evidence are recorded in
`docs/product-audit-2026-10-03.md`. Layers is running a closed beta: participants trial the apps free of charge
in return for honest feedback and testimonials. Enquiries go to
`contact@thelayersapp.com`; future prices are unpublished, and Windows/Android are the active child-app platforms. Do not
restore retired Mac offers or use a source version as proof of a public release.

`worker.js` is the separately deployed assistant Worker, not a GitHub Pages
backend or an email sender. If used, deploy it separately through its normal
Cloudflare workflow after updating its prompt.
