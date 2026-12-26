"""不带参数时仅显示题目。参数为独立会话返回的 JSON 文件时，按序号评分。"""
import argparse
import json
from pathlib import Path

CASES = json.loads(Path(__file__).with_name("routes.json").read_text(encoding="utf-8"))


def score(rows):
    """每题只接收一次结果。缺项、重复题号与额外题号单独报错。"""
    predictions = {}
    if not isinstance(rows, list):
        raise ValueError("请提供由多条 [序号, 技能, 首选文件] 组成的数组")
    for row in rows:
        if not isinstance(row, list) or len(row) != 3:
            raise ValueError(f"格式错误 {row!r}")
        number, skill, reference = row
        if type(number) is not int or not 1 <= number <= len(CASES) or number in predictions:
            raise ValueError(f"题号错误或重复 {number!r}")
        predictions[number] = [skill, reference]
    missing = set(range(1, len(CASES)+1)) - predictions.keys()
    if missing:
        raise ValueError(f"缺少题号 {sorted(missing)}")
    misses = {}
    for i, (_, skill, ref) in enumerate(CASES, 1):
        if predictions[i] != [skill, ref]:
            misses[i] = {"实际": predictions[i], "预期": [skill, ref]}
    return misses


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("answers", nargs="?", type=Path)
    args = parser.parse_args()
    if not args.answers:
        print("只读两个 SKILL.md。每题返回 [序号,技能名,首选文件相对路径]，无关任务后两项填 null。合成 JSON 数组。")
        for number, (question, _, _) in enumerate(CASES, 1):
            print(f"{number}. {question}")
        return 0
    try:
        misses = score(json.loads(args.answers.read_text(encoding="utf-8")))
    except (OSError, ValueError) as e:
        parser.error(str(e))
    print(f"技能和首选文件均匹配 {len(CASES)-len(misses)}/{len(CASES)}")
    for number, diff in misses.items():
        print(number, diff)
    return int(bool(misses))


if __name__ == "__main__":
    raise SystemExit(main())
