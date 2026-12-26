"""列出 Word 正文的修订、批注和跨版文字差异。

用法：python3 读改稿.py <批注版.docx> [上一版.docx]
- 修订：逐段给出"旧【…】→新【…】"（含公式里的修订）。
- 批注：批注人、批注内容和所在段落开头。
- 给出上一版时，比较两版接受修订后的正文文字（跳过公式表）。对照修订清单另查未开修订的改动。
  Word 重新保存会带来与用户意图无关的差异：公式里 − 变成 -、粗体 𝐮 变成 u、数学字体写成 Cambria Math、
  相邻的两个表合并成一个表；这些不算用户的改动（见 ../Word公式与排版.md 第五节）。
"""
import difflib
import sys
import zipfile
from xml.etree import ElementTree as ET

import docx
from docx.oxml.ns import qn

M = "{http://schemas.openxmlformats.org/officeDocument/2006/math}"


def versions(el) -> tuple[str, str]:
    """(拒绝全部修订的文字, 接受全部修订的文字)。"""
    old, new = [], []
    for n in el.iter():
        if n.tag not in (qn("w:t"), qn("w:delText"), M + "t"):
            continue
        ancestors = {a.tag for a in n.iterancestors()}
        if qn("w:ins") not in ancestors:
            old.append(n.text or "")
        if qn("w:del") not in ancestors and n.tag != qn("w:delText"):
            new.append(n.text or "")
    return "".join(old), "".join(new)


def char_changes(old: str, new: str) -> list[str]:
    sm = difflib.SequenceMatcher(None, old, new, autojunk=False)
    return [f"…{old[max(0, a1 - 8):a1]}【{old[a1:a2]}】→【{new[b1:b2]}】"
            for op, a1, a2, b1, b2 in sm.get_opcodes() if op != "equal"]


def tracked(document) -> None:
    body = document.element.body
    counts = {t: len(list(body.iter(qn(t)))) for t in ("w:ins", "w:del", "w:rPrChange", "w:pPrChange", "w:commentReference")}
    print("统计：", counts)
    for p in body.iter(qn("w:p")):
        if p.find(".//" + qn("w:ins")) is None and p.find(".//" + qn("w:del")) is None:
            continue
        old, new = versions(p)
        print(f"\n段首：{new[:30] or old[:30]}")
        print("  旧：", old)
        print("  新：", new)
        for change in char_changes(old, new):
            print("   ", change)


def comments(path: str, document) -> None:
    with zipfile.ZipFile(path) as z:
        if "word/comments.xml" not in z.namelist():
            return
        root = ET.fromstring(z.read("word/comments.xml"))
    anchors = {}
    for p in document.element.body.iter(qn("w:p")):
        for ref in p.iter(qn("w:commentRangeStart"), qn("w:commentReference")):
            old, new = versions(p)
            anchors.setdefault(ref.get(qn("w:id")), (new or old)[:40])
    print("\n批注：")
    for comment in root.iter(qn("w:comment")):
        cid = comment.get(qn("w:id"))
        author = comment.get(qn("w:author"), "匿名")
        paragraphs = []
        for p in comment.iter(qn("w:p")):
            paragraphs.append("".join(n.text or "" for n in p.iter()
                                      if n.tag in (qn("w:t"), M + "t")))
        text = "\n      ".join(paragraphs)
        print(f"  [{author}] ID {cid} {text}\n      位置：{anchors.get(cid, '?')}")


def untracked(document, previous_path: str) -> None:
    def paragraphs(doc):
        out = []
        for el in doc.element.body.iterchildren():
            if el.tag == qn("w:tbl") and el.find(".//" + M + "oMath") is not None:
                continue
            if el.tag in (qn("w:p"), qn("w:tbl")):
                text = versions(el)[1].strip()
                if text:
                    out.append(text)
        return out
    a, b = paragraphs(docx.Document(previous_path)), paragraphs(document)
    print("\n跨版文字差异（两版均按接受修订后比较，含已列修订，公式表除外）：")
    for op, a1, a2, b1, b2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == "equal":
            continue
        if op == "replace" and a2 - a1 == b2 - b1:
            for x, y in zip(a[a1:a2], b[b1:b2]):
                print(f"  改：{y[:24]}… " + "；".join(char_changes(x, y)))
        else:
            for x in a[a1:a2]:
                print("  删：", x[:80])
            for y in b[b1:b2]:
                print("  增：", y[:80])


if __name__ == "__main__":
    doc = docx.Document(sys.argv[1])
    tracked(doc)
    comments(sys.argv[1], doc)
    if len(sys.argv) > 2:
        untracked(doc, sys.argv[2])
