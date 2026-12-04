"""Transcript helper for diksha-clip-finder.

    python transcript.py lines <transcript>                 whole episode as compact "[mm:ss.s] text" lines
    python transcript.py cut <transcript> 02:53.1-03:39.2 [11:52-12:53.8 ...]
                                                            snap each range to word edges, print exact words,
                                                            per-piece and total length (one clip = all ranges given)
    python transcript.py selftest

Reads the srijon-word-transcript-v1 JSON (segments with word timings) or an .srt
(also when an .srt is saved with a .json name). Times: mm:ss, mm:ss.s or seconds.
"""
import json
import re
import sys


def load(path):
    """Return a list of words: (text, start, end). SRT cues count as one 'word' each."""
    raw = open(path, encoding="utf-8-sig").read()
    try:
        d = json.loads(raw)
    except ValueError:
        return srt_words(raw)
    segs = d["segments"] if isinstance(d, dict) else d
    out = []
    for s in segs:
        ws = [w for w in s.get("words", []) if "start" in w and "end" in w]
        if ws:
            out += [(w["word"].strip(), w["start"], w["end"]) for w in ws]
        else:  # segment without word timings: keep it as one block
            out.append((s["text"].strip(), s["start"], s["end"]))
    return out


def srt_words(raw):
    out = []
    for block in re.split(r"\n\s*\n", raw.strip()):
        m = re.search(r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)", block)
        if not m:
            continue
        g = [int(x) for x in m.groups()]
        a = g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000
        b = g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000
        text = " ".join(block[m.end():].split())
        if text:
            out.append((text, a, b))
    return out


def ts(t):
    return f"{int(t // 60):02d}:{t % 60:04.1f}"


def secs(s):
    p = s.split(":")
    return float(p[0]) * 60 + float(p[1]) if len(p) == 2 else float(p[0])


def lines(words, max_len=14.0, gap=0.9):
    """Group words into readable lines: break on sentence end, a pause, or max_len seconds."""
    out, cur = [], []
    for w in words:
        if cur and (w[1] - cur[-1][2] > gap or w[2] - cur[0][1] > max_len):
            out.append(cur)
            cur = []
        cur.append(w)
        if re.search(r"[.?!]$", w[0]) and w[2] - cur[0][1] > 3:
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return [(ln[0][1], ln[-1][2], " ".join(x[0] for x in ln)) for ln in out]


def cut(words, a, b):
    """Words fully or mostly inside [a, b]; returns (snapped_start, snapped_end, text, warnings)."""
    inside = [w for w in words if (min(w[2], b) - max(w[1], a)) > 0.5 * (w[2] - w[1])]
    if not inside:
        return None
    warn = []
    first, last = inside[0], inside[-1]
    i = words.index(first)
    if i and first[1] - words[i - 1][2] < 0.9 and not re.search(r"[.?!]$", words[i - 1][0]):
        warn.append(f"starts mid-sentence (previous word: '{words[i - 1][0]}')")
    if not re.search(r"[.?!]$", last[0]):
        warn.append(f"ends on '{last[0]}' without a full stop: check the thought is finished")
    return first[1], last[2], " ".join(w[0] for w in inside), warn


def main(argv):
    if not argv or argv[0] not in ("lines", "cut", "selftest"):
        sys.exit(__doc__)
    if argv[0] == "selftest":
        return selftest()
    words = load(argv[1])
    if argv[0] == "lines":
        print(f"# {len(words)} words, {ts(words[-1][2])} long")
        for a, b, t in lines(words):
            print(f"[{ts(a)}] {t}")
        return
    total = 0.0
    for n, r in enumerate(argv[2:]):
        a, b = (secs(x) for x in r.split("-"))
        res = cut(words, a, b)
        label = chr(65 + n) if len(argv) > 3 else "-"
        if not res:
            print(f"{label}  {r}: NO WORDS IN THIS RANGE")
            continue
        s, e, text, warn = res
        total += e - s
        print(f"{label}  {ts(s)} - {ts(e)}  ({e - s:.1f}s)")
        print(f"   {text}")
        for w in warn:
            print(f"   ! {w}")
    print(f"TOTAL {total:.1f}s" + ("  ! outside 30-90s" if not 30 <= total <= 90 else ""))


def selftest():
    ws = [("Hello", 0.0, 0.4), ("there.", 0.5, 0.9), ("This", 2.0, 2.2), ("is", 2.3, 2.4), ("it.", 2.5, 2.8)]
    s, e, text, warn = cut(ws, 1.9, 2.9)
    assert (s, e, text, warn) == (2.0, 2.8, "This is it.", []), (s, e, text, warn)
    s, e, text, warn = cut(ws, 0.45, 2.25)
    assert text == "there. This" and len(warn) == 2, warn
    assert [t for _, _, t in lines(ws)] == ["Hello there.", "This is it."]
    srt = "1\n00:00:01,000 --> 00:00:02,500\nover six months\n\n2\n00:00:02,500 --> 00:00:03,000\nof trying\n"
    assert srt_words(srt) == [("over six months", 1.0, 2.5), ("of trying", 2.5, 3.0)]
    assert secs("02:53.1") == 173.1 and ts(173.1) == "02:53.1"
    print("selftest ok")


if __name__ == "__main__":
    main(sys.argv[1:])
