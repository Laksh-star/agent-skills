"""Check one grounded movement and cue trace. See references/release.md."""
import argparse
import json
import math
import sys

def check(rows, stride=None, order=()):
    errors, hits = [], {k: [] for k in order}
    prev = contact = None
    count = steps = 0
    for count, row in enumerate(rows, 1):
        t, m, state = row["t"], row["m"], row["state"]
        events = row.get("events", [])
        if not all(type(x) in (int, float) and math.isfinite(x) and x >= 0 for x in (t, m)):
            raise ValueError(f"row {count}: invalid time or distance")
        if state not in ("walk","fast","still","swim","pause","ride"):
            raise ValueError(f"row {count}: unknown state")
        if not isinstance(events, list) or not all(isinstance(e, str) for e in events):
            raise ValueError(f"row {count}: events must be a list of names")
        if prev and (t < prev[0] or m < prev[1]):
            errors.append(f"{t:g}s: time or distance went backwards")
        if not prev or prev[2] != state:
            contact = None
        for name in events:
            if name in hits:
                hits[name].append(t)
            if name != "step":
                continue
            steps += 1
            if state not in ("walk","fast") or not prev or m <= prev[1]:
                errors.append(f"{t:g}s: step without grounded motion")
            if contact is not None:
                if t <= contact[0]:
                    errors.append(f"{t:g}s: duplicate step")
                if stride and state == "walk" and abs(m-contact[1]-stride) > stride*.2:
                    errors.append(f"{t:g}s: stride {m-contact[1]:.3f} m outside 20% tolerance")
            contact = (t,m)
        prev = (t,m,state)
    if not count:
        errors.append("empty trace")
    if stride and not steps:
        errors.append("no steps recorded")
    last = -1
    for k in order:
        if len(hits[k]) != 1:
            errors.append(f"{k}: expected once, found {len(hits[k])}")
        elif hits[k][0] <= last:
            errors.append(f"{k}: cue out of order")
        else:
            last = hits[k][0]
    return errors, count, steps

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=argparse.FileType("r", encoding="utf-8"))
    parser.add_argument("--order", nargs="+", default=[])
    parser.add_argument("--stride", type=float)
    args = parser.parse_args()
    if args.stride is not None and not (math.isfinite(args.stride) and args.stride > 0):
        parser.error("stride must be positive and finite")
    try:
        errors, count, steps = check((json.loads(s) for s in args.file if s.strip()), args.stride, args.order)
    except (KeyError, ValueError, TypeError) as exc:
        parser.error(str(exc))
    print(f"{count} rows, {steps} contacts, {len(errors)} errors")
    for error in errors:
        print(error, file=sys.stderr)
    sys.exit(int(bool(errors)))
