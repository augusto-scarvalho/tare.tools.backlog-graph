from __future__ import annotations
import tempfile
import unittest
from pathlib import Path

from graph_backlog.core import WorkGraph
from graph_backlog.visualizer import generate_html_viewer

ROOT = Path(__file__).resolve().parent.parent
FIXTURES = ROOT / "fixtures"

class VisualizerTests(unittest.TestCase):
    def test_generate_html_content(self) -> None:
        graph = WorkGraph.from_file(FIXTURES / "sample-backlog.json")
        html = generate_html_viewer(graph)
        self.assertTrue("tare.tools" in html and "Graph Backlog" in html)
        self.assertIn("TASK-01", html)
        self.assertIn("TASK-02", html)

    def test_generate_html_file(self) -> None:
        graph = WorkGraph.from_file(FIXTURES / "sample-backlog.json")
        with tempfile.NamedTemporaryFile(suffix=".html", delete=False) as tf:
            outpath = tf.name
        try:
            generate_html_viewer(graph, outpath)
            content = Path(outpath).read_text(encoding="utf-8")
            self.assertIn("<!DOCTYPE html>", content)
            self.assertIn("TASK-01", content)
        finally:
            Path(outpath).unlink(missing_ok=True)

    def test_generate_html_escapes_script_close_tag(self) -> None:
        graph = WorkGraph.from_file(FIXTURES / "sample-backlog.json")
        graph.nodes[0]["title"] = "Breakout </script><script>alert(1)</script>"
        html = generate_html_viewer(graph)
        self.assertNotIn("</script><script>alert(1)", html)
        self.assertIn("<\\/script><script>alert(1)<\\/script>", html)

    def test_serve_visualizer_defaults_to_loopback(self) -> None:
        import inspect
        from graph_backlog.visualizer import serve_visualizer
        sig = inspect.signature(serve_visualizer)
        self.assertEqual(sig.parameters["host"].default, "127.0.0.1")

if __name__ == "__main__":
    unittest.main()
