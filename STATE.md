# Project state (update this file at the end of every session)

Last updated: 2026-12-08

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
- Silent test render checked locally (1080x1920, 24 fps, ~49 s). Voice part is untested until the first GitHub run.
- GitHub Actions workflow (manual "Run workflow" button) -> downloadable videos + tracker.html.

## NEXT STEPS
1. Owner uploads project to GitHub and runs the workflow for gs001 (see README.md).
2. Owner reports back: did the render work? how did the voice sound? any errors (paste the red log text)?
3. Tune look/voice from feedback.
4. Write stories 002-004 (week one), each with a different plot, title, description, tags.
5. Gather details for the kids' channel and build its template.
6. Keep uploads consistent (4/week). YPP targets: see README "Monetization notes".
