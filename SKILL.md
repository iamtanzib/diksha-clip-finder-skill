---
name: diksha-clip-finder
description: 'Find Shorts/Reels clips in a full episode transcript of "The Quest with Diksha" and write the clip list the way the editor (Tahjib) and the client want it: 10 clips (straight or stitched), hook first, nothing from the cold open, word-exact cut points, a review doc, then the client "clip document". Learns from every episode (which clips were kept, rejected or requested) and syncs between the editor''s Windows PC and Mac through GitHub. Use when the editor gives a new Diksha episode transcript and asks to find, pick, select or suggest clips/shorts/reels, swap clips in a list, make the client clip document, or report which clips were approved / went to edit. Building the edited clip itself is diksha-clip, not this.'
---

# Diksha clip finder

Picks the clips. It does not edit them (that is `diksha-clip` / `diksha-clip-stickman`).

`S` below is this skill's folder (`~/.claude/skills/diksha-clip-finder`), and `PY` is `python3` on macOS or `python` on Windows.
Every rule here comes from a past episode in `data/episodes/`. The editor's and the client's taste, newest last, is in `log/learned.md`.
**`log/learned.md` overrides this file.**

## 0. Sync first (first command of every session, one Bash call)

`(python3 ~/.claude/skills/diksha-clip-finder/sync.py 2>/dev/null || python ~/.claude/skills/diksha-clip-finder/sync.py)`

- `SKILL UPDATED`: the other device pushed new episodes or lessons. Say so in one line, then re-read `log/learned.md`.
- `SYNC WARNING`: mention it in one line and carry on with the local copy.

Then read `log/learned.md` and skim the `## Lessons` of every file in `data/episodes/`.

## 1. Inputs (the form)

The editor fills `FORM.md` (or says the same things in chat). Needed:
- **Transcript path.** Usually `srijon-word-transcript-v1` JSON with word timings. An `.srt` also works (cue-level timing only, so say cut points are approximate).
- **Guest:** name, role, company. Host is always Diksha.
- **Client requests:** time ranges the client already wants as clips. They are in the 10 and are never swapped out.
- **Output folder.** Default: the transcript's folder.
Optional: where the cold open ends, number of clips (default 10), and moments to avoid.
If the transcript path is missing, ask. Everything else: use the default and say so.

## 2. Read the episode once

```
PY S/tools/transcript.py lines "<transcript>" > "<out>/episode_lines.txt"
```
Read `episode_lines.txt` whole, once (about 12k tokens for 45 min). Do not open the raw JSON: it is 1 MB of word timings.
Note the speakers yourself: the transcript has no speaker labels. Diksha asks the questions and reacts ("Wow", "Got it").

## 3. Cold open = off-limits

The episode opens with a cold open (lines lifted from later in the episode), then Diksha's intro ("Welcome to The Quest" or similar, about 1–2 min in).
- Find where the intro ends.
- For every cold-open line, find where it is said again in the main body. That main-body moment is **off-limits too**, and so is anything nearby that refers back to it ("great take, but…").
- List every off-limits moment with its timestamp at the top of the review doc.
- Exception: a range the client asks for goes in even if it overlaps the cold open (Munawar 07:34–08:38).

## 4. Pick

Shortlist about 15 candidates, then keep the best 10 and 2–3 bonus clips.

**A clip must:**
- **Open on the hook in the first 2–3 seconds:** a bold claim, a number, a question or a contrarian line. Never open on context ("So yeah, um…"). If the best line comes late, move it to the front as piece A (Nastia "1K views, 5 clients" and "My mom, at 57, has ARR" both did this).
- **Follow Hook → Value → Payoff:** hook (2–3s), insight or story (20–60s), then a closing line that lands (5–10s).
- **Run 30–90 seconds.** Under 60s is safest for Reels. If it runs long, also give a shorter Reels cut.
- **Make sense alone.** It can't depend on a setup that isn't in the clip (the Munawar Clay Cup challenge failed on this).
- **Leave an open loop:** stop before the full "how", so people go to the episode.

**Straight or stitched.** Straight means one time range. Stitched means 2–4 pieces from anywhere in the episode, in any order, as long as it plays as one natural thought. Each piece starts and ends on a full sentence.

**What gets approved** (evidence in `data/episodes/`):
- A universal lesson anyone can use: a framework, a test, a tip. All 5 Munawar clips that went to the final edit were this.
- Myth-busting with a number ("Only 3% of views come from search", "$10K beats $10 million").
- A surprising number or a before/after ("1K views, 5 clients", "200 views a month → 1M in 28 days").
- A personal story with an arc that ends in a lesson ("How I got hired remote at an in-person company").
- Real back-and-forth with Diksha, such as a game or a quick "No." "No?" "No."
- How the guest's company actually does the thing the episode is about. The client asked for two of these herself.

**What got dropped or rejected:**
- A scenario that needs setup.
- A one-person anecdote with no lesson anyone can take away.
- The guest selling their own product or results, and anything that knocks Instagram Reels.
- Anything from the cold open.
- Two clips that make the same point. Keep the stronger one.

Spread the clips across the whole episode and across topics. Don't take five clips from one stretch.

## 5. Lock the cut points (always: never guess timestamps)

For every clip, run all its pieces in one call:
```
PY S/tools/transcript.py cut "<transcript>" 02:53.1-03:39.2 05:41.9-06:25
```
It snaps each range to word edges, prints the exact words and lengths, and flags any piece that starts or ends mid-sentence. It also flags a total outside 30–90s. Fix every flag, or say in the edit note why it's fine. The transcript text in the doc is the tool's output, lightly cleaned. Never write it from memory.

## 6. Output 1: the review doc (for the editor)

The editor pastes the doc into Google Docs, so it must be clean and simple (editor, 2026-12-05 Shawn). Only: clip title, duration, a parts table and the transcript. **No** header, sources, rules, off-limits list, hook text, why it works, edit notes or posting suggestions in the doc.

1. Write `<out>/SHORTS_REELS_CLIPS_<Guest>.md` in the exact layout of `references/clip-doc-example.md`:
   - `# <Guest> Clips`
   - per clip: `## Clip N — "title"`, then `**Type:** Straight / Stitched (n pieces) · **Length:** ~Xs`, then the table (`| Start | End |`, or `| Order | Start | End |` for stitched, decimal seconds), then `**Transcript:**` and one `>` line per piece (`**A:** …`), " — " between speakers.
   - bonus clips the same way, headed `## Bonus B1 — "title"` (always a table, even for one range).
2. Make the HTML the editor actually uses:
   ```
   PY S/tools/clips_html.py "<out>/SHORTS_REELS_CLIPS_<Guest>.md" "<out>/SHORTS_REELS_CLIPS_<Guest>.html"
   ```
   Open it (`open` on macOS, `start` on Windows). Never hand-write the HTML or restyle the tables: the tool's small fixed-width table is the approved look and doesn't break in Google Docs.
3. Put everything else **in the chat reply**, short: the off-limits list, soft overlaps, Reels-cut ideas, the 3 to post first, transcript errors to fix in captions.
4. If the editor pastes and gets bullets everywhere: their Doc cursor was in a bulleted list. Tell them Cmd/Ctrl+A then Cmd/Ctrl+Shift+8 in Docs.

Then record it (step 9) and stop. The editor reviews before anything goes to the client.

## 7. Revisions

The editor says things like "I don't like clip 2 and 9", "the client wants 5:08–5:55", or "here's the corrected transcript".
- Replace only what was named. Keep the clip numbers and the total.
- A corrected transcript means re-running `cut` for **every** clip, because the timings shift.
- Then record it (step 9).

## 8. Output 2: the client clip document

When the editor names the clips to send (e.g. "2, 3, 4, 6, 7, 8, 10"), make the client HTML from the same .md:
```
PY S/tools/clips_html.py "<out>/SHORTS_REELS_CLIPS_<Guest>.md" "<out>/<Guest> Clips.html" --keep 2,3,4,6,7,8,10
```
It keeps only those clips, renumbers them 1..n, drops the bonus clips, and uses the same clean layout and table. Open it. Nothing else goes in it.
A Premiere shorts-plan JSON is made only if the editor asks. It uses the `shorts-plan-v1` format from the Munawar episode (`munawar_shorts_plan.json`).
Then record it (step 9): the kept clips are `client-doc`, the rest `rejected-editor`.

## 9. Record and learn (after steps 6, 7 and 8, and whenever the editor reports results)

This is how the skill gets better with each episode. Do it every time. It costs a few small edits.

1. **Episode file:** `data/episodes/NN-<guest>.md`. NN is the next number. Copy the layout of `02-munawar.md`: a header with paths, then one table row per clip, including the rejected ones.
   - **Status values:** `proposed` → `rejected-editor` / `rejected-client` / `client-request` / `client-doc` / `final-edit` / `posted`. Add views after posting if the editor gives them.
   - **Note column:** the reason. Write the editor's own words when given, else "no reason given" plus your guess, labelled as a guess.
   - When the editor says later which clips went to edit, the client picked or performed, update the statuses. ("client picked 1, 3, 4" or "clip 5 got 50K views" count.)
2. **Lessons:** at the end of the episode file, add 1–3 lines under `## Lessons`: what this episode taught that the rules didn't already say.
3. **`log/learned.md`:** append one dated line per new taste signal, for example `- 2026-12-10 (Shawn): editor rejected X: reason`. Append only, never edit old lines: this file merges between devices.
4. **Promote to a rule:** when the same signal shows up in 2 or more episodes, add it to step 4 above as a short bullet that names the episodes. If an old rule keeps getting overruled, change or remove it, and say so in the reply.
5. **Sync:** run the step 0 command again, so the other device gets it.

## Cost

Read the episode once (step 2). Make one `cut` call per clip. Keep record edits small. Never use subagents. A new episode should take one session.
