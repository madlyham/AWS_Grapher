"""Tests for scripts/validate_drawio.py and scripts/focus_view.py.

Run:  python -B -m unittest discover -s tests -v   (from the skill folder)
"""
import glob
import os
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import validate_drawio as v  # noqa: E402
import focus_view as fv  # noqa: E402

TEMPLATE = os.path.join(ROOT, "templates", "aws-style-template.drawio")
EXAMPLES_DIR = os.path.join(ROOT, "examples")


def template_text():
    with open(TEMPLATE, encoding="utf-8") as f:
        return f.read()


def _parse_style(style):
    out = {}
    for part in (style or "").split(";"):
        if "=" in part:
            k, val = part.split("=", 1)
            out[k.strip()] = val.strip()
        elif part.strip():
            out[part.strip()] = ""
    return out


def _replace_cell(text, cell_id, old, new):
    marker = f'id="{cell_id}"'
    start = text.index(marker)
    end = text.index("</mxCell>", start)
    return text[:start] + text[start:end].replace(old, new) + text[end:]


class GoodDiagrams(unittest.TestCase):
    def test_template_passes_default_limit(self):
        # Upgraded ReLoop template fits inside the standard 16-icon limit
        self.assertEqual(v.validate_text(template_text()), [])

    def test_template_has_sections_and_all_line_types(self):
        root = ET.fromstring(template_text())
        cells = list(root.iter("mxCell"))
        sections = [c for c in cells if (c.get("id") or "").startswith("sec-")]
        self.assertGreaterEqual(len(sections), 5, "ReLoop template needs section outlines")

        edges = [c for c in cells if c.get("edge") == "1"]
        styles = [_parse_style(c.get("style")) for c in edges]
        # 1. solid grey 1-way
        self.assertTrue(any(s.get("strokeColor", "").upper() == "#545B64"
                            and s.get("dashed") != "1"
                            and s.get("endArrow") == "block"
                            and "startArrow" not in s for s in styles))
        # 2. solid grey 2-way (bidirectional)
        self.assertTrue(any(s.get("strokeColor", "").upper() == "#545B64"
                            and s.get("dashed") != "1"
                            and s.get("startArrow") == "block"
                            and s.get("endArrow") == "block" for s in styles))
        # 3. dashed grey 1-way (trigger / JWKS / schedule)
        self.assertTrue(any(s.get("strokeColor", "").upper() == "#545B64"
                            and s.get("dashed") == "1"
                            and s.get("endArrow") == "block" for s in styles))
        # 4. dashed grey arrowless (attachment, e.g. WAF associated web ACL)
        self.assertTrue(any(s.get("strokeColor", "").upper() == "#545B64"
                            and s.get("dashed") == "1"
                            and s.get("endArrow") == "none" for s in styles))
        # 5. dashed green presigned direct-to-S3
        self.assertTrue(any(s.get("strokeColor", "").upper() == "#7AA116"
                            and s.get("dashed") == "1" for s in styles))

    def test_all_examples_exist_and_validate(self):
        files = sorted(glob.glob(os.path.join(EXAMPLES_DIR, "*.drawio")))
        self.assertGreaterEqual(len(files), 4, "Expected at least 4 example diagrams in examples/")
        for path in files:
            with open(path, encoding="utf-8") as f:
                txt = f.read()
            self.assertEqual(v.validate_text(txt), [], f"{path} failed validation")
            root = ET.fromstring(txt)
            cells = list(root.iter("mxCell"))
            # Each example must demonstrate section outlines and both solid & dashed lines
            sections = [c for c in cells if (c.get("id") or "").startswith("sec-")]
            edges = [c for c in cells if c.get("edge") == "1"]
            styles = [_parse_style(c.get("style")) for c in edges]
            self.assertGreaterEqual(len(sections), 3, f"{path} needs >=3 section outlines")
            self.assertTrue(any(s.get("dashed") != "1" for s in styles), f"{path} missing solid line")
            self.assertTrue(any(s.get("dashed") == "1" for s in styles), f"{path} missing dashed line")

    def test_all_diagrams_have_no_overlapping_icons(self):
        paths = [TEMPLATE] + sorted(glob.glob(os.path.join(EXAMPLES_DIR, "*.drawio")))
        for path in paths:
            with open(path, encoding="utf-8") as f:
                root = ET.fromstring(f.read())
            boxes = []
            for c in root.iter("mxCell"):
                st = _parse_style(c.get("style"))
                if c.get("vertex") == "1" and st.get("shape", "").startswith("mxgraph.aws4.") and "grIcon" not in st:
                    g = c.find("mxGeometry")
                    x, y = float(g.get("x", 0)), float(g.get("y", 0))
                    w, h = float(g.get("width", 0)), float(g.get("height", 0))
                    boxes.append((c.get("id"), x, y, x + w, y + h))
            for i in range(len(boxes)):
                id1, x1a, y1a, x1b, y1b = boxes[i]
                for j in range(i + 1, len(boxes)):
                    id2, x2a, y2a, x2b, y2b = boxes[j]
                    overlap = (x1a < x2b and x1b > x2a and y1a < y2b and y1b > y2a)
                    self.assertFalse(overlap, f"{path}: icons {id1} and {id2} overlap")


class BadDiagrams(unittest.TestCase):
    def test_compressed_diagram_rejected(self):
        bad = ('<mxfile><diagram id="a" name="x">'
               'jZJNb4MwDIZ/DdcJEo2uR1a1u2zSpB12jsBANCdGxqyw/vqZJVGrqlp3gf'
               '</diagram></mxfile>')
        errs = v.validate_text(bad)
        self.assertTrue(any("compressed" in e for e in errs), errs)

    def test_real_account_id_rejected(self):
        bad = template_text().replace("123456789012", "987654321098")
        errs = v.validate_text(bad)
        self.assertTrue(any("account" in e for e in errs), errs)

    def test_placeholder_account_id_allowed(self):
        self.assertFalse(any("account" in e for e in v.validate_text(template_text())))

    def test_max_icons_limit_enforced(self):
        errs = v.validate_text(template_text(), max_icons=10)
        self.assertTrue(any("icons" in e for e in errs), errs)

    def test_wrong_icon_size_rejected(self):
        bad = _replace_cell(template_text(), "lambda", 'width="78" height="78"', 'width="60" height="60"')
        errs = v.validate_text(bad)
        self.assertTrue(any("lambda" in e and "78" in e for e in errs), errs)

    def test_non_aws4_shape_rejected(self):
        bad = _replace_cell(template_text(), "lambda", "resIcon=mxgraph.aws4.lambda", "resIcon=mxgraph.aws3.lambda")
        errs = v.validate_text(bad)
        self.assertTrue(any("lambda" in e and "aws4" in e for e in errs), errs)

    def test_non_category_icon_colour_rejected(self):
        bad = _replace_cell(template_text(), "lambda", "fillColor=#ED7100", "fillColor=#123456")
        errs = v.validate_text(bad)
        self.assertTrue(any("lambda" in e and "category" in e for e in errs), errs)

    def test_unlabelled_edge_rejected(self):
        bad = _replace_cell(template_text(), "e-invoke", 'value="&lt;span', 'value="" data-old="&lt;span')
        errs = v.validate_text(bad)
        self.assertTrue(any("e-invoke" in e and "label" in e for e in errs), errs)

    def test_html_only_blank_edge_label_rejected(self):
        bad = _replace_cell(template_text(), "e-invoke",
                            'value="&lt;span style=&quot;background-color:#232F3E;color:#ffffff;font-weight:bold;font-size:15px;border-radius:12px;padding:1px 7px;&quot;&gt;5&lt;/span&gt; invoke"',
                            'value="&lt;span&gt;   &lt;/span&gt;"')
        errs = v.validate_text(bad)
        self.assertTrue(any("e-invoke" in e and "label" in e for e in errs), errs)

    def test_wrong_edge_colour_rejected(self):
        bad = _replace_cell(template_text(), "e-invoke", "#545B64", "#FF0000")
        errs = v.validate_text(bad)
        self.assertTrue(any("e-invoke" in e and "colour" in e for e in errs), errs)

    def test_non_orthogonal_edge_rejected(self):
        bad = _replace_cell(template_text(), "e-invoke", "edgeStyle=orthogonalEdgeStyle;", "")
        errs = v.validate_text(bad)
        self.assertTrue(any("e-invoke" in e and "orthogonal" in e for e in errs), errs)

    def test_solid_arrowless_edge_rejected(self):
        # Attachment lines (endArrow=none) MUST be dashed grey, never solid
        bad = _replace_cell(template_text(), "e-waf", "dashed=1;dashPattern=8 4;", "dashed=0;")
        errs = v.validate_text(bad)
        self.assertTrue(any("e-waf" in e and "dashed" in e for e in errs), errs)

    def test_dashed_edge_missing_pattern_rejected(self):
        bad = _replace_cell(template_text(), "e-jwt", "dashPattern=8 4;", "")
        errs = v.validate_text(bad)
        self.assertTrue(any("e-jwt" in e and "dashPattern" in e for e in errs), errs)

    def test_solid_green_edge_rejected(self):
        bad = _replace_cell(template_text(), "e-direct", "dashed=1;dashPattern=8 4;", "dashed=0;")
        errs = v.validate_text(bad)
        self.assertTrue(any("e-direct" in e and "dashed" in e for e in errs), errs)

    def test_dangling_edge_rejected(self):
        bad = template_text().replace('source="apigw" target="lambda"', 'source="apigw" target="nope"')
        errs = v.validate_text(bad)
        self.assertTrue(any("nope" in e for e in errs), errs)

    def test_edge_targeting_section_rejected(self):
        bad = template_text().replace('source="apigw" target="lambda"', 'source="apigw" target="sec-api"')
        errs = v.validate_text(bad)
        self.assertTrue(any("e-invoke" in e and "icon" in e for e in errs), errs)

    def test_duplicate_id_rejected(self):
        bad = template_text().replace('id="sns"', 'id="cw"')
        errs = v.validate_text(bad)
        self.assertTrue(any("duplicate" in e for e in errs), errs)

    def test_off_grid_rejected(self):
        bad = _replace_cell(template_text(), "sns", 'y="920"', 'y="925"')
        errs = v.validate_text(bad)
        self.assertTrue(any("grid" in e for e in errs), errs)

    def test_icon_before_edge_rejected(self):
        t = template_text()
        start = t.index('<mxCell id="e-https"')
        end = t.index("</mxCell>", start) + len("</mxCell>")
        edge = t[start:end]
        t = t[:start] + t[end:]
        t = t.replace("</root>", edge + "</root>")
        errs = v.validate_text(t)
        self.assertTrue(any("order" in e for e in errs), errs)

    def test_section_after_edge_rejected(self):
        t = template_text()
        start = t.index('<mxCell id="sec-mon"')
        end = t.index("</mxCell>", start) + len("</mxCell>")
        sec = t[start:end]
        t = t[:start] + t[end:]
        ins = t.index('<mxCell id="act-users"')
        t = t[:ins] + sec + "\n        " + t[ins:]
        errs = v.validate_text(t)
        self.assertTrue(any("order" in e for e in errs), errs)

    def test_section_solid_border_rejected(self):
        bad = _replace_cell(template_text(), "sec-edge", "dashed=1;", "dashed=0;")
        errs = v.validate_text(bad)
        self.assertTrue(any("sec-edge" in e and "dashed" in e for e in errs), errs)

    def test_section_filled_background_rejected(self):
        bad = _replace_cell(template_text(), "sec-edge", "fillColor=none;", "fillColor=#EEEEEE;")
        errs = v.validate_text(bad)
        self.assertTrue(any("sec-edge" in e and "fillColor=none" in e for e in errs), errs)

    def test_section_mismatched_font_colour_rejected(self):
        bad = _replace_cell(template_text(), "sec-edge", "fontColor=#8C4FFF;", "fontColor=#232F3E;")
        errs = v.validate_text(bad)
        self.assertTrue(any("sec-edge" in e and "fontColor" in e for e in errs), errs)

    def test_section_non_category_colour_rejected(self):
        bad = _replace_cell(template_text(), "sec-edge", "#8C4FFF", "#112233")
        errs = v.validate_text(bad)
        self.assertTrue(any("sec-edge" in e and "category" in e for e in errs), errs)


class FocusView(unittest.TestCase):
    def test_fades_out_of_scope_icons_edges_and_sections(self):
        out = fv.focus_text(template_text(), {"apigw", "lambda", "cognito"})
        root = ET.fromstring(out)
        cells = {c.get("id"): c for c in root.iter("mxCell")}
        # Kept icons & edges between them stay solid
        for cid in ("apigw", "lambda", "cognito", "e-invoke", "e-jwt"):
            self.assertNotIn("opacity=", cells[cid].get("style"), cid)
        # Sections enclosing kept icons auto-stay solid
        for cid in ("sec-api", "sec-auth"):
            self.assertNotIn("opacity=", cells[cid].get("style"), cid)
        # Out-of-scope icons, edges, and sections fade to 20%
        for cid in ("sns", "ddb", "e-alarm", "e-ddb", "sec-edge", "sec-data", "sec-ai", "sec-mon"):
            self.assertIn("opacity=20", cells[cid].get("style"), cid)
        # Outer AWS structural groups never fade
        for cid in ("grp-cloud", "grp-region"):
            self.assertNotIn("opacity=", cells[cid].get("style"), cid)

    def test_output_still_valid(self):
        out = fv.focus_text(template_text(), {"apigw", "lambda"})
        self.assertEqual(v.validate_text(out), [])

    def test_unknown_id_raises(self):
        with self.assertRaises(ValueError):
            fv.focus_text(template_text(), {"not-a-cell"})


class Cli(unittest.TestCase):
    def test_cli_exit_codes(self):
        with tempfile.TemporaryDirectory() as d:
            good = os.path.join(d, "g.drawio")
            with open(good, "w", encoding="utf-8") as f:
                f.write(template_text())
            self.assertEqual(v.main([good]), 0)
            self.assertEqual(v.main([good, "--max-icons", "10"]), 1)


if __name__ == "__main__":
    unittest.main()
