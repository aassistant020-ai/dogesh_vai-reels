# Dogesh ops notes (2026-12-23 audit)

## Schedule: OFF (Alex-er siddhanto)

Alex animated sample pass na kora porjonto Daily Dogesh Bhai Reel workflow
disabled. Sample pass hole: workflow animated pipeline-e switch + enable.
Cron thik kora ache: 37 14 UTC = 20:07 IST start, ~20:30 upload.

## ⚠️ OAuth token expiry ~2026-12-30

Google Cloud app "n8n youtube" / client dogesh-bhai-web ekhono **Testing**
mode-e, tai refresh token ~7 dine expire hoy (Dogesh + Rocky dutotei).
Expire hole upload fail korbe (invalid_grant).
Permanent fix (Alex secure step): Branding-e homepage + privacy policy URL
diye app **Publish** kora, tarpor notun refresh token (youtube.upload +
youtube.force-ssl scope shoho) niye GitHub secret-e bosano.
Na hole proti soptahe token regenerate korte hobe.

## Thumbnail scope (403)

Upload-er por thumbnails/set 403 dichhe: ekhonkar refresh token-e shudhu
youtube.upload scope ache, thumbnail-er jonno youtube.force-ssl lagbe.
Ekhon: thumbnail.jpg artifact-e thake, Studio theke manually bosano jay.
Permanent: force-ssl shoho notun token (uporer OAuth fix-er sathei hobe).
Code best-effort — thumbnail fail hole video upload atkay na,
thumbnail_status.json-e result lekha thake.

## Placeholder scene bondho

Image API fail hole: 6x retry (flux/turbo, seed bodle) → second pass retry →
tao fail hole ager/porer real scene reuse. Gradient placeholder shudhu
--placeholder dry-run-e. Ektao real image na ele render abort (bhul video
upload howar cheye upload na howa bhalo).

## Voice verify plan

edge-tts Hindi (Madhur/Swara, per-character rate/pitch) GitHub runner-e
cholbe bole code-e primary; local-e SSL block. Prothom scheduled/manual
run-er log-e "TTS" line check kore verify korte hobe voice sotti eseche
kina. TTS 3x retry-r por fail hole render abort (silent video jabe na).

## Instagram daily upload plan (connect pending)

Alex Instagram connect korle:
1. Muse connector diye account verify (username confirm).
2. Dogesh daily video (YouTube-er ek-i file) Reel hisebe post:
   caption = title + moral + hashtag, cover = thumbnail.jpg.
3. Route A (sohoj): Muse scheduled check — run seshe artifact/release theke
   video niye instagram-cli post-feed. Route B: workflow-te IG Graph API
   step (IG_ACCESS_TOKEN + IG_USER_ID secret, public video_url lagbe —
   GitHub Release asset). Route A age, karon secret/token Alex-ke dite
   hobe na; daily approval lagle Alex-ke jiggesh korte hobe.
4. Prothom post Alex-er approval niye, tarpor daily auto.
Ekhon IG secret set nei, workflow IG step skipped rakha ache.
