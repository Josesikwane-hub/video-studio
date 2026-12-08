# Video Studio

Free video factory for **Glitch_Scenes** (and later the kids' channel).
You write or receive a small story file; GitHub turns it into a vertical MP4 with a voice and glitch effects. You download it and post it yourself.

## Folder map
- `channels/glitch_scenes/stories/` - one `.json` file per Short
- `render/render.py` - the video maker
- `render/build_tracker.py` - makes `tracker.html`
- `.github/workflows/render.yml` - the "Run workflow" button
- `config.json` - voice and speed settings
- `STATE.md` and `CONTINUE_PROMPT.txt` - for picking up in a new chat

---

## One-time setup (about 10 minutes)

### 1. Make the repository
1. Sign in at github.com.
2. Click the **+** (top right) > **New repository**.
3. Name: `video-studio`. Choose **Public**. Tick **Add a README file**. Click **Create repository**.

### 2. Unzip the project on your computer
Right-click `video-studio.zip` > **Extract All**. Open the extracted folder.

### 3. Upload the main files
1. In your repository click **Add file** > **Upload files**.
2. Drag in these from the extracted folder: the `channels` folder, the `render` folder, and the files `config.json`, `requirements.txt`, `STATE.md`, `CONTINUE_PROMPT.txt`, `README.md`.
3. Wait until all files are listed, then click **Commit changes**.
4. Check that the repo now shows `channels`, `render` and the files. If a folder is missing, repeat with that folder.

### 4. Add the workflow file (do this one by typing, because the folder name starts with a dot)
1. Click **Add file** > **Create new file**.
2. In the name box type exactly: `.github/workflows/render.yml` (typing each `/` creates the folders).
3. Open `render.yml` from the extracted folder (`.github` > `workflows`) in Notepad, copy everything, and paste it into the big box on GitHub.
4. Click **Commit changes** > **Commit changes**.

### 5. Turn on Actions (if asked)
Click the **Actions** tab. If you see a green button to enable workflows, click it.

---

## Make a video
1. Go to the **Actions** tab > click **Render videos** on the left.
2. Click **Run workflow** (right side). Leave the box on `all` (or paste a single story path), then click the green **Run workflow** button.
3. Wait 5-10 minutes. A yellow dot means running, a green tick means done, a red cross means a problem.
4. Click the finished run. Scroll to **Artifacts** at the bottom and download **videos-and-tracker**. Unzip it. You get your `.mp4` files and `tracker.html`.
5. Watch the video, then post it in YouTube Studio (Create > Upload videos). Use the `title`, `description` and `tags` from the story file.

If you get a red cross: open the failed run, click the red step, copy the last 20 lines of text, and paste them to Claude.

## Add a new story
1. Open the stories folder on GitHub > **Add file** > **Create new file**.
2. Name it like `002_title.json` and paste in a story (Claude writes these for you; the format is in `_TEMPLATE.json.txt`).
3. Commit, then run the workflow again.

## The tracker
Open `tracker.html` from the downloaded folder in your browser. Pink = needs you, glowing = Claude is editing, green = done. Change a story's `"status"` line to `"green"` after you post it (click the file on GitHub, then the pencil icon).

## Changing the voice
Edit `config.json`: `length_scale` (higher = slower), `pitch` (lower = deeper). To use a different Piper voice, change `voice_download_base` and the two voice file names in the workflow.

## If this chat stops
Open a new chat with Claude, paste the text in `CONTINUE_PROMPT.txt`, and attach `video-studio.zip`.

## Monetization notes (checked 8 Dec 2026; confirm in YouTube Studio)
- Early tier: 500 subscribers, 3 public uploads in 90 days, and 3,000 watch hours or 3 million Shorts views in 90 days.
- Ad revenue: 1,000 subscribers plus 4,000 watch hours or 10 million Shorts views in 90 days.
- From 1 Feb 2027 the ad-revenue bar for new creators rises (8,000 hours or 20 million Shorts views).
- Only public, engaged Shorts views count. Keep every story original.
- Check the licence of your chosen voice before relying on it for monetization.
