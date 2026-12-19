"""Test parsowania źródła diagramu: python3 -B -m unittest discover -s scripts"""
import unittest

from render_diagram import parse_source


class ParseSourceTest(unittest.TestCase):
    def test_reads_icons_with_spaces_in_label(self):
        markdown = 'x\n```mermaid\nsequenceDiagram\n    %% icon Chat input: chat\n    A->>B: hej\n```\n'
        source, icons = parse_source(markdown)
        self.assertEqual(icons, {'Chat input': 'chat'})
        self.assertIn('A->>B: hej', source)

    def test_rejects_file_without_sequence_diagram(self):
        for markdown in ('brak bloku', '```mermaid\nflowchart LR\n```\n'):
            with self.assertRaises(ValueError):
                parse_source(markdown)


if __name__ == '__main__':
    unittest.main()
