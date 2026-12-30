#!/usr/bin/env python3
# Copyright 2026 yangchenghan2515
# SPDX-License-Identifier: Apache-2.0
"""grep_heading.sh 的最小测试：和参照 awk 对拍，另核代码块里的 # 行不算标题、输出格式、参数守卫。
跑法：python3 tests/test_grep_heading.py（也可以 pytest）。"""
import os
import subprocess
import tempfile
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "grep_heading.sh"
# 参照：直接写在命令行里的 awk 程序
REF_AWK = ('BEGIN{re=tolower(ENVIRON["RE"])} FNR==1{h="";f=0} /^```/{f=!f} !f && /^#+ /{h=$0} '
           'tolower($0) ~ re{print FILENAME":"FNR": ["h"] "$0}')

A = """# 总标题
前言里提到 GC 触发。
## 第一节
```bash
# 代码块里的注释提到 gc，不是标题
echo gc
```
这一行讲 GC 停顿，标题应是「## 第一节」。
### 第二节 GC 标题本身命中
没有关键词的行。
"""
B = """正文在任何标题之前提到 Gc。
# B 文件标题
gcc 不该命中（字符类卡了边界）。
"""


def run(cmd, env_re=None):
    env = dict(os.environ)
    if env_re is not None:
        env["RE"] = env_re
    return subprocess.run(cmd, capture_output=True, text=True, env=env)


def files(tmp):
    pa, pb = Path(tmp) / "a.md", Path(tmp) / "b b.md"   # 带空格的文件名也要原样传
    pa.write_text(A, encoding="utf-8")
    pb.write_text(B, encoding="utf-8")
    return [str(pa), str(pb)]


def test_matches_reference_awk():
    regex = "(^|[^a-z])gc([^a-z]|$)"
    with tempfile.TemporaryDirectory() as tmp:
        fs = files(tmp)
        got = run([str(SCRIPT), regex, *fs])
        ref = run(["awk", REF_AWK, *fs], env_re=regex)
        assert got.returncode == 0 and ref.returncode == 0, (got.stderr, ref.stderr)
        assert got.stdout == ref.stdout, (got.stdout, ref.stdout)
        lines = got.stdout.splitlines()
        a, b = fs
        assert lines == [
            f"{a}:2: [# 总标题] 前言里提到 GC 触发。",
            f"{a}:5: [## 第一节] # 代码块里的注释提到 gc，不是标题",
            f"{a}:6: [## 第一节] echo gc",
            f"{a}:8: [## 第一节] 这一行讲 GC 停顿，标题应是「## 第一节」。",
            f"{a}:9: [### 第二节 GC 标题本身命中] ### 第二节 GC 标题本身命中",
            f"{b}:1: [] 正文在任何标题之前提到 Gc。",          # 换文件时标题清空
        ], lines


def test_no_match_exit_0_empty():
    with tempfile.TemporaryDirectory() as tmp:
        r = run([str(SCRIPT), "不存在的词", *files(tmp)])
        assert r.returncode == 0 and r.stdout == "", r


def test_usage_errors_exit_2():
    with tempfile.TemporaryDirectory() as tmp:
        fs = files(tmp)
        for argv in ([], ["gc"], ["", *fs]):
            r = run([str(SCRIPT), *argv])
            assert r.returncode == 2 and "用法" in r.stderr, (argv, r)


def test_filename_with_equals_sign_is_scanned():
    # awk 把 lr=1e-4.log 这类参数当变量赋值：多文件时静默漏扫，只有它一个时改读标准输入（挂起）。脚本补 ./ 前缀
    with tempfile.TemporaryDirectory() as tmp:
        Path(tmp, "lr=1e-4.log").write_text("# 标题\ngc 命中\n", encoding="utf-8")
        Path(tmp, "b.md").write_text("gc 二\n", encoding="utf-8")
        multi = subprocess.run([str(SCRIPT), "gc", "lr=1e-4.log", "b.md"], capture_output=True, text=True, cwd=tmp)
        assert multi.returncode == 0 and multi.stdout.splitlines() == [
            "./lr=1e-4.log:2: [# 标题] gc 命中", "b.md:1: [] gc 二"], multi
        single = subprocess.run([str(SCRIPT), "gc", "lr=1e-4.log"], capture_output=True, text=True, cwd=tmp,
                                stdin=subprocess.PIPE, timeout=10)   # 读了标准输入就会等到超时
        assert single.stdout == "./lr=1e-4.log:2: [# 标题] gc 命中\n", single


def test_script_is_executable():
    # SKILL.md 直接按路径调用（不带 sh），丢了可执行位就 Permission denied
    assert os.access(SCRIPT, os.X_OK), SCRIPT


def test_directory_and_word_boundary_exit_2():
    # 两种都会静默零命中，和「查过，没有」分不开，所以报错
    with tempfile.TemporaryDirectory() as tmp:
        fs = files(tmp)
        r = run([str(SCRIPT), "gc", fs[0], tmp])
        assert r.returncode == 2 and "是目录" in r.stderr and r.stdout == "", r
        for regex in (r"\bgc\b", r"gc\B", r"\<gc", r"gc\>", r"\ygc", r"gc\s", r"\d+", r"\w+gc"):
            r = run([str(SCRIPT), regex, *fs])
            assert r.returncode == 2 and "词边界" in r.stderr, (regex, r)
        assert run([str(SCRIPT), r"gc\.|触发|\(gc", *fs]).returncode == 0   # 反斜杠加标点照常


def test_missing_file_is_loud():
    r = run([str(SCRIPT), "gc", "/nonexistent/x.md"])
    assert r.returncode != 0 and r.stderr, r


def test_skill_md_has_no_dollar_digit():
    skill = (Path(__file__).resolve().parents[1] / "SKILL.md").read_text(encoding="utf-8")
    import re
    hits = [ln for ln in skill.splitlines() if re.search(r"\$[0-9]", ln)]
    assert not hits, hits


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
