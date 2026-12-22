# dogesh_vai-reels

Dogesh Bhai daily reel "video machine" — Blender diye 3D cartoon reel
auto-render kore Instagram-e upload kore.

## Video machine (scripts/render_dogesh.py) v2

- **Protidin alada reel:** date diye 7-ta colour theme (Sky Blue, Sunset,
  Mint, Grape, Sunny, Rose, Night) ar 7-ta message rotate hoy.
- **Dance animation:** hop, sway, dan haat wave, lej wag, kan flop,
  squash & stretch — 6 second, 24fps.
- **Scene:** gol stage podium, neon halo ring, floating confetti,
  3D title "DOGESH BHAI" + daily message + date.
- **Camera:** aste aste orbit + dolly, character-er dike takano.
- **Format:** 720x1280 (9:16), H.264 — Instagram Reels-er jonno.

### Local test

```bash
# Preview frame (PNG)
DOGESH_STILL=30 xvfb-run -a blender -b -P scripts/render_dogesh.py

# Quick choto render
DOGESH_FRAMES=24 DOGESH_RES_PCT=25 xvfb-run -a blender -b -P scripts/render_dogesh.py

# Onno din-er theme dekhte
DOGESH_DATE=2026-12-25 DOGESH_STILL=30 xvfb-run -a blender -b -P scripts/render_dogesh.py
```

## Upload (scripts/upload_instagram.py)

Instagram API local file ney na — rendered MP4 age public HTTPS URL
(GitHub Release asset) baniye tarpor container create → publish kore.
Repo Secrets-e `IG_ACCESS_TOKEN` ar `IG_USER_ID` lagbe (code-e kokhono na).
