# Editor log: how Tahjib works, for every client (append only, newest last; overrides SKILL.md)

Only signals about the editor's own way of working (doc format, cold-open handling, delivery) go here. A client's taste goes in that client's `profiles/<client>/learned.md`. Union merge between devices: never edit old lines, add a correcting line.

- 2026-10-26 (Munawar): editor: "dont take anything that is used in the cold open / intro", including the main-body copy of those lines.
- 2026-12-05 (Shawn): editor kept clips 2,3,4,6,7,8,10 for the client; kept all 3 intro-VO soft overlaps (4, 7, 8): host intro VO facts are OK, only lifted cold-open lines are off-limits.
- 2026-12-05 (Shawn): editor wants the client doc as plain HTML to paste into Google Docs: headings, a divider per clip, duration, a small fixed-width Order/Start/End table, transcript; nothing else.
- 2026-12-05 (Shawn): editor: docs must be clean and simple: only title, duration, parts table, transcript; no hook text, why, edit notes, sources. Delivered as HTML via tools/clips_html.py (approved small fixed-width table); notes go in chat.
- 2026-12-20 (James): editor: "no prob you can use lines used in cold opens": cold-open lines are allowed as clips on James. Not stated whether this holds for every episode, so ask on the next one.
- 2026-12-20 (James): after the editor picks clips, put the approved ones in their own list and leave them as they were, changing only what was asked. New suggestions go in a separate list and must be new moments, not reworked versions of clips already passed over.
