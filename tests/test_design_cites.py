#!/usr/bin/env python3
# Copyright 2026 yangchenghan2515
# SPDX-License-Identifier: Apache-2.0
"""design_cites.py 的最小测试：三档各判对，数字边界不误中，输入写错退出 2。
跑法：python3 tests/test_design_cites.py（也可以 pytest）。"""
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "design_cites.py"
DESIGN = """# 设计稿
上一轮 RUN-B 是 41/300 对 58/300，没看出差别。
别处提到 0.263 这个数。
这里的 1112/400 和 12/400、212/40 都不算。
分两行写：8/40
和 12/40 不在同一行。
单个数 77/100 出现过。
第 3 节讲 abc（筛掉的整数 3 和两字符旧名 ab 不该命中这里）。
两臂都是 33/50 和 33/50。
见 12.1 节与图 15.2，日期 2026-12-15，12/100 对 15/100，-12、12%、1/12、2/15、0.12、0.15 也不算。
英文句末：77/200 vs 88/200.
负数 -0.333 出现过。
an action item, react, warmup; arm-A 组。
版本 v1.5、Bar2.5 和 W12、W15，共 12,000 行。
中文紧贴：结果是2.5倍。
千分位 1,204 和 1,506 行；大小 21B 和 27B，步长 21e-4、27e-4，日期 21-27。
共 31 行、37 列；变量 45_a 和 46_b。
命中率 52% 对 55%。
61 对 0.75。
"""
ROWS = "\n".join([
    "# 日志位置\t主结果\t其余数字\t旧名",
    "LOG-a:212\t41/300 58/300\t\tRUN-B",         # 第三档：一对数同一行
    "LOG-a:87\t5/9 6/9\t0.263 3\tab",             # 第二档：只中其余数字；3 不带 / 或小数点、ab 不到 3 字符，不参与
    "LOG-b:60\t12/40 8/40\t\t",                      # 第二档：两个数分在两行；1112/400、12/400、212/40 不算中
    "LOG-b:70\t77/100\t\t",                          # 第二档：主结果不是一对数，中了也到不了第三档
    "LOG-b:80\t3/7 4/7\t0.99\tno-such-arm",          # 第一档：全部 0 命中
    "LOG-b:90\t1/2 1/3\t\trun-b",                     # 第二档：旧名不分大小写
    # 同数、数字边界、旧名边界
    "LOG-b:100\t12/40 12/40\t\t",                   # 第二档：两臂同数只出现一处，不进第三档
    "LOG-b:110\t33/50 33/50\t\t",                   # 第三档：两臂同数在同一行出现两处
    "LOG-b:120\t12 15\t\t",                         # 第一档：12.1、15.2、2026-12-15、12/100、-12、12%、1/12、0.12、W12、W15、12,000 都不算中
    "LOG-b:130\t77/200 88/200\t\t",                 # 第三档：句末的「88/200.」照中
    "LOG-b:140\t\t0.333\t",                         # 第一档：-0.333 不算中 0.333
    "LOG-b:150\t\t\tact",                           # 第一档：act 不中 action、react
    "LOG-b:160\t\t\tzzz-none,arm",                  # 第二档：旧名栏按英文逗号分开；arm 中 arm-A，不中 warmup
    # 数字前紧贴英文字母（v1.5、Bar2.5、W12）或后接千分位（12,000）不算中；中文紧贴照中
    "LOG-b:170\t1.5 3.5\t\t",                      # 第一档：v1.5 不算中 1.5
    "LOG-b:190\t204 506\t\t",                    # 第一档：1,204、1,506 不算中 204、506
    "LOG-b:210\t31 37\t\t",                      # 第二档：一对裸整数，同一行都中也不进第三档
    "LOG-b:230\t52% 55%\t\t",                    # 第三档：百分数对
    "LOG-b:240\t61 0.75\t\t",                    # 第三档：一个裸整数配一个小数
    "LOG-b:220\t45 46\t\t",                      # 第一档：45_a、46_b 不算中
    "LOG-b:200\t21 27\t\t",                      # 第一档：21B、21e-4、21-27 都不算中
    "LOG-b:180\t\t2.5\t",                          # 第二档：只中「是2.5倍」，不中 Bar2.5
])


def run(rows, design=DESIGN, extra=()):
    with tempfile.TemporaryDirectory() as tmp:
        t, d = Path(tmp) / "r.tsv", Path(tmp) / "d.md"
        t.write_text(rows + "\n", encoding="utf-8")
        d.write_text(design, encoding="utf-8")
        return subprocess.run([sys.executable, str(SCRIPT), str(t), str(d), *extra], capture_output=True, text=True), str(d)


def test_tiers():
    r, d = run(ROWS)
    assert r.returncode == 0, r.stderr
    out = r.stdout.splitlines()
    assert out[0] == f"查过的设计稿：{d}", out[0]
    want = {
        "LOG-a:212": ("第三档", f"{d}:2"),
        "LOG-a:87": ("第二档", f"{d}:3「0.263」"),
        "LOG-b:60": ("第二档", f"{d}:5「8/40」；{d}:6「12/40」"),
        "LOG-b:70": ("第二档", f"{d}:7「77/100」"),
        "LOG-b:80": ("第一档", "—"),
        "LOG-b:90": ("第二档", f"{d}:2「run-b」"),
        "LOG-b:100": ("第二档", f"{d}:6「12/40」"),
        "LOG-b:110": ("第三档", f"{d}:9"),
        "LOG-b:120": ("第一档", "—"),
        "LOG-b:130": ("第三档", f"{d}:11"),
        "LOG-b:140": ("第一档", "—"),
        "LOG-b:150": ("第一档", "—"),
        "LOG-b:160": ("第二档", f"{d}:13「arm」"),
        "LOG-b:170": ("第一档", "—"),
        "LOG-b:190": ("第一档", "—"),
        "LOG-b:210": ("第二档", f"{d}:17「31、37」"),
        "LOG-b:230": ("第三档", f"{d}:18"),
        "LOG-b:240": ("第三档", f"{d}:19"),
        "LOG-b:220": ("第一档", "—"),
        "LOG-b:200": ("第一档", "—"),
        "LOG-b:180": ("第二档", f"{d}:15「2.5」"),
    }
    got = {line.split(" | ")[1]: line for line in out[1:-1]}
    assert set(got) == set(want), got
    for loc, (tier, hits) in want.items():
        assert got[loc].startswith(tier), got[loc]
        assert got[loc].endswith(" | " + hits), got[loc]
    assert out[-1] == "第一档 8 条，第二档 8 条，第三档 5 条", out[-1]


def test_pair_split_across_designs_not_third():
    # 两个数分在两份设计稿里，不进第三档；两份的命中都列出来
    with tempfile.TemporaryDirectory() as tmp:
        d2 = Path(tmp) / "d2.md"
        d2.write_text("另一份稿只写了 6/11\n", encoding="utf-8")
        r, d = run("LOG-b:170\t5/11 6/11\t\t", design="这份稿只写了 5/11\n", extra=(str(d2),))
    assert r.returncode == 0, r.stderr
    assert r.stdout.splitlines()[1] == f"第二档 只提到名字或别的数 | LOG-b:170 | {d}:1「5/11」；{d2}:1「6/11」", r.stdout


def test_rejects_exit_2():
    for label, rows, want in (("三栏", "LOG-a:1\t41/300 58/300\tRUN-B", "要四栏"),
                              ("数字连写", "LOG-a:1\t41/300对58/300\t\t", "不认"),
                              ("名字写进数字栏", "LOG-a:1\t41/300 58/300\tRUN-B\t", "不认"),
                              # 单个千分位数：按英文逗号切会变成一对数 1 和 200，静默进第三档
                              ("千分位逗号", "LOG-a:1\t1,200\t\t", "千分位不加逗号"),
                              ("主结果三个数（TAB 敲成空格）", "LOG-a:1\t41/300 58/300 0.263\t\tRUN-B", "主结果最多两个数"),
                              ("日志位置空着", "\t41/300 58/300\t\tRUN-B", "日志位置一栏空着"),
                              ("筛完没有能查的词", "LOG-a:1\t\t3 5\tab", "没有能查的词"),
                              ("没有数据行", "# 只有表头", "没有数据行")):
        r, _ = run(rows)
        assert r.returncode == 2 and want in r.stderr, (label, r.returncode, r.stdout, r.stderr)
    r, _ = run(ROWS, extra=("/nonexistent/design.md",))
    assert r.returncode == 2 and "读不了" in r.stderr, r
    r2 = subprocess.run([sys.executable, str(SCRIPT)], capture_output=True, text=True)
    assert r2.returncode == 2, r2


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
