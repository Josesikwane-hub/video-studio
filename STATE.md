# Project state (update this file at the end of every session)

Last updated: 2026-12-08 (evening)

## Who / what
- Owner GitHub: Josesikwane-hub (repo name: video-studio, public recommended)
- Channel 1: Glitch_Scenes (YouTube). Original glitch-horror stories, YouTube Shorts (vertical 1080x1920, ~45-55 s), 4 per week.
- Channel 2: kids' animated stories (NOT STARTED - needs: ages, characters, themes).
- Voice: Piper en_GB-alan-medium (male, low, calm), slowed and pitch-dropped in config.json.
  - LICENCE NOT YET CONFIRMED. Check the voice's licence before relying on it for a monetized channel.
  - Fallback voices to try: en_GB-northern_english_male-medium, en_US-ryan-high (change voice_download_base, the two filenames in render.yml, and voice_model in config.json).
- Owner posts the videos manually. Claude cannot log in to or post on social accounts.

## Colour system
- pink = needs the owner, glowing = Claude is editing, green = done/posted
- Set by the "status" field in each story .json. tracker.html is rebuilt by the render workflow.

## Stories
| id | status | notes |
|----|--------|-------|
| gs001_save_file | pink | First Short written. Render, review, post. |

## Done so far
- Render pipeline (render/render.py): typewriter text, RGB split, screen tears, flicker, scanlines, REC HUD, end card, Piper voice with pitch drop, echo on tense lines, static + hum bed.
- Silent test render checked locally (1080x1920, 24 fps, ~49 s).
- Project pushed to GitHub (Josesikwane-hub/video-studio, main). First workflow run passed all steps (voice download + render). Claude could not download the MP4, so voice quality is NOT yet judged by anyone - owner must listen.
- GitHub Actions workflow (manual "Run workflow" button) -> downloadable videos + tracker.html.

## NEXT STEPS
1. Owner downloads artifact 'videos-and-tracker' from the latest run in the Actions tab and watches gs001.
2. Owner reports back: how did the voice sound (too slow/fast, too deep, echo too much)? how does the look feel?
3. Tune look/voice from feedback.
4. Write stories 002-004 (week one), each with a different plot, title, description, tags.
5. Gather details for the kids' channel and build its template.
6. Keep uploads consistent (4/week). YPP targets: see README "Monetization notes".
