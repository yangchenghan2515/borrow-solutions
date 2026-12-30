#!/usr/bin/env python3
# Copyright 2026 yangchenghan2515
# SPDX-License-Identifier: Apache-2.0
"""borrow-approach 报告的判定行格式检查。第 4 步报告写完后跑；规则原文在 SKILL.md 第 2 步第 6 条「缺口句」、第 3 步「结束后重判」和第 4 步。

用法：check_verdicts.py <报告.md>
退出码：0 合格；1 有问题（每处一行写进 stderr：行号、W 项、问题、怎么改）；2 参数错或报告读不了。
stdout：每个机制类判定行一行「括号读成：问句 → 候选」，退出 0 后拿它和问题卡的问句、候选对一次（查不出的两种错见「已知局限」）。

核这几件事（格式错了不报错，用户却照「够」做决定，所以交给脚本）：
 0. 报告要有「## 问题卡」一节（下面第 1 条的列表项、第 6 条的「候选：」只在这一节里读）。
 1. W 项全集和类型 = 问题卡里写成「W<n>（机制类）」「W<n>（工程类）」的各项（唯一来源；W<n> 后可以有加粗符号和空格，
    括号全角半角都认），问题卡没这样标就报错；「## 问题卡」一节里以 W<n> 开头的列表项，这个 W 项在哪里都没标类型的，报错；
    每个 W 项（含工程类）都要有判定行。
 2. 判定行 = 行首 `W<n>：` 或 `W<n>（第 3 步后）：`，接「够」或「不够」。像判定行、行首却多了列表符号、加粗、空格或半角冒号的，报错。
    同一个 W 项第 1、2 步的判定只能有一行，第 3 步后的重判也只能有一行（两种各一行可以并存），多了报错。
 2b. 「够」「不够」后面只接全角的「（」「；」「，」「。」或换行，免得「够呛」当成「够」。
 3. 判定行里要有顶层的「缺口：」（理由括号里的不算），用「；」和前文隔开。缺口写「无」，或一处一句、句首带四种标签之一、
    多处用「；」分开，标签后面要有内容；「不够」的项写「整项无合格行」，不另套标签。
 4. 机制类判定行行末要有括号，工程类不写括号。括号在行末、全角括号配对；括号里按「；」分条，每条恰好一个 ← 或 →；
    每条要么是「问：」开头的问句，要么是候选的四种写法之一（见「读法」），都不是的报错；
    「比过」里的名字要是同一问句下的候选，不能空着；「不够」的项没有合格行，括号里不写 ←；「够」的项至少有一个 ←、[冲突] 或 [设定不同]。
 5. 已判「够」的项：同一问句下任意两个候选，只要有一方没把对方列进「比过」，这一对就要在同一句 [候选未比] 里都出现；
    写成「→ [候选未比]」的候选，名字要出现在某一句 [候选未比] 缺口里（同组只有它一个候选时也查）；
    「不够」的项不写「→ [候选未比]」。
 6. 问题卡里这一项写了「候选：」的机制类项：判定行括号里认出的候选不到 2 个，报错；从「候选：」后面抽出的候选名
    （按「；」分，没有「；」按「、」或逗号分；每条取整条和第一个词）在括号里写成问句的，报错。

读法（只认写法，不看前后文猜）：
 - 问句 = 「问：」开头：「问：… ← <行>」（行后面不带括号），或「问：… → [设定不同]」「→ [冲突]」「→ [未解决]」；
   「不够」的项还可以写「问：… → 整项无合格行」。
 - 候选 = 不带「问：」：「← <行>（比过 …）」「← <行>（没和别的比过）」「→ 整项无合格行」「→ [候选未比]」。
 - 候选归它前面最近的问句（模板的顺序：问句在前，它的候选跟在后面）；括号开头就是候选的，报错。
 - 名字比对：候选名一字不差；在 [候选未比] 句里找名字时，名字首尾是英文字母或数字的要求两边不是字母数字（单字母候选 a、b 不会误中别的词）；
   一个候选名包在另一个里面时（「预热」和「不预热」），长的先遮掉再找短的。
已知局限：问题卡列了、判定行里没出现的候选查不出；问题卡这一项没写「候选：」时，候选误加「问：」（「问：b ← 行 2」「问：b → [未解决]」）
  当问句，漏配对，不报错（这两种 stdout 的分组能看出来）；「；」写在半角括号或「」里也当分隔符（只会误拒，会报出来）；
  括号里有一条写法不对时只报写法，不查配对，改好再跑才报；
  理由里有 ← / →（如「W2：够（A → B 的做法可借）」）会被当成箭头写错（误拒，会报出来）。
"""
import argparse
import re
import sys
from itertools import combinations

TAGS = ("[候选未比]", "[设定不同]", "[冲突]", "[未解决]")
VERDICT = re.compile(r"^(W\d+)((?:（第 3 步后）)?)：\s*(不够|够)(?=[（；，。]|\s*$)")
# 去掉列表符号、加粗、空格，冒号换成全角后就是判定行的行：格式写错了，不能当普通行跳过
NEAR = re.compile(r"^[\s>*+\-#\d.]*(W\d+)\s*\**\s*(?:[（(](?!\s*(?:机制类|工程类)\s*[）)])[^）)]*[）)])?\s*\**\s*[:：]\s*\**\s*(?:不够|够)")
# 「## 结论」「## 已知缺口」里会写「W1（都试过）：够，……」这类说明，括号里不是「第 3 步」的不当判定行
NOTE_LINE = re.compile(r"^[\s>*+\-#\d.]*W\d+\s*\**\s*[（(](?!\s*第?\s*[3三]\s*步)")
NONE_ROW = "整项无合格行"
UNCMP = "[候选未比]"
Q = "问："
CARD_KIND = re.compile(r"W(\d+)\**\s*[（(]\s*(机制类|工程类)\s*[）)]")
# 「## 问题卡」一节里以 W<n> 开头的列表项
CARD_HEAD = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s*\**(W\d+)(?!\d)")
CAND_KW = re.compile(r"候选\**\s*[：:]")
CAND_ALONE = re.compile(r"^\s*(?:(?:[-*+]|\d+[.)])\s*)?\**候选\**\s*[：:]")   # 另起一行写的「候选：」
GAP_HINT = "若后半句是前一条缺口的补充说明，句内改用逗号；独立缺口才用「；」分隔"


def split_top(s, sep="；"):
    """按不在全角括号里的分隔符切。"""
    out, depth, cur = [], 0, []
    for ch in s:
        depth += (ch == "（") - (ch == "）")
        if ch == sep and depth == 0:
            out.append("".join(cur))
            cur = []
        else:
            cur.append(ch)
    out.append("".join(cur))
    return out


def trailing_paren(s):
    """s 以「）」结尾时 → (配对的「（」的位置, 括号里的文字)；否则 None。"""
    s = s.rstrip()
    if not s.endswith("）"):
        return None
    depth = 0
    for i in range(len(s) - 1, -1, -1):
        depth += (s[i] == "）") - (s[i] == "（")
        if depth == 0:
            return i, s[i + 1:-1]
    return None


def word(name):
    """name 首尾是英文字母或数字时，要求两边不是字母数字：a 不中 data。"""
    return ((r"(?<![A-Za-z0-9])" if re.match(r"[A-Za-z0-9]", name) else "") + re.escape(name)
            + (r"(?![A-Za-z0-9])" if re.search(r"[A-Za-z0-9]$", name) else ""))


def mentions(text, name, others):
    """text 里写到了 name。others 里把 name 包在里面的更长的名字先遮掉：「不预热 和 c 没比过」不算写到「预热」。"""
    for x in sorted((x for x in others if name in x and x != name), key=len, reverse=True):   # 先遮最长的：先遮「不预热」会切开「先预热后不预热」
        text = re.sub(word(x), "\0", text)
    return re.search(word(name), text) is not None


def card_cands(seg):
    """问题卡一项里「候选：」后面到句号的部分 → 候选名集合（每条的整条和第一个词都算）。"""
    text = CAND_KW.split(seg, 1)[1].split("。")[0]
    parts = re.split(r"[；;]", text) if re.search(r"[；;]", text) else re.split(r"[、，,]", text)
    out = set()
    for p in (x.strip(" *「」") for x in parts):
        if p:
            out.add(p)
            out.add(re.sub(r"^(?:[（(]?[A-Za-z0-9]{1,2}[)）.．、：:]\s*|[A-Za-z0-9]\s+)", "", p))   # 「（a）先停」也按「先停」认
            first = re.match(r"[（(]?([^\s（(）)：:，,、]+)", p)   # 「a 先停」「（a）先停」「a. 先停」都取 a
            if first:
                out.add(first.group(1).rstrip(".．"))
    return out


def parse_bracket(content, err, verdict):
    """→ [[问句或 None, [(候选名, 比过集合, 是否写成 → [候选未比]), …]], …]。「问：」开头的是问句，其余是候选（见文件头「读法」）；都不是的报错，当问句分组。"""
    groups = [[None, []]]
    for raw in split_top(content):
        e = raw.strip()
        if (e.count("←") + e.count("→")) != 1:
            err(f"括号里这一条要恰好一个 ← 或 →（每个问句、每个候选各写一条，不合并）：「{e[:40]}」")
            continue
        cmp, is_cand, uncmp, is_q = set(), False, False, e.startswith(Q)
        body = e[len(Q):] if is_q else e
        if "←" in body:
            name, rest = (x.strip() for x in body.split("←"))
            ann = trailing_paren(rest)
            if is_q and ann:
                err(f"问句「{name}」的 ← 后面只写做法表的行，不带括号（现在是「（{ann[1].strip()[:30]}）」）；它要是候选，去掉「{Q}」")
            elif ann:
                note = ann[1].strip()
                is_cand = note.startswith("比过") or note == "没和别的比过"
                if note.startswith("比过"):
                    cmp = {x.strip() for x in note[2:].split("、") if x.strip()}
                    if not cmp:
                        err(f"「{name}」的「（比过）」后面没写候选；没比过别的就写「（没和别的比过）」")
                rest = rest[:ann[0]].strip()
            if not rest:
                err(f"「{name}」的 ← 后面要写做法表的行")
        else:
            name, target = (x.strip() for x in body.split("→"))
            q_ok = TAGS[1:] + ((NONE_ROW,) if verdict == "不够" else ())
            if is_q and target not in q_ok:
                err(f"问句「{name}」的 → 后面只能写 {'、'.join(q_ok)}，现在是「{target[:30]}」；它要是候选，去掉「{Q}」")
            uncmp = target == UNCMP
            is_cand = not is_q and target in (NONE_ROW, UNCMP)
        if not is_q and not is_cand:
            err(f"「{e[:40]}」既不是问句也不是候选的写法。先看它是哪一种：是几种做法里的一种，就是候选，不加「{Q}」，有合格行写"
                f"「← <行>（比过 <候选>、<候选>）」或「← <行>（没和别的比过）」，没有合格行写「→ {NONE_ROW}」或「→ {UNCMP}」（后一种只用于「够」的项）；"
                f"是这一项在问的事，才是问句，前面加「{Q}」，行后面不带括号")
        if not name:
            err(f"箭头前面要写问句或候选的原词：「{e[:40]}」")
        if is_cand:
            groups[-1][1].append((name, cmp, uncmp))
        else:
            groups.append([name, []])
    return groups


def check_line(line, mech, cands_of, err, out):
    w, _, verdict = VERDICT.match(line).groups()
    if line.count("（") != line.count("）"):
        err(f"全角括号不配对（「（」{line.count('（')} 个、「）」{line.count('）')} 个）；行末括号要闭合")
        return
    body, bracket = line, None
    if "←" in line or "→" in line:
        tp = trailing_paren(line)
        if tp is None or not ("←" in tp[1] or "→" in tp[1]):
            err("← / → 要写在行末的括号里，括号后面不再接文字")
            return
        body, bracket = line[:tp[0]], tp[1]
        if "←" in body or "→" in body:
            err("行末括号外面还有 ← / →：问句和候选都写进行末那一个括号")
    if w in mech and bracket is None:
        err(f"机制类判定行行末要有括号，逐个列这一项的每个问句（「{Q}… ← <行>」或「{Q}… → <标签>」）和每个候选（写法见 SKILL.md 第 2 步第 6 条）")
    if w not in mech and bracket is not None:
        err("工程类 W 项不写括号；它要是机制类，改问题卡里的类型标注「W<n>（机制类）」")
    pieces = [p.strip() for p in split_top(body)]
    k = next((i for i, p in enumerate(pieces) if p.startswith("缺口：")), None)
    if k is None:
        err("没有「缺口：」：每个 W 项必填缺口句，写在理由括号外面、用「；」和前文隔开；没有缺口写「缺口：无」")
        return
    gaps = [pieces[k][3:].strip(), *pieces[k + 1:]]
    gaps[-1] = gaps[-1].rstrip("。").strip()
    gap = "；".join(gaps)
    if verdict == "不够":
        if not gap.startswith(NONE_ROW) or any(t in gap for t in TAGS):
            err(f"「不够」的项缺口写「{NONE_ROW}」，不另套标签")
    elif gap != "无":
        for p in gaps:
            if p.startswith(TAGS) and not p.split("]", 1)[1].strip(" ：:，,。、"):
                err(f"缺口句只有标签「{p}」，后面要写一句缺了什么")
            if not p.startswith(TAGS):
                err(f"缺口句首要带四种标签之一 {'、'.join(TAGS)}（一处缺口一句，多处用「；」分开；{GAP_HINT}）：「{p[:40]}」")
    if bracket is None:
        return
    cand_gaps = [p for p in gaps if p.startswith(UNCMP)]
    bad = []
    groups = parse_bracket(bracket, bad.append, verdict)
    for m in bad:
        err(m)
    out("括号读成：" + "；".join(f"「{q or '括号开头，没有问句'}」" + (f"候选 {'、'.join(n for n, _, _ in c)}" if c else "无候选")
                            for q, c in groups if q or c))
    # [冲突]、[设定不同] 说的就是合格行，所以箭头指着它们、缺口里也写了时，不要求 ←
    has_row = "←" in bracket or any(t in gap and re.search("→\\s*" + re.escape(t), bracket) for t in ("[冲突]", "[设定不同]"))
    if verdict == "够" and not has_row and not bad:
        err("判了「够」，括号里却没有一行合格的做法：写明是哪一行（「← <行>」）；没有就判「不够」")
    if verdict == "不够" and "←" in bracket and not bad:
        err(f"「不够」表示没有合格行，括号里却写了「← <行>」：有合格行就判「够」；没有，问句和候选都写「→ {NONE_ROW}」或问句写「→ <标签>」")
    if bad:   # 有一条写错，分组就不可信：先改写法，不接着报配对，免得照着补进假缺口
        return
    if groups[0][1]:
        err(f"「{groups[0][1][0][0]}」前面没有问句：先写一条「{Q}<问句> ← <行>」或「{Q}<问句> → <标签>」，它的候选跟在后面；它自己是问句，就按这两种写")
        return   # 分组不可信，理由同上
    listed = cands_of.get(w)
    if listed is not None:   # 问题卡这一项写了「候选：」
        if len({n for _, c in groups for n, _, _ in c}) < 2:
            err("问题卡这一项写了「候选：」，括号里却认出不到 2 个候选：候选的「←」后面要带「（比过 …）」或「（没和别的比过）」，"
                "没有合格行写「→ 整项无合格行」或「→ [候选未比]」")
        for q, _ in groups:
            if q in listed:
                err(f"「{q}」是问题卡列的候选，括号里却没按候选写：不加「{Q}」，它的「←」后面要带「（比过 …）」或「（没和别的比过）」，"
                    f"没有合格行写「→ 整项无合格行」或「→ [候选未比]」，原因写进缺口句")
    every = {n for _, c in groups for n, _, _ in c}   # 遮名看整个括号的候选，长名可能在别的问句下
    for q, cands in groups:
        names = list(dict.fromkeys(n for n, _, _ in cands))
        cmpmap = {n: set() for n in names}
        for n, c, _ in cands:
            cmpmap[n] |= c
            for x in sorted(c - set(names)):
                err(f"「{n}」的「比过」里有「{x}」，它不是同一问句下的候选（名字要和候选那一条一字不差；候选归它前面最近的"
                    f"「{Q}」，同一问句下的候选不要被别的问句隔开）")
        if verdict != "够":
            for n in dict.fromkeys(n for n, _, u in cands if u):
                err(f"「{n}」写了「→ {UNCMP}」：「不够」的项，候选没有合格行写「→ {NONE_ROW}」，「→ {UNCMP}」只用于「够」的项")
            continue
        for n in dict.fromkeys(n for n, _, u in cands if u):
            if not any(mentions(p, n, every) for p in cand_gaps):
                err(f"「{n}」写了「→ {UNCMP}」，缺口里却没有一句 {UNCMP} 写到它：把它写进一句 {UNCMP} 缺口，"
                    f"例如「{UNCMP} {n} 没和别的候选比过」")
        for a, b in combinations(names, 2):
            if b in cmpmap[a] and a in cmpmap[b]:
                continue
            if not any(mentions(p, a, every) and mentions(p, b, every) for p in cand_gaps):
                err(f"「{a}」和「{b}」（问句「{q}」下）没有互相列进「比过」，"
                    f"要在一句 [候选未比] 里同时写出两者，例如「[候选未比] {a} 和 {b} 没比过」")


def main(argv=None):
    ap = argparse.ArgumentParser(description="borrow-approach 报告的判定行格式检查")
    ap.add_argument("report")
    a = ap.parse_args(argv)
    try:
        lines = open(a.report, encoding="utf-8").read().splitlines()
    except (OSError, UnicodeDecodeError) as e:
        print(f"读不了报告：{e}", file=sys.stderr)
        return 2
    problems, keys, card, fence, verdicts = [], {}, {}, False, []
    heads, cands_of, in_card, has_card, in_prose = set(), {}, False, False, False
    for no, line in enumerate(lines, 1):
        if line.startswith(("```", "~~~")):
            fence = not fence
            continue
        if fence:
            continue
        if re.match(r"#{1,2}\s", line):
            in_card = re.match(r"##\s*问题卡", line) is not None
            has_card |= in_card
            in_prose = re.match(r"##\s*(?:结论|已知缺口)", line) is not None
        kinds = list(CARD_KIND.finditer(line)) if in_card else []
        for i, km in enumerate(kinds):   # 问题卡写的「W<n>（机制类）」：W 项全集和类型
            w, kind = f"W{km.group(1)}", km.group(2)
            if card.setdefault(w, kind) != kind:
                problems.append(f"{a.report}:{no}: {w}: 前面标的是{card[w]}，这里写成{kind}；同一个 W 项只标一种类型")
            seg = line[km.end():kinds[i + 1].start() if i + 1 < len(kinds) else len(line)]
            if CAND_KW.search(seg):
                cands_of[w] = card_cands(seg)
                if not cands_of[w]:
                    problems.append(f"{a.report}:{no}: {w}: 「候选：」后面是空的：候选写在同一行，用「；」分开")
        head = CARD_HEAD.match(line) if in_card else None
        if in_card and CAND_ALONE.match(line):   # 不猜它归哪一项：猜错了会漏查，也会错怪别的项
            problems.append(f"{a.report}:{no}: 「候选：」要和「W<n>（机制类）」写在同一行，候选用「；」分开；另起一行脚本不知道它归哪一项")
        if head:
            heads.add(head.group(1))
        m = VERDICT.match(line)
        if not m:
            near = None if in_prose and NOTE_LINE.match(line) else NEAR.match(line)
            if near:
                w = near.group(1)
                problems.append(f"{a.report}:{no}: {w}: 像判定行，行首格式不对：行首直接写「{w}：够」或「{w}：不够」"
                                f"（第 3 步后的写「{w}（第 3 步后）：」），不加列表符号、加粗和空格，冒号和括号用全角；"
                                f"「够」「不够」后面直接接「（理由）」或「；」")
            continue
        if m.group(1, 2) in keys:
            problems.append(f"{a.report}:{no}: {m.group(1)}{m.group(2)}: 第 {keys[m.group(1, 2)]} 行已有这一项的判定行：第 1、2 步的判定"
                            f"只留一行，第 3 步后的重判另写一行「{m.group(1)}（第 3 步后）：」，旧的、写重的删掉")
        keys.setdefault(m.group(1, 2), no)
        verdicts.append((no, m, line))
    seen = {w for w, _ in keys}
    mech = {w for w, kind in card.items() if kind == "机制类"}
    for no, m, line in verdicts:   # 问题卡可能写在判定行后面，类型读全了再查
        tag = f"{a.report}:{no}: {m.group(1)}{m.group(2)}"
        check_line(line, mech, cands_of, lambda msg, tag=tag: problems.append(f"{tag}: {msg}"),
                   lambda msg, tag=f"{m.group(1)}{m.group(2)}:{no}": print(f"{tag} {msg}"))
    num = lambda x: int(x[1:])
    if not has_card:
        problems.append(f"{a.report}: 没有「## 问题卡」一节：问题卡写在这个标题下（第 4 步模板），脚本在这一节里读列表项和「候选：」")
    if not card:
        problems.append(f"{a.report}: 问题卡里没找到「W<n>（机制类）」「W<n>（工程类）」：问题卡逐项这样标类型，"
                        f"脚本才知道有哪些 W 项、每项都该有判定行")
    else:
        for w in sorted((seen | heads) - set(card), key=num):
            problems.append(f"{a.report}: {w}: 问题卡没给它标类型（写成「{w}（机制类）」或「{w}（工程类）」）")
    for w in sorted(set(card) - seen, key=num):
        problems.append(f"{a.report}: {w}: 报告里没有它的判定行（行首写「{w}：够」或「{w}：不够」，不加列表符号和加粗）")
    for p in problems:
        print(p, file=sys.stderr)
    print(f"check_verdicts: 判定行 {len(seen)} 个 W 项，问题 {len(problems)} 处")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
