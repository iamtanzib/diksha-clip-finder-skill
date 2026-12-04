# diksha-clip-finder: Claude Code skill

Finds Shorts / Reels clips in a full episode of **The Quest with Diksha** and writes the clip list the way the editor and the client want it. It **learns from every episode**: which clips were kept, rejected, requested or performed. It stays in sync between a Windows PC and a Mac through this repo.

- **Input:** the episode's word-level transcript (JSON from the Srijon captioner, or an `.srt`).
- **Output 1:** a review doc for the editor (`SHORTS_REELS_CLIPS_<Guest>.md` + `.html` to paste into Google Docs). Each clip: title, duration, word-exact cut-point table, transcript. Nothing else.
- **Output 2:** after approval, the client doc (`<Guest> Clips.html`): only the picked clips, renumbered, same clean layout.
- **Not included:** editing the clips. That is the [diksha-clip](https://github.com/iamtanzib/diksha-clip-skill) skill.

---

## Install (once per computer)

You need [Claude Code](https://claude.com/claude-code), git and Python 3. The skill uses the Python standard library only.

**Windows (PowerShell):**
```powershell
git clone https://github.com/iamtanzib/diksha-clip-finder-skill "$HOME\.claude\skills\diksha-clip-finder"
```

**macOS (Terminal):**
```bash
git clone https://github.com/iamtanzib/diksha-clip-finder-skill ~/.claude/skills/diksha-clip-finder
```

Restart Claude Code. The skill shows up as `diksha-clip-finder`.

**Two rules:**
- Install with `git clone`, not by downloading a zip. A zip can't sync.
- To push lessons back from a device, that device needs GitHub access to this repo. Run once: `gh auth login`, then `gh auth setup-git`. Without it, the device still gets updates, but its own lessons stay local.

---

## Use it on a new episode

1. Open Claude Code in any folder.
2. Fill in [`FORM.md`](FORM.md) and paste it. The short version:
   ```
   /diksha-clip-finder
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
- **`log/learned.md` merges by union**, so lessons written on both devices on the same day are all kept.
- If you're offline or there's a conflict, sync never blocks the work. It prints `SYNC WARNING` and uses the local copy.
- To run it by hand: `python3 ~/.claude/skills/diksha-clip-finder/sync.py` (on Windows, `python`).

## How it learns

| File | What it holds | Who writes it |
|---|---|---|
| `data/episodes/NN-<guest>.md` | Every clip proposed for that episode and its status: `proposed` → `rejected-editor` / `rejected-client` / `client-request` / `client-doc` / `final-edit` / `posted`. Also the reason, and the episode's lessons | Claude, after each step |
| `log/learned.md` | The taste log: one dated line per signal from the editor or the client. It overrides the rules | Claude, append only |
| `SKILL.md` step 4 | The picking rules. A signal seen in 2 or more episodes gets promoted to a rule here, and a rule that keeps getting overruled is changed | Claude, with a note in its reply |

So each episode adds data, and repeated patterns become rules.

---

## The picking rules (summary)

- **10 clips plus 2–3 bonus.** Each one is either **Straight** (one range) or **Stitched** (2–4 pieces joined in any order).
- **Hook in the first 2–3 seconds**, then Hook → Value → Payoff. **30–90 seconds** long, and it has to make sense on its own and leave an open loop.
- **Nothing from the cold open or intro**, not even the main-body copy of those lines. The client's own requests are the exception.
- **What wins:** universal lessons, myth-busting with numbers, surprising before/afters, stories that end in a lesson, real back-and-forth with Diksha, and how the guest's company actually does it.
- **What loses:** clips that need setup, anecdotes with no lesson, the guest selling their own thing, and repeats of the same point.
- **Cut points come from word timings,** through `tools/transcript.py cut`. They are never typed from memory.

The full workflow is in [`SKILL.md`](SKILL.md).

## What's inside

```
SKILL.md                     the workflow Claude follows (sync → read → cold open → pick → cut → docs → record)
FORM.md                      the fill-in form for a new episode
sync.py                      PC ↔ Mac sync through this repo
tools/transcript.py          lines: episode as readable timed lines · cut: snap ranges to words, check lengths · selftest
tools/clips_html.py          clip doc .md → clean HTML for Google Docs (--keep 2,3,… for the client doc) · selftest
references/
  clip-doc-example.md        the clip doc layout (Shawn episode, approved 2026-12-05)
data/episodes/               one file per episode: every clip, its status and the lessons
log/learned.md               the taste log (append only, union merge)
```

## Tool by hand

```bash
python3 tools/transcript.py lines "episode.json" > episode_lines.txt
python3 tools/transcript.py cut "episode.json" 02:53.1-03:39.2 05:41.9-06:25
python3 tools/transcript.py selftest
python3 tools/clips_html.py selftest
```
