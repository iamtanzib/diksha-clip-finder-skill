---
name: clip-finder
description: 'Find Shorts/Reels clips in a full podcast episode transcript for any of the editor''s (Tahjib''s) clients, using a per-client profile (The Quest with Diksha, Where We Meet / Occasia, or a new client): 10 clips (straight or stitched), hook first, nothing from the cold open, word-exact cut points, a clean review doc, then the client "clip document". Each client has its own taste log and episode history, so one client''s choices never leak into another''s. Syncs between the editor''s Windows PC and Mac through GitHub. Use when the editor gives an episode transcript and asks to find, pick, select or suggest clips/shorts/reels (also "clip finder", "diksha clip finder", "find clips for <client>"), swap clips in a list, make the client clip document, or report which clips were approved / went to edit. Building the edited clip itself is diksha-clip / oc-clips etc., not this.'
---

# Clip finder

Picks the clips. It does not edit them.

`S` below is this skill's folder: the "Base directory for this skill" shown when it loads. `PY` is `python3` on macOS or `python` on Windows.
Rules live in three layers. A later layer overrides an earlier one:
1. this file: craft rules for every client;
2. `log/editor.md`: how the editor works, for every client (doc format, cold-open handling);
3. `profiles/<client>/profile.md` + `profiles/<client>/learned.md`: that client's show and taste.

**Client isolation:** in a session, read and write only the active client's profile folder. Never read another client's `learned.md` or episodes, and never apply one client's taste to another.

## 0. Sync first (first command of every session, one Bash call)

`(python3 "<S>/sync.py" 2>/dev/null || python "<S>/sync.py")`

- `SKILL UPDATED`: the other device pushed new episodes or lessons. Say so in one line.
- `SYNC WARNING`: mention it in one line and carry on with the local copy.

## 1. Pick the client profile (always before reading the transcript)

List the profiles: `ls "<S>/profiles"`. Each folder's `profile.md` has a **Slug** and an **Also called** line.

- **The editor named a client** and it matches a slug or an "Also called" name: use that profile. Say which in one line.
- **The editor named no client:** ask with AskUserQuestion. Never guess from the transcript path or the content. Options: each existing profile (show name + slug), plus "New client". If the path or content clearly points to one, put it first and mark it "(Recommended)", but still ask.
- **The named client matches no profile:** ask with AskUserQuestion whether it is a new client or another name for an existing one (list them). If it is another name, add it to that profile's "Also called" line.
- **New client:** ask for the profile details in one AskUserQuestion call where it fits (format, cold open), and in chat for the free-text ones. Needed: show name, host, format (how many people, online/studio), who approves, cold open (in the episode file / built separately / none), anything to avoid. Use defaults for what the editor skips (10 + 2–3 bonus clips, cold open "find it") and say so. Then create:
  - `profiles/<slug>/profile.md` from `references/profile-template.md` (slug: short, lowercase, no spaces);
  - `profiles/<slug>/learned.md` with the header line only (copy the header of an existing one, change the show name);
  - `profiles/<slug>/episodes/` (empty).

Then read `log/editor.md`, the profile's `profile.md` and `learned.md`, and skim the `## Lessons` of every file in that profile's `episodes/`.

## 2. Inputs (the form)

The editor fills `FORM.md` (or says the same things in chat). Needed:
- **Client** (step 1).
- **Transcript path.** Usually `srijon-word-transcript-v1` JSON with word timings. An `.srt` also works (cue-level timing only, so say cut points are approximate).
- **Guests:** names, roles. The host is in the profile.
- **Client requests:** time ranges the client already wants as clips. They are in the 10 and are never swapped out.
- **Output folder.** Default: the transcript's folder.
Optional: where the cold open ends, number of clips (default from the profile), and moments to avoid.
If the transcript path is missing, ask. Everything else: use the default and say so.

## 3. Read the episode once

```
PY S/tools/transcript.py lines "<transcript>" > "<out>/episode_lines.txt"
```
Read `episode_lines.txt` whole, once (about 12k tokens for 45 min). Do not open the raw JSON: it is 1 MB of word timings.
Note the speakers yourself: the transcript has no speaker labels. The profile says who the host is.

## 4. Cold open = off-limits

Where the cold open is depends on the profile: at the start of the episode file, or built separately with its lines listed elsewhere.
- Find every line the cold open lifts. If there are several cold-open versions, check the final build to see which lines it really uses.
- For every cold-open line, find where it is said in the main body. That main-body moment is **off-limits too**, and so is anything nearby that refers back to it ("great take, but…").
- A clip that sits next to a cold-open line but does not repeat it or refer back to it can go in as a **soft overlap**, flagged in the chat reply.
- Host intro voice-over facts are fine to clip; only lifted cold-open lines are off-limits (`log/editor.md`).
- Put the off-limits list, with timestamps, in the chat reply.
- Exception: a range the client asks for goes in even if it overlaps the cold open.

## 5. Pick

Shortlist about 15 candidates, then keep the best 10 and 2–3 bonus clips. What this client approves or drops is in the profile's **Taste** section and `learned.md`: apply it first.

**A clip must:**
- **Open on the hook in the first 2–3 seconds:** a bold claim, a number, a question or a contrarian line. Never open on context ("So yeah, um…"). If the best line comes late, move it to the front as piece A.
- **Follow Hook → Value → Payoff:** hook (2–3s), insight or story (20–60s), then a closing line that lands (5–10s).
- **Run 30–90 seconds.** Under 60s is safest for Reels. If it runs long, also give a shorter Reels cut.
- **Make sense alone.** It can't depend on a setup that isn't in the clip.
- **Leave an open loop:** stop before the full "how", so people go to the episode.

**Straight or stitched.** Straight means one time range. Stitched means 2–4 pieces from anywhere in the episode, in any order, as long as it plays as one natural thought. Each piece starts and ends on a full sentence.

**For every client:**
- Nothing from the cold open (step 4).
- No two clips that make the same point. Keep the stronger one.
- Spread the clips across the whole episode and across topics. Don't take five clips from one stretch.
- Nothing that knocks or undercuts the client's own business or product.

## 6. Lock the cut points (always: never guess timestamps)

For every clip, run all its pieces in one call:
```
PY S/tools/transcript.py cut "<transcript>" 02:53.1-03:39.2 05:41.9-06:25
```
It snaps each range to word edges, prints the exact words and lengths, and flags any piece that starts or ends mid-sentence. It also flags a total outside 30–90s. Fix every flag, or say in the chat reply why it's fine. On transcripts without punctuation it flags almost everything: check the edges against the word times instead. The transcript text in the doc is the tool's output, lightly cleaned. Never write it from memory.

## 7. Output 1: the review doc (for the editor)

The editor pastes the doc into Google Docs, so it must be clean and simple. Only: clip title, duration, a parts table and the transcript. **No** header, sources, rules, off-limits list, hook text, why it works, edit notes or posting suggestions in the doc.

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

Then record it (step 10) and stop. The editor reviews before anything goes to the client.

## 8. Revisions

The editor says things like "I don't like clip 2 and 9", "the client wants 5:08–5:55", or "here's the corrected transcript".
- Replace only what was named. Keep the clip numbers and the total.
- A corrected transcript means re-running `cut` for **every** clip, because the timings shift.
- Then record it (step 10).

## 9. Output 2: the client clip document

When the editor names the clips to send (e.g. "2, 3, 4, 6, 7, 8, 10"), make the client HTML from the same .md:
```
PY S/tools/clips_html.py "<out>/SHORTS_REELS_CLIPS_<Guest>.md" "<out>/<Guest> Clips.html" --keep 2,3,4,6,7,8,10
```
It keeps only those clips, renumbers them 1..n, drops the bonus clips, and uses the same clean layout and table. Open it. Nothing else goes in it.
To send a bonus clip too: copy the .md to a scratch file with that bonus heading renamed to the next clip number (`## Bonus B3 — ` → `## Clip 11 — `), and add that number to `--keep`.
A Premiere shorts-plan JSON is made only if the editor asks. It uses the `shorts-plan-v1` format (`munawar_shorts_plan.json`, Diksha episode 02).
Then record it (step 10): the kept clips are `client-doc`, the rest `rejected-editor`.

## 10. Record and learn (after steps 7, 8 and 9, and whenever the editor reports results)

This is how the skill gets better for each client. Do it every time. Write only inside the active client's profile, except for items 3 and 4 below.

1. **Episode file:** `profiles/<client>/episodes/NN-<guest>.md`. NN is the next number **in that profile**. Copy the layout of `profiles/diksha/episodes/02-munawar.md`: a header with paths, then one table row per clip, including the rejected ones.
   - **Status values:** `proposed` → `rejected-editor` / `rejected-client` / `client-request` / `client-doc` / `final-edit` / `posted`. Add views after posting if the editor gives them.
   - **Note column:** the reason. Write the editor's own words when given, else "no reason given" plus your guess, labelled as a guess.
   - When the editor says later which clips went to edit, the client picked or performed, update the statuses. ("client picked 1, 3, 4" or "clip 5 got 50K views" count.)
2. **Lessons:** at the end of the episode file, add 1–3 lines under `## Lessons`: what this episode taught that the profile didn't already say.
3. **Taste log:** append one dated line per new taste signal to `profiles/<client>/learned.md`, for example `- 2026-12-10 (Shawn): editor rejected X: reason`. A signal about the editor's own way of working (doc format, delivery, cold-open handling), true for every client, goes to `log/editor.md` instead. Append only, never edit old lines: these files merge between devices.
4. **Promote to a rule:**
   - When the same signal shows up in 2 or more episodes **of one client**, add it to that profile's **Taste** section, naming the episodes.
   - When the same signal shows up in 2 or more **different clients**, it is a craft rule: add it to step 5 above, naming the clients. Only then does a lesson cross between clients.
   - If an old rule keeps getting overruled, change or remove it, and say so in the reply.
5. **Sync:** run the step 0 command again, so the other device gets it.

## Cost

Read the episode once (step 3). Make one `cut` call per clip. Keep record edits small. Never use subagents. A new episode should take one session.
