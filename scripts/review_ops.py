"""Shared helpers for the row-by-row review passes (align_review.py, add_expansion.py).

An edits file holds every review decision, so a pass can be re-run from the raw rows:
  "rewrites": {key: full new completion}
  "ops":      [[op, key, ...], ...] applied in order after the rewrites
              sub  old new      replace text that occurs exactly once
              del  snippet      delete the sentence containing snippet
              ins  snippet new  insert a sentence after the sentence containing snippet
"""
import re

# language fixes applied to every completion
GLOBAL = [
    (r"\b([Aa]) (?=[aáeéiíoóöőuúüű]\w)", lambda m: ("Az " if m.group(1) == "A" else "az ")),  # a + vowel -> az
    (r"\bKezd el\b", "Kezdd el"),
    (r"magyar kiskereskedelmi állampapírok", "lakossági állampapírok"),
    (r"a magyar állampapírok kamata(i?) adómentes", r"a lakossági állampapírok kamata\1 adómentes"),
    (r"használd ki az adómentességet a magyar állampapírokban", "használd ki a lakossági állampapírok adómentességét"),
]
NON_LATIN = re.compile(r"[Ͱ-῿⺀-￯]")


def sent_spans(t):
    """Sentence = text up to . ! ? followed by whitespace + capital/quote/list marker, or a line break."""
    spans, start = [], 0
    for m in re.finditer(r'[.!?][”"\')]*(?=\s+[A-ZÁÉÍÓÖŐÚÜŰ„"*\-•\d]|\s*\n|\s*$)|\n', t):
        end = m.end()
        if t[start:end].strip():
            spans.append((start, end))
        start = end
    if t[start:].strip():
        spans.append((start, len(t)))
    return spans


def find_sent(t, snip):
    hits = [(a, b) for a, b in sent_spans(t) if snip in t[a:b]]
    assert len(hits) == 1, (snip, len(hits))
    return hits[0]


def tidy(t):
    t = re.sub(r"[ \t]+\n", "\n", t)
    t = re.sub(r"\n{3,}", "\n\n", t)
    t = re.sub(r" {2,}", " ", t)
    t = re.sub(r"\n +", "\n", t)
    return t.strip()


def apply_edits(comp, rewrites, ops):
    """Apply rewrites and ops to comp ({key: completion}) in place; return {key: info} for touched rows."""
    touched = {}
    for k, v in rewrites.items():
        comp[k] = v.strip()
        touched.setdefault(k, {"rewritten": True, "ops": 0, "deleted_sentences": []})
    for op, k, *args in ops:
        t = comp[k]
        info = touched.setdefault(k, {"rewritten": False, "ops": 0, "deleted_sentences": []})
        info["ops"] += 1
        if op == "sub":
            old, new = args
            assert t.count(old) == 1, (k, old[:60], t.count(old))
            comp[k] = t.replace(old, new)
        elif op == "del":
            a, b = find_sent(t, args[0])
            info["deleted_sentences"].append(t[a:b].strip())
            comp[k] = t[:a].rstrip(" ") + t[b:]
        elif op == "ins":
            a, b = find_sent(t, args[0])
            head, tail = t[:b].rstrip(" "), t[b:].lstrip(" ")
            comp[k] = head + ("" if head.endswith("\n") else " ") + args[1] + ("" if tail[:1] in ("\n", "") else " ") + tail
        else:
            raise ValueError(op)
    return touched


def finish(text):
    """tidy + global language fixes."""
    c = tidy(text)
    for pat, rep in GLOBAL:
        c = re.sub(pat, rep, c)
    return c
