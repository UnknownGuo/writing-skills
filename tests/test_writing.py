"""可公开的合成样例。运行 python3 -m unittest discover -s tests -v。"""
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

import check_routes

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "shared" / "工具"
sys.path.insert(0, str(TOOLS))
import lint_writing as lint


class WritingTest(unittest.TestCase):
    def setUp(self):
        workspace = TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.folder = Path(workspace.name)

    def check(self, content, suffix=".md", mode="paper"):
        path = self.folder / ("样稿 1" + suffix)
        path.write_text(content, encoding="utf-8")
        results = lint.lint(path, mode)
        self.assertEqual(path.read_text(encoding="utf-8"), content)
        return [(r["line"], r["column"], r["code"]) for r in results]

    def test_formats(self):
        for snippet, code in [
            ("载频3.5GHz。", "unit-space"), ("增益10dB。", "unit-space"),
            ("延迟5μs。", "unit-space"), ("30 %", "percent-space"),
            ("信号,时延", "zh-punct"), ("图中，，", "punct-repeat"),
            ("A\u200bB", "zero-width"), ("standarlized", "spelling"),
            ("Fig.6(a)", "fig-space"),
        ]:
            with self.subTest(snippet=snippet):
                self.assertEqual([r[2] for r in self.check(snippet)], [code])

    def test_valid_technical_notation(self):
        self.assertEqual(self.check(
            r"设备X50MHz，4.9 GHz，30%，0.5 m，1~ms，10\,dB。2×4，3 × 2，$x=2*3$，"
            r"$2\times 3$，$u^{*}$。Fig.~\ref{fig:a}，Table II，Equation (1)。"
            r"2x + 3y = 0；0x10；以上图像。snapshot 与 frame 的含义不同。"), [])

    def test_tex_label_text_is_not_prose(self):
        self.assertEqual(self.check(r"Eq.~\ref{eq:3GHz} and Tab.~\ref{tab:2x4}", ".tex"),
                         [(1, 1, "eq-ref"), (1, 23, "table-ref")])

    def test_multiplication_is_review_only(self):
        for item in ("2x4", "2 X 4", "2*4", "2 x 4 x 8"):
            with self.subTest(item=item):
                self.assertEqual([x[2] for x in self.check(item)], ["multiply"] * (2 if "8" in item else 1))

    def test_tex_comments_math_and_line_numbers(self):
        text = r"""% 12GHz
\begin{align*}
  1x3 & = 10dB \\
\end{align*}
$2x3$ \(1x2\) \[2*3\] \verb|2x3| \label{2x3} % 30GHz
\begin{equation} 2x3 \end{equation}
\begin{verbatim}
2x3
\end{verbatim}
10\% 5GHz % 10GHz
3.5GHz % lint-ignore: unit-space
1GHz 30 \%"""
        self.assertEqual(self.check(text, ".tex"), [
            (10, 6, "unit-space"), (12, 1, "unit-space"), (12, 6, "percent-space")])

    def test_markdown_code_math_and_links(self):
        text = """`3GHz` and ``1x2``
~~~text
1GHz
~~~
```python
3*4
```
$$
3x4
$$
[x](https://example.org/3GHz) <!-- 3GHz -->
2x4 3GHz <!-- lint-ignore: multiply -->
`2x4` 5GHz
"""
        self.assertEqual(self.check(text), [(12, 5, "unit-space"), (13, 7, "unit-space")])

    def test_modes_and_advice(self):
        for mode, cases in (
            ("proposal", [("本项目采用", "project-subject"), ("本节先", "section-guide"),
                          ("基本满足", "compliance"), ("实测与模型对比", "model-comparison")]),
            ("paper", [("Tab. II", "table-ref"), ("Eq. (1)", "eq-ref"), ("per-MPC", "mpc"),
                       ("unrolled", "unfold"), ("Ours (0.292)", "method-value"),
                       ("doppler", "eponym"), ("3-fold", "times-fold"),
                       ("A, underscoring", "en-tail"), ("delves", "en-style")])):
            other = "paper" if mode == "proposal" else "proposal"
            for text, code in cases:
                with self.subTest(code=code):
                    self.assertEqual([x[2] for x in self.check(text, mode=mode)], [code])
                    self.assertEqual(self.check(text, mode=other), [])
        self.assertEqual([x[2] for x in self.check("见下图，射线跟踪奠定坚实基础。")],
                         ["relative-ref", "rt-name", "weak-tail"])

    def test_word_visible_text_and_table(self):
        path = self.folder / "修订.docx"
        xml = f"""<w:document xmlns:w="{lint.W[1:-1]}" xmlns:m="{lint.M[1:-1]}"><w:body>
<w:p><w:r><w:t>3.5</w:t></w:r><w:r><w:t>GHz</w:t></w:r></w:p>
<w:p><m:oMath><m:r><m:t>4x5</m:t></m:r></m:oMath>
<w:del><w:r><w:delText>4GHz</w:delText></w:r></w:del>
<w:moveFrom><w:r><w:t>4GHz</w:t></w:r></w:moveFrom></w:p>
<w:tbl><w:tr><w:tc><w:p><w:ins><w:r><w:t>5MHz</w:t></w:r></w:ins></w:p></w:tc></w:tr></w:tbl>
</w:body></w:document>"""
        with ZipFile(path, "w") as doc:
            doc.writestr("word/document.xml", xml)
        before = path.read_bytes()
        self.assertEqual([(r["unit"], r["line"], r["match"]) for r in lint.lint(path, "paper")],
                         [("paragraph", 1, "3.5GHz"), ("paragraph", 3, "5MHz")])
        self.assertEqual(before, path.read_bytes())

    def test_comment_id_order_prefix_xml_and_revision(self):
        try:
            import docx
        except ImportError:
            self.skipTest("读改稿.py 需要 python-docx")
        import 读改稿 as reader
        from docx.oxml import parse_xml
        doc = docx.Document()
        p = doc.add_paragraph("原段落")
        uri = lint.W[1:-1]
        for xml in [
                '<w:commentRangeStart w:id="5"/>',
                '<w:del><w:r><w:delText>旧</w:delText></w:r></w:del>',
                '<w:ins><w:r><w:t>新</w:t></w:r></w:ins>']:
            p._p.append(parse_xml(re.sub(r"^<w:(\w+)", rf'<w:\1 xmlns:w="{uri}"', xml)))
        self.assertEqual(reader.versions(p._p), ("原段落旧", "原段落新"))
        path = self.folder / "批注.docx"
        with ZipFile(path, "w") as z:
            z.writestr("word/comments.xml", f"""<c:comments xmlns:c="{uri}">
<c:comment c:author="A &amp; B" c:id="5"><c:p><c:r><c:t>比较 &lt; </c:t></c:r>
<c:r><c:t>3 dB</c:t></c:r></c:p></c:comment></c:comments>""")
        out = io.StringIO()
        with redirect_stdout(out):
            reader.comments(path, doc)
        for expected in ("A & B", "ID 5", "比较 < 3 dB", "原段落新"):
            self.assertIn(expected, out.getvalue())

    def test_cli_exit_codes(self):
        path = self.folder / "段 落.txt"
        def run(file):
            return subprocess.run([sys.executable, str(TOOLS / "lint_writing.py"),
                                   "--mode", "paper", "--json", str(file)],
                                  capture_output=True, text=True)
        for source, status, levels in (("2×4", 0, []), ("2x4", 0, ["review"]),
                                        ("3GHz", 1, ["format"])):
            path.write_text(source, encoding="utf-8")
            result = run(path)
            self.assertEqual(result.returncode, status, result.stderr)
            self.assertEqual([x["level"] for x in json.loads(result.stdout)], levels)
        self.assertEqual(run(path.with_suffix(".pdf")).returncode, 2)
        self.assertEqual(run(path.with_suffix(".tex")).returncode, 2)
        corrupt = path.with_suffix(".docx")
        corrupt.write_text("invalid")
        self.assertEqual(run(corrupt).returncode, 2)

    def test_rule_ids_unique(self):
        codes = [x[0] for x in lint.COMMON + lint.PAPER + lint.PROPOSAL]
        self.assertEqual(len(codes), len(set(codes)))

    def test_route_scoring(self):
        rows = [[i, skill, ref] for i, (_, skill, ref) in enumerate(check_routes.CASES, 1)]
        for _, skill, ref in rows:
            if skill is not None:
                self.assertTrue((ROOT / skill / ref).is_file(), ref)
        self.assertFalse(check_routes.score(rows[::-1]))
        with self.assertRaises(ValueError):
            check_routes.score(rows[:-1])
        with self.assertRaises(ValueError):
            check_routes.score(rows + rows[:1])
        rows[0][1:] = [None, None]
        rows[-1][1:] = ["writing-paper", "论文写作规范.md"]
        self.assertEqual(set(check_routes.score(rows)), {1, len(rows)})

    def test_skill_resources(self):
        for name in ("writing-paper", "writing-proposal"):
            folder = ROOT / name
            entry = (folder / "SKILL.md").read_text(encoding="utf-8")
            linked = set(re.findall(r"\]\(([^)]+\.md)\)", entry))
            for path in folder.rglob("*.md"):
                if path.name != "SKILL.md" and "shared" not in path.parts:
                    self.assertIn(path.relative_to(folder).as_posix(), linked)
            for path in (ROOT / "shared").glob("*.md"):
                self.assertIn("shared/" + path.name, linked)
            for relative in linked | {"shared/工具/lint_writing.py", "shared/工具/读改稿.py"}:
                self.assertTrue((folder / relative).is_file(), relative)
        for folder in ("writing-paper", "writing-proposal", "shared"):
            for path in (ROOT / folder).rglob("*.md"):
                body = path.read_text(encoding="utf-8")
                self.assertLessEqual(len(body.encode()), 12288, path)
                for ref in re.findall(r"\]\(([^)]+\.md)\)|`(\.{1,2}/[^`]+\.md)`", body):
                    link = ref[0] or ref[1]
                    if link.startswith("../archive/"):
                        continue
                    self.assertTrue((path.parent / link).is_file(), (path, link))


if __name__ == "__main__":
    unittest.main()
