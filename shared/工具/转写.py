#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 whisper.cpp 的 SRT 合并成可读的逐字稿 markdown。

用法：
    python3 转写.py <录文件名.srt> [...]

输出：同名 _逐字稿.md，每段一段话，开头标段首时间（回听用）。
不做语义改写：只合并、去掉明显的幻觉句（如字幕组口号）。
"""
import os
import re
import sys

# whisper 在静音或片尾容易吐出的整句幻觉
JUNK = ["请不吝点赞", "订阅 转发", "打赏支持明镜", "点点栏目", "明镜与点点",
        "字幕由", "Amara.org"]

TS = re.compile(r"(\d{2}):(\d{2}):(\d{2}),(\d{3}) --> (\d{2}):(\d{2}):(\d{2}),(\d{3})")


def parse_srt(path):
    raw = open(path, encoding="utf-8").read()
    out = []
    for block in raw.split("\n\n"):
        lines = [x for x in block.strip().split("\n") if x.strip()]
        if len(lines) < 3:
            continue
        m = None
        for i, line in enumerate(lines[:2]):
            m = TS.search(line)
            if m:
                text = " ".join(lines[i + 1:]).strip()
                break
        if not m:
            continue
        g = [int(x) for x in m.groups()]
        a = g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000
        e = g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000
        if any(j in text for j in JUNK):
            continue
        out.append((a, e, text))
    return out


def merge(seg, max_chars=120, gap=1.6, max_span=75):
    """把短句合成段落：间隔超过 gap 秒、或一段太长时断开。"""
    paras, cur = [], None
    for a, e, t in seg:
        if cur is None:
            cur = [a, e, t]
            continue
        too_long = len(cur[2]) >= max_chars or (e - cur[0]) > max_span
        if (a - cur[1]) > gap or too_long:
            paras.append(cur)
            cur = [a, e, t]
        else:
            joiner = "" if cur[2].endswith(("，", "。", "？", "！")) else "，"
            cur[2] = cur[2] + joiner + t
            cur[1] = e
    if cur:
        paras.append(cur)
    return paras


def stamp(t):
    return "%02d:%02d" % (int(t // 60), int(t % 60))


def main(paths):
    for p in paths:
        stem = p[:-4] if p.endswith(".srt") else p
        seg = parse_srt(stem + ".srt")
        paras = merge(seg)
        head = [
            "# 逐字稿：%s" % os.path.basename(stem),
            "",
            "共 %d 段，合并为 %d 段。时间戳是段首，回听核对用。" % (len(seg), len(paras)),
            "这是 ASR 逐字稿，没有做语义改写。专有名词、同音字可能有错，"
            "写进规范前要回听确认。",
            "",
        ]
        body = ["**%s**　%s" % (stamp(a), t) for a, e, t in paras]
        dst = stem + "_逐字稿.md"
        open(dst, "w", encoding="utf-8").write("\n".join(head) + "\n" + "\n\n".join(body) + "\n")
        print("%s  %d -> %d 段" % (dst, len(seg), len(paras)))


if __name__ == "__main__":
    main(sys.argv[1:])
