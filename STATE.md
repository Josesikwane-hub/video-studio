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

## Stories (Week 1; suggested posting order = number order)
| id | monster | status | notes |
|----|---------|--------|-------|
| gs001_save_file | The Long Man (ENTITY-02) | pink | Render, watch, post. |
| gs002_dock_light | The Tide (ENTITY-01) | pink | Render, watch, post. |
| gs003_channel_zero | Static (ENTITY-03) | pink | Render, watch, post. |
| gs004_look_up | The Crawler (ENTITY-04) | pink | Render, watch, post. |
Rotation rule: each week every monster appears once; never the same monster in two videos in a row. Week 2 should use a different order (e.g. 3,1,4,2).

## Done so far
- Render pipeline (render/render.py): typewriter text, RGB split, screen tears, flicker, scanlines, REC HUD, end card, Piper voice with pitch drop, echo on tense lines.
- v2 (owner said v1 was dull): animated pixel-art scenes per line (render/scenes.py: attic, console, screen, progress, clock, bedroom, popup, controller, eyes, corridor, rain, static) chosen with "scene" in each story line; procedural dark-ambient music (render/music.py) that builds with tension and dips under the voice. All original, generated in code.
- Silent test render checked locally (1080x1920, 24 fps, ~49 s).
- Project pushed to GitHub (Josesikwane-hub/video-studio, main). First workflow run passed all steps (voice download + render). Claude could not download the MP4, so voice quality is NOT yet judged by anyone - owner must listen.
- GitHub Actions workflow (manual "Run workflow" button) -> downloadable videos + tracker.html.

## Monster cast (drawn in render/monsters.py, details in channels/glitch_scenes/monsters.json)
- ENTITY-01 The Tide (scene "tide", based on owner's top video creature), ENTITY-02 The Long Man ("longman"), ENTITY-03 Static ("static_tv"), ENTITY-04 The Crawler ("crawler").
- Plan: each of the 4 videos a week features one monster in 1-2 lines near the end; rotate so none repeats back to back.
- Owner approved all four; The Tide was redesigned twice (v3 scarier: five eyes, ringed teeth, lightning reveal, extra arms) and owner asked for it scarier still; v3.1 pass done. Owner may later add their own photoreal creature images via a planned "image" option.

## NEXT STEPS
1. Owner downloads artifact 'videos-and-tracker' from the latest run in the Actions tab and watches gs001.
2. Owner reports back: how did the voice sound (too slow/fast, too deep, echo too much)? how does the look feel?
3. Tune look/voice from feedback (owner said v2 theme/voice/music is 'perfect').
3b. Owner reviews monster drawings; tweak any they dislike.
4. Write stories 002-004 (week one) using the monster rotation; each with a different plot, title, description, tags. Story 001 has no monster yet (could add one).
5. Gather details for the kids' channel and build its template.
6. Keep uploads consistent (4/week). YPP targets: see README "Monetization notes".

## Extra scenes added in week 1: lake (use scene_text "out" for dock light off), window, door.

## Kids' channel (started 2026-12-09; separate NEW YouTube account)
- Owner choices: toddlers 2-4, bright cartoon, horizontal videos, female cheerful voice, animal adventures + lessons + fantasy. CHANNEL NAME CHOSEN: Tiny Wiggle Tales.
- Five original characters (v2, extra cute, colours chosen for bright backgrounds) in kids/characters.py: MAIN: Tiny Wiggle (rainbow caterpillar mascot), plus Pip (duckling), Bo (bear cub), Luna (bunny), Fizz (fox). Details in channels/kids_stories/cast.json.
- NEXT: owner approves characters -> build kids renderer (1920x1080, backgrounds, character animation, warm music, female Piper voice - check licence) -> write week-1 stories.
- Owner is on a phone: consider making the workflow publish each MP4 as a direct download (GitHub Release) instead of a zip.
- Catchphrase approved by owner: 'Wiggle wiggle, giggle giggle!'. Owner approved the v2 characters. Voice still undecided: licences of Piper voices are mixed and must be checked per voice (see chat); options = verified Piper voice, owner/family recording, or paid TTS with explicit commercial terms. The same check applies to the Glitch_Scenes voice (en_GB-alan).
- Place chosen: Giggle Grove. Backgrounds in kids/backgrounds.py: meadow, leaf_home, pond, den, star_hill, path (1920x1080, animated clouds/sparkles/ripples/stars). Owner not yet shown a finished video. NEXT: kids renderer (kids/render_kids.py), cheerful music, week-1 stories, workflow update (voice + direct MP4 downloads via GitHub Release).


## Tiny Wiggle Tales pipeline (built)
- Renderer: kids/render_kids.py (1920x1080), music: kids/music_kids.py, config: kids_config.json.
- 4 week-one stories in channels/kids_stories/stories/ (001 Says Hello, 002 Bo Comes Out, 003 Fizz Slows Down, 004 Luna's Sleepy Stars, calm music).
- Test render with fake voice passed (story 1 = 101 s, audio matches video). Frames checked: pond, characters, subtitles OK.
- Workflow input `story`: all | glitch | kids | path. Results are published as a GitHub Release (tap each .mp4 to download on a phone).
- OPEN: kids voice is a placeholder (hfc_female); licence NOT verified. Either user picks/records voice. Glitch Alan licence also unverified.

## Voices update (kids)
- Kids now use Kokoro-82M (Apache-2.0) with one voice per character (kids_config.json "voices"): narrator af_heart, wiggle af_bella, pip af_kore, bo am_michael, luna bf_emma, fizz am_fenrir; pitch tweaked per character. Stories are dialogue ("voice" per line).
- Catchphrase "Wiggle wiggle, giggle giggle!" is Tiny Wiggle's voice with style "excited" (higher, faster, louder).
- Glitch_Scenes still uses Piper Alan (licence unverified) - could move to Kokoro (bm_george / bm_fable) too.
