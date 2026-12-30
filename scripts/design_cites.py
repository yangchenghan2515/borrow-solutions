#!/usr/bin/env python3
# Copyright 2026 yangchenghan2515
# SPDX-License-Identifier: Apache-2.0
"""设计形态的附表「设计里没引的旧结果」分三档。规则原文在 references/scan-tried.md「设计形态：查设计稿有没有引用这些旧结果」。

用法：design_cites.py <旧结果.tsv> <设计稿.md> [<设计稿.md> ...]
旧结果.tsv 一行一条旧结果，四栏用 TAB 分开（空行和 # 开头的行跳过）：
  日志位置 <TAB> 主结果 <TAB> 其余数字 <TAB> 旧名
  例：LOG-a:212	41/300 58/300	0.263 0.314	RUN-B run-b
  - 日志位置：必填。
  - 主结果：主比较两臂的那一对，两个数用空格分开；主结果不是一对数就照写（一个数或空着），这条最多到第二档；超过两个数报错。
  - 其余数字、旧名：用空格或「、」分开（旧名也可以用英文逗号），可以空着。脚本自己筛：其余数字只用带「/」或小数点的，
    旧名只用 3 个字符及以上的；筛完这一条一个能查的词都没有（主结果也空着），报错。
  - 数字只认 12、0.263、41/300、42% 这类写法；写成别的（如「41/300对58/300」连在一起、千分位「1,200」）报错退出，不静默当成没引。
输出（stdout）：第一行列查过的设计稿；然后每条旧结果一行「档位 | 日志位置 | 命中」；最后一行是各档条数。
  第一档 没引结果：全部 0 命中。
  第三档 引了结果：主结果是一对数，两个数在同一份设计稿的同一行都命中（两臂同数，如 12/40 12/40，要同一行出现两处；两个都是裸整数的最多到第二档，同一行碰巧有 12 和 15 太常见）；命中栏写这些行。
  第二档 只提到名字或别的数：其余有命中的；命中栏写「文件:行号「命中的词」」，读者自己看那一处引没引到。
  数字按数字边界匹配：前面不是数字、小数点、「/」或「-」（12 不中 1/12、2026-12、-12），后面不是数字或「%」，也不是「.」「/」接数字
  （12 不中 12.1、12/100、12%；句末的「12.」照中）。千分位（200 不中 1,200）、紧跟字母（12 不中 12B、12e-4）、日期和区间（12-15）、紧贴逗号的一对数（41/300,58/300）也不算中：
  拿不准就当没中，留在第一、二档让人看，不静默算成引了。旧名不分大小写；首尾是英文字母或数字的，要求两边不是字母数字（act 不中 action）。
退出码：0 跑完；2 参数错、文件读不了、tsv 没有数据行，或某行不是四栏、日志位置空着、数字写法不认、主结果超过两个数、筛完没有能查的词。
局限：只判数字和名字出没出现，不判引得对不对；设计稿换写法（如百分比）会判成没引。
"""
import re
import sys

NUM = re.compile(r"-?\d+(?:\.\d+)?(?:/\d+(?:\.\d+)?)?%?")


def tokens(cell, sep=r"[\s、，]+"):
    """数字栏不按英文逗号切：「1,200」整个交给 NUM 报错，不劈成 1 和 200。"""
    return [x for x in re.split(sep, cell) if x]


def num_hits(n, line):
    return len(re.findall(r"(?<![A-Za-z0-9_./-])(?<![0-9],)" + re.escape(n) + r"(?![0-9%A-Za-z_]|[./,-][0-9])", line))


def name_hit(x, line):
    edge = r"(?<![A-Za-z0-9])" if re.match(r"[A-Za-z0-9]", x) else ""
    tail = r"(?![A-Za-z0-9])" if re.search(r"[A-Za-z0-9]$", x) else ""
    return re.search(edge + re.escape(x) + tail, line, re.I) is not None


def bad_row(tsv, no, msg):
    print(f"{tsv}:{no}: {msg}", file=sys.stderr)
    return 2


def main(argv):
    if len(argv) < 2:
        print(__doc__.split("\n\n")[0] + "\n用法：design_cites.py <旧结果.tsv> <设计稿.md> [...]", file=sys.stderr)
        return 2
    tsv, designs = argv[0], argv[1:]
    try:
        rows_raw = open(tsv, encoding="utf-8").read().splitlines()
        docs = {d: open(d, encoding="utf-8").read().splitlines() for d in designs}
    except (OSError, UnicodeDecodeError) as e:
        print(f"读不了文件：{e}", file=sys.stderr)
        return 2
    rows = []
    for no, raw in enumerate(rows_raw, 1):
        if not raw.strip() or raw.startswith("#"):
            continue
        cols = raw.split("\t")
        if len(cols) != 4:
            print(f"{tsv}:{no}: 要四栏（日志位置、主结果、其余数字、旧名，TAB 分开，空栏也留 TAB），现在 {len(cols)} 栏", file=sys.stderr)
            return 2
        loc, main_, others, names = (c.strip() for c in cols)
        if not loc:
            return bad_row(tsv, no, "日志位置一栏空着：写这条旧结果在日志里的位置（如 LOG-a:212），附表要用")
        pair = tokens(main_)
        bad = [x for x in pair + tokens(others) if not NUM.fullmatch(x)]
        if bad:
            return bad_row(tsv, no, f"主结果、其余数字两栏只写数字（如 41/300 58/300，千分位不加逗号），不认：{bad}")
        if len(pair) > 2:
            return bad_row(tsv, no, f"主结果最多两个数（主比较两臂那一对），现在 {len(pair)} 个：{pair}；"
                                    f"别的数写进其余数字一栏，也看看是不是把 TAB 敲成了空格")
        others = [x for x in tokens(others) if "/" in x or "." in x]
        names = [x for x in tokens(names, r"[\s、，,]+") if len(x) >= 3]
        if not (pair or others or names):
            return bad_row(tsv, no, "这条筛完没有能查的词（主结果空着，其余数字没有带「/」或小数点的，旧名没有 3 个字符及以上的）："
                                    "补上主结果或旧名，不然只能判成没引")
        rows.append((loc, pair, others, names))
    if not rows:
        print(f"{tsv}: 没有数据行（空行和 # 开头的行都跳过了）", file=sys.stderr)
        return 2
    print("查过的设计稿：" + "、".join(designs))
    count = {1: 0, 2: 0, 3: 0}
    for loc, pair, others, names in rows:
        hits, third = [], []
        for path, lines in docs.items():
            for i, line in enumerate(lines, 1):
                found = [n for n in dict.fromkeys(pair + others) if num_hits(n, line)] + [x for x in names if name_hit(x, line)]
                if found:
                    hits.append(f"{path}:{i}「{'、'.join(found)}」")
                need = 2 if len(pair) == 2 and pair[0] == pair[1] else 1
                if len(pair) == 2 and any(c in n for n in pair for c in "/.%") and all(num_hits(n, line) >= need for n in pair):
                    third.append(f"{path}:{i}")
        tier = 3 if third else 2 if hits else 1
        count[tier] += 1
        label = {1: "第一档 没引结果", 2: "第二档 只提到名字或别的数", 3: "第三档 引了结果"}[tier]
        print(f"{label} | {loc} | {'；'.join(third or hits) or '—'}")
    print(f"第一档 {count[1]} 条，第二档 {count[2]} 条，第三档 {count[3]} 条")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
