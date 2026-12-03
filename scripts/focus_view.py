"""Make a section diagram from a full overview: keep the named icons (and
the lines between them) at full strength, fade everything else to 20 %.

Usage:
    python -B scripts/focus_view.py overview.drawio out.drawio apigw lambda cognito

Outer AWS structural groups (AWS Cloud, Region, VPC, subnets — any group with
grIcon=) are never faded. Functional section outlines (sec-*) stay solid when
explicitly named OR when they enclose at least one kept icon; otherwise they
fade to 20 %. Unknown ids are an error, so a typo cannot silently produce an
all-faded picture.
"""
import sys
import xml.etree.ElementTree as ET

FADE = "opacity=20;textOpacity=20;"


def _box(cell):
    geo = cell.find("mxGeometry")
    if geo is None:
        return None
    x = float(geo.get("x", "0"))
    y = float(geo.get("y", "0"))
    w = float(geo.get("width", "0"))
    h = float(geo.get("height", "0"))
    return (x, y, x + w, y + h)


def _is_outer_group(style):
    return "grIcon=" in style


def _is_section(cid, style):
    if _is_outer_group(style):
        return False
    if (cid or "").startswith("sec-"):
        return True
    return ("shape=mxgraph.aws4." not in style
            and "fillColor=none" in style
            and "dashed=1" in style)


def _encloses_any(sec_box, centers):
    if sec_box is None:
        return False
    x1, y1, x2, y2 = sec_box
    return any(x1 <= cx <= x2 and y1 <= cy <= y2 for cx, cy in centers)


def focus_text(text, keep):
    root = ET.fromstring(text)
    cells = {c.get("id"): c for c in root.iter("mxCell")}
    unknown = set(keep) - set(cells)
    if unknown:
        raise ValueError("unknown cell ids: %s" % ", ".join(sorted(unknown)))

    kept_centers = []
    for cid in keep:
        c = cells[cid]
        style = c.get("style") or ""
        if c.get("vertex") == "1" and not _is_outer_group(style) and not _is_section(cid, style):
            b = _box(c)
            if b is not None:
                kept_centers.append(((b[0] + b[2]) / 2.0, (b[1] + b[3]) / 2.0))

    for cid, c in cells.items():
        style = c.get("style") or ""
        if c.get("vertex") == "1":
            if _is_outer_group(style) or cid in keep:
                continue
            if _is_section(cid, style) and _encloses_any(_box(c), kept_centers):
                continue
        elif c.get("edge") == "1":
            if cid in keep or (c.get("source") in keep and c.get("target") in keep):
                continue
        else:
            continue
        if "opacity=" in style:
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
