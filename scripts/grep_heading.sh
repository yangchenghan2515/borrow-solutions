#!/bin/sh
# Copyright 2026 yangchenghan2515
# SPDX-License-Identifier: Apache-2.0
# 按关键词正则整文件 grep，每条命中带上它所在的 Markdown 标题。borrow-approach 第 1 步和第 0 步「扫已试过」用。
# 用法：grep_heading.sh '<关键词正则>' <文件...>
# 输出：文件:行号: [所在标题] 原行。没有命中时什么都不打印、退出 0；参数不对、给了目录、正则里有反斜杠加字母（\b、\s、\d 这类）都退出 2；awk 报错（文件打不开、正则写错）照 awk 的退出码。
# 正则按 awk 的 ERE 写，大小写不敏感（正则和行都转小写再比）。awk 的正则没有词边界，不写 \b；英文短词用字符类卡边界，
#   如 '(^|[^a-z])(gc|io)([^a-z]|$)'。正则经环境变量传给 awk，不用 awk -v：-v 会把 \b 转成退格符，词边界静默失效。
# 换文件时清空标题；以 ``` 开头的行切换代码块，代码块里的 `# 注释` 不当标题（这些行本身照样可以命中）。
#   带缩进的栅栏和 ~~~ 栅栏认不出，那时命中照样输出，只是标题可能不对。
# 来由：这条 awk 原先写在 SKILL.md 正文里，Skill 加载时会把「美元符号加数字」当参数替换，awk 照跑不报错，输出就错了。
if [ $# -lt 2 ] || [ -z "$1" ]; then
  echo "用法：grep_heading.sh '<关键词正则>' <文件...>（正则不能为空，空正则会命中每一行；至少给一个文件，否则 awk 会等标准输入）" >&2
  exit 2
fi
case $1 in
  *\\[A-Za-z\<\>]*) echo "正则里有反斜杠加字母（或 < >）：awk 不认这类词边界和字符类简写，会静默一条都不中。词边界用字符类卡，如 (^|[^a-z])gc([^a-z]|\$)；空白写 [[:space:]]，数字写 [0-9]" >&2; exit 2 ;;
esac
RE=$1
shift
# awk 把 name=value 形状的参数当变量赋值，不当文件：多文件时静默漏扫，只有这一个文件时改读标准输入（挂起）。
# 含 = 的相对路径补 ./ 前缀，输出的文件名也就带 ./。
for f do
  shift
  if [ -d "$f" ]; then
    echo "是目录，不是文件：${f}（awk 读目录不报错也没有输出，会被当成没有命中）。先展开成文件再传，如 ${f}/*.md" >&2
    exit 2
  fi
  case $f in
    /*|./*|../*) ;;
    *=*) f=./$f ;;
  esac
  set -- "$@" "$f"
done
export RE
exec awk 'BEGIN{re=tolower(ENVIRON["RE"])} FNR==1{h="";f=0} /^```/{f=!f} !f && /^#+ /{h=$0} tolower($0) ~ re{print FILENAME":"FNR": ["h"] "$0}' "$@"
