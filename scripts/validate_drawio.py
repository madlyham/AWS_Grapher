"""Check a draw.io file against the aws-grapher standard (references/standard.md).

Usage:
    python -B scripts/validate_drawio.py diagram.drawio [--max-icons 17]

Exit code 0 = clean, 1 = problems (one per line on stdout).
Only the machine-checkable MUST rules are enforced; layout taste is still
reviewed by eye against the checklist in the standard.
"""
import argparse
import html
import re
import sys
import xml.etree.ElementTree as ET

PLACEHOLDER_ACCOUNT = "123456789012"
LINE_GREY = "#545B64"
LINE_GREEN = "#7AA116"
CATEGORY_COLOURS = {
    "#ED7100",  # Compute, Containers
    "#7AA116",  # Storage, IoT
    "#C925D1",  # Database, Developer tools
    "#8C4FFF",  # Networking & Content Delivery, Analytics
    "#DD344C",  # Security / Identity / Compliance, Front-end, Business apps
    "#E7157B",  # Application Integration, Management & Governance
    "#01A88D",  # AI / ML
}
ACTOR_SHAPES = {"users", "user", "client"}
PASS_THROUGH_ICONS = {"waf", "shield"}  # legacy spine hops that may stay unlabelled


def _style(cell):
    out = {}
    for part in (cell.get("style") or "").split(";"):
        if "=" in part:
            k, val = part.split("=", 1)
            out[k.strip()] = val.strip()
        elif part.strip():
            out[part.strip()] = ""
    return out


def _strip_html(value):
    plain = re.sub(r"<[^>]+>", " ", value or "")
    return html.unescape(plain).strip()


def _kind(cell, st):
    if cell.get("edge") == "1":
        return "edge"
    if cell.get("vertex") != "1":
        return "root"
    if st.get("shape") == "mxgraph.aws4.group" or "grIcon" in st:
        return "group"
    cid = cell.get("id") or ""
    if cid.startswith("sec-"):
        return "section"
    if "shape" in st:
        return "icon"
    if (st.get("rounded") == "0"
            and st.get("fillColor", "").lower() == "none"
            and st.get("dashed") == "1"):
        return "section"
    return "text"


def validate_text(text, max_icons=16):
    errs = []
    try:
        root = ET.fromstring(text)
    except ET.ParseError as e:
        return ["xml does not parse: %s" % e]

    for d in root.iter("diagram"):
        if d.find("mxGraphModel") is None and (d.text or "").strip():
            errs.append("diagram '%s' is compressed; save uncompressed "
                        "(File > Properties > untick Compressed)" % d.get("name"))
    if errs:
        return errs

    for num in sorted(set(re.findall(r"(?<!\d)\d{12}(?!\d)", text))):
        if num != PLACEHOLDER_ACCOUNT:
            errs.append("real-looking account id %s; use %s"
                        % (num, PLACEHOLDER_ACCOUNT))

    cells = list(root.iter("mxCell"))
    ids, by_id, kinds = set(), {}, {}
    for c in cells:
        cid = c.get("id")
        if cid in ids:
            errs.append("duplicate id '%s'" % cid)
        ids.add(cid)
        by_id[cid] = c
        kinds[cid] = _kind(c, _style(c))

    order, icons = [], 0
    for c in cells:
        cid = c.get("id")
        st = _style(c)
        kind = kinds[cid]
        order.append((kind, cid))
        geo = c.find("mxGeometry")

        if kind in ("icon", "group", "section", "text") and geo is not None:
            axes = ("x", "y", "width", "height") if kind == "section" else ("x", "y")
            for axis in axes:
                val = float(geo.get(axis, "0"))
                if val % 10:
                    errs.append("'%s' %s=%g is off the 10 grid" % (cid, axis, val))

        if kind == "section":
            if st.get("fillColor", "").lower() != "none":
                errs.append("section '%s' must use fillColor=none" % cid)
            if st.get("dashed") != "1":
                errs.append("section '%s' outline must be dashed (dashed=1)" % cid)
            if not st.get("dashPattern"):
                errs.append("section '%s' dashed outline must set dashPattern "
                            "(use '6 4')" % cid)
            if st.get("container") != "0":
                errs.append("section '%s' must set container=0 (visual frame only)" % cid)
            stroke = st.get("strokeColor", "").upper()
            font = st.get("fontColor", "").upper()
            if stroke not in CATEGORY_COLOURS:
                errs.append("section '%s' strokeColor %s is not an official "
                            "AWS category colour" % (cid, stroke or "none"))
            if font != stroke:
                errs.append("section '%s' fontColor %s must match strokeColor %s"
                            % (cid, font or "none", stroke or "none"))
            if not _strip_html(c.get("value")):
                errs.append("section '%s' has no title label" % cid)

        if kind == "icon":
            icons += 1
            shape = st.get("shape", "")
            w = float(geo.get("width", "0")) if geo is not None else 0
            h = float(geo.get("height", "0")) if geo is not None else 0
            if not shape.startswith("mxgraph.aws4."):
                errs.append("'%s' shape %s is not an aws4 icon" % (cid, shape))
            elif shape == "mxgraph.aws4.resourceIcon":
                if not st.get("resIcon", "").startswith("mxgraph.aws4."):
                    errs.append("'%s' resIcon %s is not aws4"
                                % (cid, st.get("resIcon")))
                if (w, h) != (78, 78):
                    errs.append("'%s' is %gx%g; service icons must be 78x78"
                                % (cid, w, h))
                fill = st.get("fillColor", "").upper()
                if fill not in CATEGORY_COLOURS:
                    errs.append("'%s' fillColor %s is not an official AWS "
                                "category colour" % (cid, fill or "none"))
            elif shape.split(".")[-1] in ACTOR_SHAPES:
                if w != 78 or h not in (76, 78):
                    errs.append("'%s' actor is %gx%g; must be 78 wide (78 tall, "
                                "76 for client)" % (cid, w, h))
            else:
                errs.append("'%s' shape %s: use resourceIcon (78x78) or an "
                            "actor (users/user/client)" % (cid, shape))

        if kind == "edge":
            for end in ("source", "target"):
                ref = c.get(end)
                if not ref or ref not in by_id:
                    errs.append("edge '%s' %s '%s' does not exist" % (cid, end, ref))
                elif kinds.get(ref) != "icon":
                    errs.append("edge '%s' %s '%s' must point to an icon/actor, "
                                "not a %s" % (cid, end, ref, kinds.get(ref)))
            if st.get("edgeStyle") != "orthogonalEdgeStyle":
                errs.append("edge '%s' must be orthogonal (edgeStyle="
                            "orthogonalEdgeStyle)" % cid)
            colour = st.get("strokeColor", "").upper()
            if colour not in (LINE_GREY, LINE_GREEN):
                errs.append("edge '%s' colour %s; use %s (or %s for presigned)"
                            % (cid, colour or "none", LINE_GREY, LINE_GREEN))
            if st.get("strokeWidth") != "2":
                errs.append("edge '%s' strokeWidth must be 2" % cid)
            is_dashed = st.get("dashed") == "1"
            is_arrowless = st.get("endArrow") == "none"
            if is_dashed and not st.get("dashPattern"):
                errs.append("edge '%s' dashed line must set dashPattern "
                            "(use '8 4')" % cid)
            if is_arrowless and (not is_dashed or colour != LINE_GREY):
                errs.append("edge '%s' arrowless attachment (endArrow=none) "
                            "must be dashed grey (%s)" % (cid, LINE_GREY))
            if colour == LINE_GREEN and not is_dashed:
                errs.append("edge '%s' green presigned line must be dashed" % cid)
            if not _strip_html(c.get("value")):
                src = by_id.get(c.get("source"))
                src_icon = _style(src).get("resIcon", "").split(".")[-1] if src is not None else ""
                if src_icon not in PASS_THROUGH_ICONS:
                    errs.append("edge '%s' has no label (only WAF/Shield "
                                "pass-through hops may be unlabelled)" % cid)

    if icons > max_icons:
        errs.append("%d icons; limit is %d (split the diagram or pass "
                    "--max-icons for the one overview)" % (icons, max_icons))

    rank = {"group": 0, "section": 1, "edge": 2, "icon": 3, "text": 3}
    worst = -1
    for kind, cid in order:
        if kind not in rank:
            continue
        if rank[kind] < worst:
            errs.append("draw order broken at '%s': XML must list outer groups, "
                        "then section outlines, then edges, then icons" % cid)
            break
        worst = max(worst, rank[kind])
    return errs


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("files", nargs="+")
    p.add_argument("--max-icons", type=int, default=16)
    a = p.parse_args(argv)
    bad = 0
    for path in a.files:
        with open(path, encoding="utf-8") as f:
            errs = validate_text(f.read(), a.max_icons)
        for e in errs:
            print("%s: %s" % (path, e))
        if errs:
            bad = 1
        else:
            print("%s: OK" % path)
    return bad


if __name__ == "__main__":
    sys.exit(main())
