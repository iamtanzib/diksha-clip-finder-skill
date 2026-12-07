# clip-finder: Claude Code skill

Finds Shorts / Reels clips in a full podcast episode for any client (**The Quest with Diksha**, **Where We Meet / Occasia**, or a new one) and writes the clip list the way the editor and that client want it. Each client has a **profile** with its own taste log and episode history, so one client's choices never leak into another's. It **learns from every episode**: which clips were kept, rejected, requested or performed. It stays in sync between a Windows PC and a Mac through this repo.

- **Input:** the episode's word-level transcript (JSON from the Srijon captioner, or an `.srt`).
- **Output 1:** a review doc for the editor (`SHORTS_REELS_CLIPS_<Guest>.md` + `.html` to paste into Google Docs). Each clip: title, duration, word-exact cut-point table, transcript. Nothing else.
- **Output 2:** after approval, the client doc (`<Guest> Clips.html`): only the picked clips, renumbered, same clean layout.
- **Not included:** editing the clips. That is the editing skills (e.g. [diksha-clip](https://github.com/iamtanzib/diksha-clip-skill)).

---

## Install (once per computer)

You need [Claude Code](https://claude.com/claude-code), git and Python 3. The skill uses the Python standard library only.

**Windows (PowerShell):**
```powershell
git clone https://github.com/iamtanzib/diksha-clip-finder-skill "$HOME\.claude\skills\clip-finder"
```

**macOS (Terminal):**
```bash
git clone https://github.com/iamtanzib/diksha-clip-finder-skill ~/.claude/skills/clip-finder
```

Restart Claude Code. The skill shows up as `clip-finder`.

**Already installed under the old name?** Rename the folder once (the git link moves with it):
- Windows: `Rename-Item "$HOME\.claude\skills\diksha-clip-finder" clip-finder`
- macOS: `mv ~/.claude/skills/diksha-clip-finder ~/.claude/skills/clip-finder`

**Two rules:**
- Install with `git clone`, not by downloading a zip. A zip can't sync.
- To push lessons back from a device, that device needs GitHub access to this repo. Run once: `gh auth login`, then `gh auth setup-git`. Without it, the device still gets updates, but its own lessons stay local.

---

## Use it on a new episode

1. Open Claude Code in any folder.
2. Fill in [`FORM.md`](FORM.md) and paste it. The short version:
   ```
   /clip-finder
   Client:            diksha               (leave out and Claude asks)
   Transcript:        E:\Diksha Podcast\Episode 4\transcript.json
   Guest:             Name, Role at Company
   Client requests:   05:08-05:55          (or: none)
   ```
3. Review the doc it writes. Reply with changes, for example: "drop clip 2 and 9", "client wants 12:10–13:05", or "here is the corrected transcript".
4. Say **"make the client doc"** to get the client version.
5. Later, report what happened, for example: "client picked 1, 3, 4, 6, 8", "clip 5 got 50K views", or "client didn't like clip 7: too salesy". This is what the skill learns from.

---

## How it stays updated (PC ↔ Mac)

```
 PC session                         GitHub                         Mac session
 ──────────                         ──────                         ───────────
 sync.py (start) ── pull ────────── repo ◄───── push ── sync.py (after recording)
 find clips, record episode
 sync.py (after recording) ── push ►  repo  ── pull ─── sync.py (start)  → "SKILL UPDATED"
```

- **Every session starts with `sync.py`.** It commits local changes, pulls the other device's changes and pushes. If the other device sent something new, Claude starts with a "SKILL UPDATED" note.
- **After every list, revision or result, the skill records it and syncs again.**
- **Every taste log (`log/editor.md`, `profiles/*/learned.md`) merges by union**, so lessons written on both devices on the same day are all kept.
- If you're offline or there's a conflict, sync never blocks the work. It prints `SYNC WARNING` and uses the local copy.
- To run it by hand: `python3 ~/.claude/skills/clip-finder/sync.py` (on Windows, `python`).

## How it learns

| File | What it holds | Who writes it |
|---|---|---|
| `profiles/<client>/episodes/NN-<guest>.md` | Every clip proposed for that episode and its status: `proposed` → `rejected-editor` / `rejected-client` / `client-request` / `client-doc` / `final-edit` / `posted`. Also the reason, and the episode's lessons | Claude, after each step |
| `profiles/<client>/profile.md` | The show, host, format, what to avoid, and the client's **Taste** rules | Claude, when a client is added or a signal repeats in 2+ of its episodes |
| `profiles/<client>/learned.md` | That client's taste log: one dated line per signal. Overrides the rules for that client only | Claude, append only |
| `log/editor.md` | The editor's own way of working, true for every client (doc format, cold-open handling) | Claude, append only |
| `SKILL.md` step 5 | The craft rules for every client. A signal only gets promoted here when it shows up for 2 or more **different** clients | Claude, with a note in its reply |

So each episode adds data, and repeated patterns become rules.

---

## The picking rules (summary)

- **10 clips plus 2–3 bonus.** Each one is either **Straight** (one range) or **Stitched** (2–4 pieces joined in any order).
- **Hook in the first 2–3 seconds**, then Hook → Value → Payoff. **30–90 seconds** long, and it has to make sense on its own and leave an open loop.
- **Nothing from the cold open**, not even the main-body copy of those lines. The client's own requests are the exception.
- **What wins and loses is per client:** see each `profiles/<client>/profile.md`. Every client: no repeats of the same point, nothing that undercuts the client's own business.
- **Cut points come from word timings,** through `tools/transcript.py cut`. They are never typed from memory.

The full workflow is in [`SKILL.md`](SKILL.md).

## What's inside

```
SKILL.md                     the workflow Claude follows (sync → client profile → read → cold open → pick → cut → docs → record)
FORM.md                      the fill-in form for a new episode
sync.py                      PC ↔ Mac sync through this repo
tools/transcript.py          lines: episode as readable timed lines · cut: snap ranges to words, check lengths · selftest
tools/clips_html.py          clip doc .md → clean HTML for Google Docs (--keep 2,3,… for the client doc) · selftest
references/
  clip-doc-example.md        the clip doc layout (Shawn episode, approved 2026-12-05)
  profile-template.md        the starting profile for a new client
profiles/<client>/           one folder per client: profile.md, learned.md (taste log), episodes/
log/editor.md                the editor's own way of working, every client (append only, union merge)
```

## Tool by hand

```bash
python3 tools/transcript.py lines "episode.json" > episode_lines.txt
python3 tools/transcript.py cut "episode.json" 02:53.1-03:39.2 05:41.9-06:25
python3 tools/transcript.py selftest
python3 tools/clips_html.py selftest
```
