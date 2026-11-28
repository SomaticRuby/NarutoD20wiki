"""Page layout helpers: split side-by-side text regions and flag table rows."""
import re

def real(ws):
    return [w for w in ws if not (w["sz"] <= 7.5 and re.fullmatch(r"st|nd|rd|th", w["t"]))]

def big_gaps(ws, g=10):
    ws = real(ws)
    return [(ws[i]["x1"], ws[i + 1]["x0"]) for i in range(len(ws) - 1) if ws[i + 1]["x0"] - ws[i]["x1"] >= g]

def run_at(prows, i, x):
    """Rows i..j-1 where no word spans x. Returns (j, rows_left, rows_right, rows_both)."""
    j, L, R, B = i, 0, 0, 0
    while j < len(prows):
        ws = prows[j]["w"]
        if any(w["x0"] < x < w["x1"] for w in ws):
            break
        l = any(w["x1"] <= x for w in ws)
        r = any(w["x0"] >= x for w in ws)
        if l and r and not big_gaps([w for w in ws], 4.5):
            break      # a plain line of prose (no wide gaps anywhere) is never split
        if l and r:
            gap = min(w["x0"] for w in ws if w["x0"] >= x) - max(w["x1"] for w in ws if w["x1"] <= x)
            if gap < 4.5:      # just a space between words in a sentence
                break
        L += l and not r; R += r and not l; B += l and r
        j += 1
    return j, L, R, B

def candidates(r):
    xs = [b - 2 for a, b in big_gaps(r["w"], 4.5)]
    if r["w"][0]["x0"] > 150:
        xs.append(r["w"][0]["x0"] - 2)
        xs += [r["w"][0]["x0"] - 2 - d for d in (4, 8, 12, 16, 20)]   # centred cells start a little further left
    return xs

def aligned(rs, x):
    """Right-hand text starts at the same x (a real column edge), in most rows that have right-side words."""
    starts = [min(w["x0"] for w in r["w"] if w["x0"] >= x) for r in rs if any(w["x0"] >= x for w in r["w"])]
    return len(starts) >= 3 and sum(abs(s - (x + 2)) <= 3 for s in starts) / len(starts) >= 0.6

def layout(prows, table_x=None):
    """Return rows in reading order. Side-by-side regions are emitted left column then right column.
    Table regions (cells sharing rows) are left intact."""
    out, i = [], 0
    table_x = set() if table_x is None else table_x
    while i < len(prows):
        best = None
        cands = candidates(prows[i])
        for x in cands:     # first pass: any table here claims its gutters
            j, L, R, B = run_at(prows, i, x)
            if j - i >= 3:
                for side in "LR":
                    e = internal_column(prows[i:j], x, side)
                    if e is not None:
                        other = "R" if side == "L" else "L"
                        own = (L if side == "L" else R) + B
                        if own and B / own >= 0.45 and not justified_side(prows[i:j], x, other) \
                                and not prose_beside(prows[i:j], x, side):
                            table_x.add(x)
                            if sparse_before(prows[i:j], x, side, e):
                                table_x.add(e - 2)
        for x in cands:
            j, L, R, B = run_at(prows, i, x)
            n = j - i
            if n < 3 or (L + B) < 2 or (R + B) < 2:
                continue
            beside = n >= 4 and B >= 3 and prose_beside(prows[i:j], x, "R") and prose_like(prows[i:j], x, "L")
            if not aligned(prows[i:j], x) and not beside:
                continue
            if beside:
                side_by_side = True
            elif any(abs(x - t) <= 4 for t in table_x):
                side_by_side = False
            else:
              side_by_side = (B / n < 0.75 and prose_like(prows[i:j], x, "L") and prose_like(prows[i:j], x, "R")) \
                  or (n >= 4 and justified(prows[i:j], x)) \
                  or (n >= 4 and B / n < 0.5 and prose_like(prows[i:j], x, "L"))
            if best is None or (side_by_side, n) > (best[3], best[1] - best[0]):
                best = (i, j, x, side_by_side)
        if best and best[3]:
            a, b, x, _ = best
            left = [{**r, "w": [w for w in r["w"] if w["x1"] <= x]} for r in prows[a:b]]
            right = [{**r, "w": [w for w in r["w"] if w["x0"] >= x]} for r in prows[a:b]]
            left = [r for r in left if r["w"]]
            right = [r for r in right if r["w"]]
            for r in right:
                r["side"] = True
            out.extend(layout(left, table_x))
            out.extend(layout(right, table_x))
            i = b
        else:
            out.append(prows[i])
            i += 1
    return out

def flag_tables(prows):
    """Mark rows that belong to tables: multiple big gaps / small fonts, in runs of 2+."""
    gap = [len(big_gaps(r["w"])) >= 1 for r in prows]
    small = [max(w["sz"] for w in real(r["w"]) or r["w"]) <= 11 for r in prows]
    for k, r in enumerate(prows):
        r["tab"] = False
    for k, r in enumerate(prows):
        if small[k]:
            r["tab"] = True
        elif gap[k]:
            near = [q for q in (k - 1, k + 1) if 0 <= q < len(prows) and (gap[q] or small[q])
                    and abs(prows[q]["top"] - r["top"]) < 30 and prows[q]["p"] == r["p"]]
            if near:
                r["tab"] = True
    # continuation lines sandwiched inside a table (wrapped cells)
    for k in range(1, len(prows) - 1):
        a, r, b = prows[k - 1], prows[k], prows[k + 1]
        if not r["tab"] and a["tab"] and b["tab"] and a["p"] == r["p"] == b["p"] \
                and r["top"] - a["top"] < 16 and b["top"] - r["top"] < 16 and len(r["w"]) <= 5:
            r["tab"] = True
    # trailing wrapped line directly under a table row, indented into a column
    for k in range(1, len(prows)):
        a, r = prows[k - 1], prows[k]
        if not r["tab"] and a["tab"] and a["p"] == r["p"] and r["top"] - a["top"] < 16 \
                and len(r["w"]) <= 4 and r["w"][0]["x0"] > 120:
            r["tab"] = True
    return prows

def prose_like(rs, x, side):
    """Text stream (not a table column): rows average 3+ words, mostly alphabetic."""
    segs = [[w for w in r["w"] if (w["x1"] <= x if side == "L" else w["x0"] >= x)] for r in rs]
    segs = [s for s in segs if s]
    if not segs:
        return False
    words = [w["t"] for s in segs for w in s]
    alpha = sum(bool(re.search(r"[A-Za-z]{2,}", t)) for t in words) / len(words)
    return len(words) / len(segs) >= 3 and alpha >= 0.6

def justified(rs, x):
    """Left side is a justified text column: most lines end near the same right edge and hold 5+ words."""
    L = [[w for w in r["w"] if w["x1"] <= x] for r in rs]
    L = [l for l in L if l]
    if len(L) < 4:
        return False
    right = max(l[-1]["x1"] for l in L)
    full = sum(1 for l in L if l[-1]["x1"] >= right - 12 and len(l) >= 5)
    alpha = [w["t"] for l in L for w in l]
    return full / len(L) >= 0.6 and sum(bool(re.search(r"[A-Za-z]{3,}", t)) for t in alpha) / len(alpha) > 0.75

def internal_column(rs, x, side):
    """The side holds its own aligned column edge (a table, not a text column):
    several rows have a 9pt+ gap followed by a word starting at the same x."""
    from collections import Counter
    segs = [[w for w in real(r["w"]) if (w["x1"] <= x if side == "L" else w["x0"] >= x)] for r in rs]
    segs = [s for s in segs if s]
    if len(segs) < 4:
        return None
    gaps, ind = Counter(), Counter()
    left = min(t["x0"] for s in segs for t in s)
    for s in segs:
        for a, b in zip(s, s[1:]):
            if b["x0"] - a["x1"] >= 9:
                gaps[round(b["x0"] / 4)] += 1
        if s[0]["x0"] - left > 30:
            ind[round(s[0]["x0"] / 4)] += 1   # continuation line indented into the inner column
    if not gaps:
        return None
    k, _ = gaps.most_common(1)[0]
    g = sum(gaps[q] for q in (k - 1, k, k + 1))
    c = g + sum(ind[q] for q in (k - 1, k, k + 1))
    if g >= 3 and c / len(segs) >= 0.4:
        return k * 4
    return None

def justified_side(rs, x, side):
    """That side is a justified prose column (lines of 5+ words filling a common width)."""
    S = [[w for w in r["w"] if (w["x1"] <= x if side == "L" else w["x0"] >= x)] for r in rs]
    S = [l for l in S if l]
    if len(S) < 4:
        return False
    right = max(l[-1]["x1"] for l in S)
    full = sum(1 for l in S if l[-1]["x1"] >= right - 25 and len(l) >= 5)
    return full / len(S) >= 0.5

def sparse_before(rs, x, side, e):
    """Words between the side's near boundary and the inner edge e form a short table column,
    not prose: rows that have a cell starting at e hold few words before it."""
    lo = x if side == "R" else -1
    counts = []
    for r in rs:
        ws = [w for w in real(r["w"]) if (w["x1"] <= x if side == "L" else w["x0"] >= x)]
        n = sum(1 for w in ws if lo <= w["x0"] and w["x1"] <= e - 2)
        if n:
            counts.append(n)
    return bool(counts) and sum(counts) / len(counts) <= 6

def prose_beside(rs, x, side):
    """A small table next to a running paragraph: the other side reads as long prose lines,
    the table side has only a few words per line."""
    tab, oth = [], []
    for r in rs:
        L = [w for w in r["w"] if w["x1"] <= x]
        R = [w for w in r["w"] if w["x0"] >= x]
        t, o = (L, R) if side == "L" else (R, L)
        if t:
            tab.append(len(t))
        if o:
            oth.append(len(o))
    flat = [not big_gaps([w for w in r["w"] if (w["x1"] <= x) == (side == "R")], 8) for r in rs
            if any((w["x1"] <= x) == (side == "R") for w in r["w"])]
    return len(oth) >= 3 and sum(oth) / len(oth) >= 9 and bool(tab) and sum(tab) / len(tab) <= 4 \
        and sum(flat) / len(flat) >= 0.8
