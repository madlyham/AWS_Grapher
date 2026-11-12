"""Tests for scripts/validate_drawio.py and scripts/focus_view.py.

Run:  python -B -m unittest discover -s tests -v   (from the skill folder)
"""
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


def template_text():
    with open(TEMPLATE, encoding="utf-8") as f:
        return f.read()


class GoodDiagram(unittest.TestCase):
    def test_template_passes_with_overview_flag(self):
        # template has 17 icons (15 services + 2 actors) -> overview limit 17
        self.assertEqual(v.validate_text(template_text(), max_icons=17), [])

    def test_template_fails_default_limit(self):
        errs = v.validate_text(template_text())
        self.assertTrue(any("icons" in e for e in errs), errs)


class BadDiagrams(unittest.TestCase):
    def test_compressed_diagram_rejected(self):
        bad = ('<mxfile><diagram id="a" name="x">'
               'jZJNb4MwDIZ/DdcJEo2uR1a1u2zSpB12jsBANCdGxqyw/vqZJVGrqlp3gf'
               '</diagram></mxfile>')
        errs = v.validate_text(bad)
        self.assertTrue(any("compressed" in e for e in errs), errs)

    def test_real_account_id_rejected(self):
        bad = template_text().replace("123456789012", "987654321098")
        errs = v.validate_text(bad, max_icons=17)
        self.assertTrue(any("account" in e for e in errs), errs)

    def test_placeholder_account_id_allowed(self):
        self.assertFalse(any("account" in e for e in
                             v.validate_text(template_text(), max_icons=17)))

    def test_wrong_icon_size_rejected(self):
        bad = template_text().replace(
            'x="1080" y="440" width="78" height="78"',
            'x="1080" y="440" width="60" height="60"')
        errs = v.validate_text(bad, max_icons=17)
        self.assertTrue(any("lambda" in e and "78" in e for e in errs), errs)

    def test_non_aws4_shape_rejected(self):
        bad = template_text().replace("resIcon=mxgraph.aws4.lambda",
                                      "resIcon=mxgraph.aws3.lambda")
        errs = v.validate_text(bad, max_icons=17)
        self.assertTrue(any("lambda" in e and "aws4" in e for e in errs), errs)

    def test_unlabelled_edge_rejected(self):
        bad = template_text().replace('id="e-invoke" value="invoke"',
                                      'id="e-invoke" value=""')
        errs = v.validate_text(bad, max_icons=17)
        self.assertTrue(any("e-invoke" in e and "label" in e for e in errs), errs)

    def test_wrong_edge_colour_rejected(self):
        t = template_text()
        start = t.index('id="e-invoke"')
        end = t.index("</mxCell>", start)
        bad = t[:start] + t[start:end].replace("#545B64", "#FF0000") + t[end:]
        errs = v.validate_text(bad, max_icons=17)
        self.assertTrue(any("e-invoke" in e and "colour" in e for e in errs), errs)

    def test_non_orthogonal_edge_rejected(self):
        t = template_text()
        start = t.index('id="e-invoke"')
        end = t.index("</mxCell>", start)
        bad = t[:start] + t[start:end].replace("edgeStyle=orthogonalEdgeStyle;", "") + t[end:]
        errs = v.validate_text(bad, max_icons=17)
        self.assertTrue(any("e-invoke" in e and "orthogonal" in e for e in errs), errs)

    def test_dangling_edge_rejected(self):
        bad = template_text().replace('source="apigw" target="lambda"',
                                      'source="apigw" target="nope"')
        errs = v.validate_text(bad, max_icons=17)
        self.assertTrue(any("nope" in e for e in errs), errs)

    def test_duplicate_id_rejected(self):
        bad = template_text().replace('id="sns"', 'id="cw"')
        errs = v.validate_text(bad, max_icons=17)
        self.assertTrue(any("duplicate" in e for e in errs), errs)

    def test_off_grid_rejected(self):
        bad = template_text().replace('x="1320" y="920"', 'x="1325" y="920"')
        errs = v.validate_text(bad, max_icons=17)
        self.assertTrue(any("grid" in e for e in errs), errs)

    def test_icon_before_edge_rejected(self):
        t = template_text()
        # move the first edge to the very end (after icons) -> draw order broken
        start = t.index('<mxCell id="e-signin"')
        end = t.index("</mxCell>", start) + len("</mxCell>")
        edge = t[start:end]
        t = t[:start] + t[end:]
        t = t.replace("</root>", edge + "</root>")
        errs = v.validate_text(t, max_icons=17)
        self.assertTrue(any("order" in e for e in errs), errs)


class FocusView(unittest.TestCase):
    def test_fades_out_of_scope_and_keeps_in_scope(self):
        out = fv.focus_text(template_text(), {"apigw", "lambda", "cognito"})
        root = ET.fromstring(out)
        cells = {c.get("id"): c for c in root.iter("mxCell")}
        for cid in ("apigw", "lambda", "cognito", "e-invoke", "e-jwt"):
            self.assertNotIn("opacity=", cells[cid].get("style"), cid)
        for cid in ("sns", "ddb", "e-alarm", "e-ddb"):
            self.assertIn("opacity=20", cells[cid].get("style"), cid)
        # groups never faded
        self.assertNotIn("opacity=", cells["grp-region"].get("style"))

    def test_output_still_valid(self):
        out = fv.focus_text(template_text(), {"apigw", "lambda"})
        self.assertEqual(v.validate_text(out, max_icons=17), [])

    def test_unknown_id_raises(self):
        with self.assertRaises(ValueError):
            fv.focus_text(template_text(), {"not-a-cell"})


class Cli(unittest.TestCase):
    def test_cli_exit_codes(self):
        with tempfile.TemporaryDirectory() as d:
            good = os.path.join(d, "g.drawio")
            with open(good, "w", encoding="utf-8") as f:
                f.write(template_text())
            self.assertEqual(v.main([good, "--max-icons", "17"]), 0)
            self.assertEqual(v.main([good]), 1)


if __name__ == "__main__":
    unittest.main()
