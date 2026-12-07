# New episode: clip finding form

Fill this in and paste it into Claude Code (or type `/clip-finder` and paste it after).
Only the first line is required. No client named, or a new one? Claude asks.

```
/clip-finder
Client:            <diksha / wwm / new client name>   (leave out and Claude asks)
Transcript:        E:\...\<episode> transcript.json
Guest:             <name>, <role> at <company>
Episode:           <short name, e.g. Shawn>
Client requests:   <e.g. 05:08-05:55, 07:34-08:38>   (or: none)
Cold open ends:    <mm:ss>                          (or: find it)
How many clips:    10                               (+2-3 bonus)
Output folder:     <folder>                         (or: next to the transcript)
Avoid:             <topics or moments you don't want> (or: none)
```

Then:
1. Claude writes `SHORTS_REELS_CLIPS_<Guest>.html` (the review doc, clean: title, duration, table, transcript). Review it.
2. Reply with changes: "drop clip 2 and 9", "client wants 12:10-13:05", "here is the corrected transcript: <path>".
3. When it's right, name the clips to send ("2, 3, 4, 6, 7, 8, 10"). You get `<Guest> Clips.html`: only those clips, renumbered, ready to paste into Google Docs.
4. Later, report results so the skill learns. For example:
   - "client picked 1, 3, 4, 6, 8 for edit"
   - "clip 5 got 50K views"
   - "client didn't like clip 7: too salesy"

   Claude records them in that client's `profiles/<client>/` folder (never in another client's), and your PC and Mac both get the update.
