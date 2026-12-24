# Dogesh Machine v2 — audit + develop (2026-12-24)

## Audit: ekhon ki ache
- `make_story_video.py` — AI scene image + camera movement (photo-scene).
  Alex 2026-12-23 reject koreche; workflow disabled ache. **Re-enable korle
  bhul style upload hobe.**
- `make_dogesh_animated.py` — flat 2D vector. Alex reject koreche.
- `render_dogesh.py` — Blender dance character. Purono style.
- `viral_plan.py` — 30-day calendar, hook/title/thumbnail formula. Bhalo, rakha holo.
- Upload: `upload_youtube.py` direct API, token Dogesh Bhai channel-er.
  OAuth app Testing, refresh token ~2026-12-30 expire.

## Sotyi kotha (sure kina)
GitHub Actions runner nije realistic acting-animal video banate pare na.
Salon sample-er moto video-r jonno video-generation provider lage
(API key, sadharonoto paid) othoba Muse scheduled video
(subscription / linked Instagram-Facebook). Free CI-te Blender/flat 2D
hobe, kintu seta Alex-er pass kora style na.

## Ja develop holo
- `scripts/dogesh_machine.py`: daily notun place + side character + script,
  Dogesh same-face lock prottek scene prompt-e, ek scene-e ek speaker,
  catchphrase, title/description/tags/pinned comment auto.
- Fail-closed gate: `VIDEO_GEN_API_KEY` na thakle render/upload bondho —
  substitute bhul style kokhono upload hobe na.
- Tests: daily novelty, face lock, one-speaker, gate.

## Chalu korte ja lagbe (Alex-er secure step)
1. Video provider-er API key GitHub secret `VIDEO_GEN_API_KEY` hisebe
   (paid hote pare — age dam confirm), othoba Instagram/Facebook link
   kore Muse scheduled video.
2. OAuth app publish (homepage + privacy URL) na hole token 30 Dec expire.
3. Provider lagle scene render step jog kore sample pass, tarpor schedule on.
