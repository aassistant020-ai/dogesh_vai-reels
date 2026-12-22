# Dogesh Bhai — YouTube Shorts Auto-Upload Setup (Benglish Guide)

Alex, system ready ache: protidin video machine reel banabe, tarpor
YouTube Shorts-e auto-upload korbe. Kintu 3-ta secure jinish sudhu tumi
korte parbe (tomar Google/YouTube account bole). Segulo sesh holei
kal theke daily upload shuru hobe. Password/token chat-e dio na.

Schedule: protidin **IST raat 8:30** (UTC 15:00) auto-run.

---

## Step 1 — Google Cloud project + YouTube API on koro (5 min)

1. https://console.cloud.google.com kholo, YouTube channel-er Google
   account diye login koro.
2. Upor-e project dropdown → **New Project** → naam dao `dogesh-reels` → Create.
3. Search bar-e lekho **YouTube Data API v3** → kholo → **Enable** chap dao.

## Step 2 — OAuth consent screen (3 min)

1. Left menu: **APIs & Services → OAuth consent screen**
2. User type: **External** → Create.
3. App name: `Dogesh Reels`, support email: tomar email → Save and Continue
   (baki page gulo skip kore sesh porjonto jao).
4. **Audience / Test users** page-e giye **Add users** → tomar nijer
   Google email-ta add koro. (Eta na korle login-e "access blocked" asbe.)

⚠️ Ekta sotti kotha: app "Testing" mode-e thakle refresh token
**7 din por expire** hoye jete pare, ar YouTube unverified API project-er
upload **private** kore dite pare. Public + permanent korte hole pore
Google-er API verification/audit lagbe. Age test kore dekho video ashe
kina, tarpor verification-er step ami guide korbo.

## Step 3 — OAuth client banao (2 min)

1. **APIs & Services → Credentials → Create Credentials → OAuth client ID**
2. Application type: **Desktop app** → naam `dogesh` → Create.
3. **Client ID** ar **Client secret** dekhabe — copy kore rakho (share koro na).

## Step 4 — Refresh token banao (2 min, nijer computer-e)

Repo theke `scripts/get_youtube_token.py` file-ta computer-e niye chalao:

```
python scripts/get_youtube_token.py
```

- Client ID ar secret paste chaibe.
- Browser khulbe → YouTube channel-er account diye login → **Allow**.
- Terminal-e lomba **YT_REFRESH_TOKEN** dekhabe. Copy kore rakho.

Computer na thakle bolo — live browser-e login kore token bananor
onno upay ber korbo. Token chat-e pathio na.

## Step 5 — GitHub-e 3-ta secret bosao (2 min)

1. https://github.com/aassistant020-ai/dogesh_vai-reels kholo
2. **Settings → Secrets and variables → Actions → New repository secret**
3. Ek ek kore 3-ta add koro:
   - `YT_CLIENT_ID`
   - `YT_CLIENT_SECRET`
   - `YT_REFRESH_TOKEN`

## Step 6 — Workflow file update koro (2 min)

Amar GitHub App-er workflow file edit korar permission nei, tai eta
tomake GitHub website-e korte hobe — othoba live browser-e GitHub login
kore dile ami kore debo.

1. Repo-te `.github/workflows/daily-reel.yml` kholo → pencil (Edit) icon.
2. Purono sob content muche, Muse-er deoa fixed workflow file-er
   content paste koro.
3. **Commit changes** chap dao.

## Step 7 — Test run

Workflow update + secret bosano hoye gele amake bolo "hoye geche".
Ami check kore bolbo. Prothom test run (Actions → Daily Dogesh Bhai
Reel → Run workflow) tomar permission niyei hobe, karon seta asol
YouTube-e video post korbe.

---

## Ki ki auto hobe

- Protidin IST 8:30-te render (notun theme/message) → YouTube Shorts
  upload (title-e date + #Shorts) → Instagram-eo try korbe (optional,
  fail korle YouTube atkabe na).
- Video private dekhale bujhbe Google API verification baki ache —
  tokhon amake bolo, next step guide korbo.
- Kono din fail korle GitHub Actions-e lal cross dekhabe; amake bollei
  ami log dekhe fix korbo.
