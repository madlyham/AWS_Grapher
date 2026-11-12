"""Make a section diagram from a full overview: keep the named icons (and
the lines between them) at full strength, fade everything else to 20 %.

Usage:
    python -B scripts/focus_view.py overview.drawio out.drawio apigw lambda cognito

Groups (AWS Cloud, Region) are never faded. Unknown ids are an error, so a
typo cannot silently produce an all-faded picture.
"""
import sys
import xml.etree.ElementTree as ET

FADE = "opacity=20;textOpacity=20;"


def focus_text(text, keep):
    root = ET.fromstring(text)
    cells = {c.get("id"): c for c in root.iter("mxCell")}
    unknown = set(keep) - set(cells)
    if unknown:
        raise ValueError("unknown cell ids: %s" % ", ".join(sorted(unknown)))
    for cid, c in cells.items():
        style = c.get("style") or ""
        if c.get("vertex") == "1":
            if "mxgraph.aws4.group" in style or cid in keep:
                continue
        elif c.get("edge") == "1":
            if c.get("source") in keep and c.get("target") in keep:
                continue
        else:
            continue
        if not style.endswith(";"):
            style += ";"
        c.set("style", style + FADE)
    return ET.tostring(root, encoding="unicode")


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) < 3:
        print(__doc__)
        return 2
    src, dst, keep = argv[0], argv[1], set(argv[2:])
    with open(src, encoding="utf-8") as f:
        out = focus_text(f.read(), keep)
    with open(dst, "w", encoding="utf-8") as f:
        f.write(out)
    print("wrote %s (kept %d ids)" % (dst, len(keep)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
