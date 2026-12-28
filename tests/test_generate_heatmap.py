import importlib.util
import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import mock
from xml.dom import minidom


MODULE_PATH = Path(__file__).parents[1] / "scripts" / "generate_heatmap.py"
SPEC = importlib.util.spec_from_file_location("generate_heatmap", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def calendar_fixture():
    return {
        "totalContributions": 943,
        "weeks": [
            {
                "contributionDays": [
                    {
                        "date": f"2025-01-{day:02d}",
                        "contributionCount": day,
                        "contributionLevel": "FOURTH_QUARTILE" if day else "NONE",
                    }
                    for day in range(1, 8)
                ]
            }
            for _ in range(53)
        ],
    }


class HeatmapGeneratorTests(unittest.TestCase):
    def test_render_is_valid_svg_with_live_total_and_reduced_motion(self):
        for theme in MODULE.THEMES:
            svg = MODULE.render(calendar_fixture(), theme)
            minidom.parseString(svg)
            self.assertIn("943 GitHub contributions", svg)
            self.assertIn("prefers-reduced-motion", svg)
            self.assertIn(MODULE.THEMES[theme]["name"], svg)

    def test_busier_days_reach_deeper(self):
        counts = [0] * 100 + [20] * 30 + [0] * 100
        calendar = {"weeks": [{"contributionDays": [{"contributionCount": count} for count in counts]}]}
        depths = MODULE.depths(calendar, 23)
        self.assertEqual(depths.index(max(depths)), 11)
        self.assertAlmostEqual(depths[0], 0, places=3)

    def test_render_survives_a_year_without_contributions(self):
        empty = {"totalContributions": 0, "weeks": [{"contributionDays": [{"contributionCount": 0}]}]}
        minidom.parseString(MODULE.render(empty, "dark"))

    def test_main_writes_both_themes(self):
        with TemporaryDirectory() as directory:
            environment = {"GH_TOKEN": "test", "OUTPUT_DIR": directory}
            with mock.patch.dict(os.environ, environment), \
                    mock.patch.object(MODULE, "fetch_calendar", return_value=calendar_fixture()):
                MODULE.main()
            self.assertEqual(sorted(os.listdir(directory)), ["underneath-dark.svg", "underneath-light.svg"])


if __name__ == "__main__":
    unittest.main()
