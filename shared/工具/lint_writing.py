"""只读检查论文或项目正文。Python 3.9+，只用标准库。

按源文件行或 Word 正文段落定位。format 是可定位的格式候选，
review 需要上下文判断。无命中不代表已人工核实技术内容或版式。
"""
import argparse
from bisect import bisect_right
import json
from pathlib import Path
import re
import sys
from xml.etree import ElementTree as ET
from zipfile import BadZipFile, ZipFile

# 规则按交付物分组。保留原文，只报告命中位置。
COMMON = [
    ("unit-space", "format",
     r"(?<![A-Za-z0-9_.])\d+(?:\.\d+)?(?:[kMGT]?Hz|dBm?|[μµunm]?s|[μµncmk]?m|[mk]?W|[mk]?V|rad|[kMG]?bit/s)(?![A-Za-z0-9_])",
     "核对数值与单位间的空格"),
    ("percent-space", "format", r"(?<![\d.])\d+(?:\.\d+)?[ \t\u00a0]+\\?%", "百分号紧跟数字"),
    ("zh-punct", "format", r"(?<=[一-鿿])[,;:!?](?=[一-鿿])", "中文正文用全角标点"),
    ("punct-repeat", "format", r"[，。；：、]{2,}|,,", "检查重复标点"),
    ("zero-width", "format", r"[\u200b\ufeff]", "核对零宽字符"),
    ("multiply", "review", r"(?<![A-Za-z0-9_.])(?!0[xX][0-9a-fA-F])\d+(?:\.\d+)?[ \t]*[xX*][ \t]*(?=\d)",
     "尺寸或乘法优先用 ×，保留变量、编号与代码"),
    ("relative-ref", "review", r"(?:如|见|由|根据)?(?:上图|下图|上表|下表|前式)(?!面|述|示|达|像)",
     "正文引用给出实际编号"),
    ("weak-tail", "review", r"奠定了?坚实(?:的)?基础|在一定程度上反映|提示可能存在",
     "检查是否有具体发现或必要的限定"),
    ("rt-name", "review", r"射线跟踪", "表示 ray tracing 时优先用射线追踪，原文引述除外"),
]
PAPER = [
    ("fig-space", "format", r"\bFig\.\d", "图号前留空格，LaTeX 可用 ~"),
    ("table-ref", "review", r"\bTab\.[ ~]*(?=[IVXLCDM\d]|\\ref)", "正文按模板核对 Table"),
    ("eq-ref", "review", r"\bEq\.[ ~]*(?=[(\d]|\\)", "句中用括号编号，句首用 Equation"),
    ("spelling", "format", r"\bstandarlized\b", "核对 standardized 的拼写"),
    ("eponym", "review", r"\b(?:doppler|gaussian|fourier|rician|rayleigh|tikhonov)\b",
     "人名导出词通常首字母大写"),
    ("mpc", "review", r"\bper-MPC\b", "逐径响应可写 delay response of an individual MPC"),
    ("unfold", "review", r"\bunroll(?:s|ed|ing)?\b", "术语指深度展开时按当前稿件核对 unfold"),
    ("method-value", "review", r"\b[A-Z][A-Za-z0-9-]+ +\(\d+\.\d+\)", "核对是否在方法名后括注数值"),
    ("en-tail", "review", r"(?i),\s*(?:thereby paving the way|underscoring|showcasing)\b",
     "保留有依据的结果，检查句尾是否泛化"),
    ("en-style", "review", r"(?i)\b(?:delv(?:e[sd]?|ing)|pivotal|serves as|extensive experiments|may potentially suggest)\b",
     "按语义判断是否需要具体化，术语与有用限定保留"),
    ("times-fold", "review", r"\b\d+(?:\.\d+)?-fold\b", "倍数可用 ×，与交叉验证等技术概念区分"),
]
PROPOSAL = [
    ("project-subject", "review", r"本项目(?:将|选择|采用|设计|拟|计划|通过|提出|利用|实现)",
     "可直接以系统、方法或部件作主语，任务书原文除外"),
    ("section-guide", "review", r"本[节章](?:先|首先|主要介绍|将介绍|回答|只确定)", "直接说明技术内容"),
    ("model-comparison", "review", r"实测与模型(?:的)?(?:对比|比较)", "核对是实测与仿真结果对比还是模型间比较"),
    ("compliance", "review", r"基本满足|预计优于|已通过实测验证", "按任务书核对判据、证据来源与工况覆盖"),
]

# 以等长空白屏蔽非正文，保留换行和原文件列号。先处理注释和代码，再处理数学。
TEX_SKIP = re.compile(
    r"\\begin\{(?P<env>verbatim\*?|lstlisting|minted|comment|thebibliography)\}.*?\\end\{(?P=env)\}"
    r"|\\verb\*?(?P<sep>[^\w\s]).*?(?P=sep)"
    r"|\\(?:label|(?:eq|auto|page)?ref|cite\w*|url|includegraphics|input|include|bibliography|href)"
    r"(?:\[[^\]]*\])*\{[^{}]*\}|\\\\|\\%|%[^\n]*", re.S)
MD_SKIP = re.compile(
    r"^ {0,3}(?P<fence>`{3,}|~{3,})[^\n]*\n.*?(?:^ {0,3}(?P=fence)[`~]*[ \t]*$|\Z)"
    r"|<!--.*?-->|(?P<ticks>`+)[^\n]*?(?P=ticks)|\]\([^)\n]*\)"
    r"|https?://[^\s<>]+|^ *\[[^\]\n]+\]:[^\n]*", re.M | re.S)
MATH = re.compile(
    r"\\begin\{(?P<env>(?:equation|align(?:at)?|gather|multline|eqnarray|displaymath|math|flalign)\*?)\}"
    r".*?\\end\{(?P=env)\}|\\\[.*?\\\]|\\\(.*?\\\)"
    r"|(?<!\\)\$\$.*?(?<!\\)\$\$|(?<!\\)\$(?!\$)[^$]*?(?<!\\)\$", re.S)
IGNORE = re.compile(r"lint-ignore:\s*([a-z0-9-]+(?:\s*,\s*[a-z0-9-]+)*)")
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
M = "{http://schemas.openxmlformats.org/officeDocument/2006/math}"


def word_text(node):
    if node.tag in {W+"del", W+"moveFrom", W+"txbxContent", M+"oMath", M+"oMathPara"}:
        return "" if node.tag in {W+"del", W+"moveFrom"} else " "
    if node.tag == W+"t":
        return node.text or ""
    if node.tag in {W+"tab", W+"br", W+"cr"}:
        return " "
    return "".join(word_text(child) for child in node)


def paragraphs(path):
    with ZipFile(path) as doc:
        body = ET.fromstring(doc.read("word/document.xml")).find(W+"body")
    if body is None:
        raise ValueError("缺少 Word 正文")
    # 以 document.xml 中 w:p 的顺序计数，包含表格；排除已删除的整块内容。
    def visit(node, removed=False):
        removed = removed or node.tag in {W+"del", W+"moveFrom"}
        if node.tag == W+"p":
            yield "" if removed else word_text(node)
        for child in node:
            yield from visit(child, removed)
    yield from visit(body)


def text_lines(source, suffix):
    """返回每行可见文字及行末注释中选择忽略的规则。"""
    ignored = {}
    offsets = [0] + [m.end() for m in re.finditer("\n", source)]

    def blank(match):
        return re.sub(r"[^\n]", " ", match.group())

    def skip(match):
        part = match.group()
        if part.startswith((r"\ref{", r"\eqref{")):
            # 保留引用命令，便于识别 Eq.~\ref{...}，不检查标签内容。
            prefix = part.index("{") + 1
            return part[:prefix] + blank(match)[prefix:]
        if part.startswith(("%", "<!--")) and "\n" not in part:
            found = IGNORE.search(part)
            if found:
                line = bisect_right(offsets, match.start())
                ignored.setdefault(line, set()).update(re.split(r"\s*,\s*", found[1]))
        # 保留转义的百分号供格式规则判断
        return part if part == r"\%" else blank(match)

    if suffix == ".tex":
        source = TEX_SKIP.sub(skip, source)
    elif suffix == ".md":
        source = MD_SKIP.sub(skip, source)
    if suffix != ".txt":
        source = MATH.sub(blank, source)
    for line, content in enumerate(source.split("\n"), 1):
        yield line, content, ignored.get(line, ())


def lint(path, mode):
    suffix = path.suffix.lower()
    if suffix == ".docx":
        lines = ((i, p, ()) for i, p in enumerate(paragraphs(path), 1))
    elif suffix in {".tex", ".md", ".txt"}:
        lines = text_lines(path.read_text(encoding="utf-8-sig"), suffix)
    else:
        raise ValueError("请提供 .tex、.md、.txt 或 .docx 文件")
    rules = COMMON + {"paper": PAPER, "proposal": PROPOSAL}[mode]
    findings = []
    for line, content, ignored in lines:
        for code, level, pattern, advice in rules:
            if code in ignored:
                continue
            for match in re.finditer(pattern, content):
                findings.append(dict(file=str(path), unit="paragraph" if suffix == ".docx" else "line",
                                     line=line, column=match.start()+1, code=code,
                                     level=level, match=match.group(), advice=advice))
    return sorted(findings, key=lambda item: (item["line"], item["column"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=["paper", "proposal"], required=True)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("files", type=Path, nargs="+")
    args = parser.parse_args()
    results = []
    for path in args.files:
        try:
            results.extend(lint(path, args.mode))
        except (OSError, ValueError, BadZipFile, KeyError, ET.ParseError, RuntimeError) as exc:
            parser.error(f"{path}: {exc}")
    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        for item in results:
            print("{file}:{unit} {line}:{column} [{level}/{code}] {match} — {advice}".format(**item))
        print(f"共 {len(results)} 处待核对，未修改文件。")
    return int(any(item["level"] == "format" for item in results))


if __name__ == "__main__":
    sys.exit(main())
