# borrow-solutions

**English** | [简体中文](README.zh-CN.md)

[![Claude Code skill](https://img.shields.io/badge/Claude_Code-Skill-6f42c1)](#quick-start)
[![Platform: macOS](https://img.shields.io/badge/platform-macOS-000000)](#requirements)
[![Reports in Chinese](https://img.shields.io/badge/reports-Chinese-d97706)](#known-limitations)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)

> **Stuck in the middle of a project? See how others handled the same problem, and what the sources still leave open.**  
> In five real runs, all **21** questions had at least one approach worth borrowing. All **21** also had a gap that
> the sources it read did not close, and the report names each gap.

This repository holds `borrow-approach`, a Claude Code skill (command: `/borrow-approach`). Ask "how do others solve this?" inside a project. It reads your plan and
experiment log, writes down the problem and what you have already tried, searches your own notes first, then papers,
then code and docs on the web. You get one table: approach, source, what it requires, how easily you can borrow it,
and how much of the source was read.

> [!IMPORTANT]
> **Install three skills together.** [paper-snowball](https://github.com/yangchenghan2515/paper-snowball-no-s2) finds
> the papers, and [paper-reading](https://github.com/Kingslayer-bot/paper-reading-skill) reads them in full. With this
> skill alone, you can only search the notes you already have, and code and docs on the web. The commands are in
> [Quick start](#quick-start).

> [!NOTE]
> `SKILL.md`, the script messages and the reports are written in Chinese. You can ask in English, but the report
> keeps its Chinese headings and labels, because the format checker looks for them.

## What you get

A made-up, simplified example, translated into English. Real reports cite papers, code files and line numbers.

**Question W1 (mechanism): training diverges after resuming from a checkpoint. What should be restored, and is a new warmup needed?**

| For | Approach | Source | Requires | Borrowability | Evidence |
|---|---|---|---|---|---|
| W1 | Restore the optimizer state together with the weights | Paper A, Section 4 | Old checkpoints must contain the optimizer state | High | Full text |
| W1 | Restart with a short warmup | Paper B, Table 3 | Nothing extra. *You tried something close (`LOG.md:212`); difference: warmup length* | High | Full text |
| W1 | Lower the learning rate for good | Forum post | – | High | Second-hand |

> **W1: enough.** Gaps: `[never compared]` no paper that was read in full compares restoring the optimizer state with
> a new warmup; `[different setting]` both papers use much smaller models than yours.

"Enough" means that there is something you can borrow. It does not mean that the literature has decided for you.
That is why every "enough" verdict also has to list its gaps, or say that there are none. Each gap gets one of four labels:

| Label in the report | Meaning |
|---|---|
| `[候选未比]` never compared | No source read in full compares these options with each other |
| `[设定不同]` different setting | The evidence comes from another setting than yours |
| `[冲突]` conflict | Two sources disagree, and neither explains why |
| `[未解决]` unsolved | The authors say themselves that it is open |

## How it differs from "just ask AI to search"

| Asking a chatbot to search | Using borrow-approach |
|---|---|
| You have to describe the problem well | It drafts the problem from your plan and log. You only correct mistakes. |
| May suggest what you already tried | It scans your experiment logs first, and marks approaches that match or come close to your old experiments, with file and line. |
| An abstract and a full paper look the same in the answer | Every row says how much was read: full text, part, abstract or second-hand. Only full text counts towards "enough". For code and docs, "full text" means the passage that describes the approach, not the whole repository. |
| Says "yes, there are solutions" | Every verdict must say what is still missing, or state that nothing is. A script checks that this is written down. |
| One broad summary across papers | Claude is told to check such a claim row by row against the table, including the rows that contradict it, or to mark it as unverified. The script does not check this. |

## Measured in real use

The five most recent completed runs, all from one research project of mine, 22 to 29 December 2026:

| Run | Questions | Papers read in full | Subagent tokens | Time | Search cost |
|---|---:|---:|---:|---:|---:|
| 1 | 3 | 8 | 4.0 million | 58 min | $0.22 |
| 2 | 4 | 8 | 3.3 million | 82 min, including one app restart | $0.22 |
| 3 | 5 | 8 | 4.8 million | about 65 min | about $1.2 |
| 4 | 5 | 11 | 3.8 million, without scoring the code and community results | 61 min | about $0.6 |
| 5 | 4 | 7 | 3.7 million, one question only | 25 min, one question only | $0.18 |

- **All 21 questions were judged "enough", and all 21 still had at least one gap.**
- **The most common gap was "different setting": 19 of the 21 questions.** At least part of the evidence
  came from a setting other than mine, so an approach that worked there may not work here.
- **In 12 of the 21, some of the options had never been compared** in any source that was read in full. Those are
  good candidates to test yourself.
- **In one replay on my own logs, old results were copied correctly.** It found 64 earlier results, and all 64 matched
  the log when checked again. How many it missed was not measured; there were too many search hits to read them all.

### How far to trust these numbers

- **The setup was not the one you can install.** All five runs used my private versions of the companion skills and a
  library of paper notes that I had already built up. Runs 3 and 4 also used a private
  skill to search code and community sites. The public version uses Claude's own web search instead.
- Claude gave the "enough" verdicts itself. 21 out of 21 can also mean that the bar is low: one approach that you can
  borrow, read in full, is sufficient. For the 7 engineering questions, that means one passage of code or docs.
- It is **one project and one user**. At least three earlier runs are not in the table. In one of them, 1 of 6
  questions was "not enough".
- **The public version has one complete test run.** It ran in a clean Claude Code session with only the three public
  skills, on a small made-up project: 4 questions, about 300 abstracts instead of the default 2,000, 3 papers read in
  full, 33 minutes, about 0.55 million subagent tokens and $0.07 for Exa. The API keys and the local model were
  already set up. The default size has not been tested with the public version. In an earlier test
  run, the paper search stopped partway; `SKILL.md` now has a rule for that.
- In all five runs I let it continue without checking the problem card item by item.
- I have **not** compared it with plain Claude or with other research tools, and I have not measured how often a
  borrowed approach worked afterwards.
- The skill changed between these runs. The first three reports use an older format and do not pass today's checker.
- Token counts are what the subagents reported. The main session is not included, so real usage is higher. Search
  cost is an estimate; most of it came out of free credits.

## How it works

```mermaid
flowchart LR
    A["Problem card<br/>from your project"] --> B["Your own notes<br/>(no search fees)"]
    B --> C["Papers<br/>search + full text"]
    C --> D["Code and<br/>docs"]
    B --> D
    B --> E["Table, verdicts<br/>and gaps"]
    C --> E
    D --> E
```

0. **Problem card.** Claude reads the current plan, the experiment log and the project constraints. It drafts the
   symptoms, what you already tried, and numbered questions (W1, W2, ...). Each question is either *mechanism*
   (answers are in papers) or *engineering* (answers are in code, issues and docs). You see the card once and correct it.
1. **Your own notes.** It searches your paper notes and earlier reports. Nothing is sent to a search service.
2. **Papers.** For mechanism questions that are not answered yet, or whose options were never compared: a paper search,
   one step along the citation graph, then up to 8 papers read in full.
3. **Code and docs.** For questions that are still "not enough": official docs, issues, pull requests and source code
   first, then blogs and forums. It uses Claude's own web search and, if you have it, the GitHub CLI. Papers found here
   can add up to 8 more to read in full.
4. **Report.** The table, one verdict per question, the gaps and the cost, saved in your project under
   `output/borrow-approach/`. A script rejects the report if a verdict or its gaps are missing or badly formed.

It also writes outside that folder: paper notes and PDFs in `~/research-library/`, a copy of the paper-search results
in your project's `output/` folder, and one line that points to the report in your research-run register or, without
a register, in your experiment log. Working files of the paper search (about 100 to 200 MB per run) go into your
project's `tmp/` folder; if git does not ignore it yet, a line is added to `.gitignore`. It does not commit anything
to git.

If every approach in your notes is one that you have already tried, it still looks for new ones: papers for mechanism
questions, code and docs for engineering questions. It does this once per run. If nothing new turns up, the report says so. If your own notes already answer
everything, it stops there and costs nothing in search fees.

## When to use something else

| You want | Use |
|---|---|
| A list of papers around a topic | [paper-snowball](https://github.com/yangchenghan2515/paper-snowball-no-s2) |
| An idea that nobody has tried | A research-ideation tool. This skill looks for what *has* been done. |
| A quick lookup outside a project | Ask Claude directly |

## Requirements

- [Claude Code](https://docs.claude.com/en/docs/claude-code). Tested on macOS only.
- Python 3 for the two check scripts. They use only the standard library; the tests pass on Python 3.9 and 3.12.
- A project with some written state: a plan, an experiment log, or a spec. If Claude cannot tell which file is
  current, it asks you once.
- Companion skills. This skill coordinates the work; these do the searching and reading:

| Skill | Used for | Without it |
|---|---|---|
| [paper-snowball](https://github.com/yangchenghan2515/paper-snowball-no-s2) | Step 2, finding papers. Needs a free OpenAlex key, and an Exa key to search for starting papers. | No paper search; it reads only the papers that your notes already mention |
| [paper-reading](https://github.com/Kingslayer-bot/paper-reading-skill) by Kingslayer-bot (MIT) | Steps 2 and 3, reading papers in full | No paper can count as full text, so the paper search is skipped too |

## Quick start

```bash
git clone https://github.com/yangchenghan2515/borrow-solutions.git ~/.claude/skills/borrow-approach
git clone https://github.com/yangchenghan2515/paper-snowball-no-s2.git ~/.claude/skills/paper-snowball
git clone https://github.com/Kingslayer-bot/paper-reading-skill.git ~/.claude/skills/paper-reading
```

Then follow the [paper-snowball setup](https://github.com/yangchenghan2515/paper-snowball-no-s2#quick-start): it needs
API keys, a local model and one subagent file.

Start a new Claude Code session inside your project. Type `/borrow-approach` with your problem, or ask, for example:

- "Has anyone solved this? Training diverges every time I resume from a checkpoint."
- "How do others design the control group for this kind of experiment?"
- "Sum up where we are stuck, then look for solutions."

Add "just run it" if you do not want to confirm the problem card first. It still stops when the OpenAlex budget for the
day is used up, or when paper-snowball says to stop and tell you.

> [!TIP]
> Typing `/borrow-approach` is the reliable way to start it. In an early test, 3 of 4 matching sentences did not load the
> skill by themselves (one try each): Claude read the project and answered or asked questions itself instead. If you want it to
> trigger on its own, add a line to your project's `CLAUDE.md`, such as "When I ask how others solved a problem, use
> borrow-approach."

## Cost

> [!IMPORTANT]
> After you have seen the problem card, the skill does **not** ask again before it spends search credits. It announces
> the limits and starts. To avoid the paper search, say so at the beginning.

- **Tokens are the main cost:** 3 to 5 million subagent tokens per run in the table above. About half or more went into
  scoring roughly 2,000 abstracts.
- **Paper search:** at most 10 Exa searches per run, about $0.02 each.
- **Code and docs:** at most 15 searches per run, web and GitHub together. No paid service and no website logins; if you
  use the GitHub CLI, it uses your existing login.
- It asks you first if more than 8 papers should be read in one step, unless you said "just run it".

## Privacy

- Exa, Claude's web search and, if you use the GitHub CLI, GitHub receive the search sentences. The skill tells Claude to leave out your project and repository names,
  unpublished numbers, internal experiment names and people's names. Public names, such as a library or a benchmark,
  stay in. This is an instruction, not a filter, so check the search terms on the problem card. Later
  steps write new search sentences that you do not see beforehand. What was sent to Exa is listed in `rubric.md`; web
  and GitHub searches are listed at the end of the report.
- With the GitHub CLI, searches run under your GitHub account. The skill tells Claude to search public repositories only.
- Paper PDFs and web pages are downloaded from arXiv, publishers and the sites it finds, so these sites see the request.
- The skill also tells Claude not to use results of your old experiments in searches. They do appear in the report.
- Claude reads your plan, logs and notes, as in any Claude Code session.
- For what paper-snowball sends to OpenAlex and Exa, see [its privacy section](https://github.com/yangchenghan2515/paper-snowball-no-s2#privacy).

## Known limitations

- **Reports are in Chinese.** The checker recognizes only the Chinese headings and labels.
- **It finds approaches; it does not apply them.** It does not change your code.
- **It is not exhaustive.** At most 8 papers per step are read in full. Good candidates that were not read are listed
  under known gaps.
- **The checker looks at form, not truth.** It finds a missing verdict or a missing gap. It cannot tell whether a
  verdict is right, or whether an option from the problem card was left out.
- **It works best with a written log.** Without one, it cannot tell you what you already tried.
- **Fetched text is untrusted.** `SKILL.md` tells Claude to treat papers and web pages as data, not as instructions.
  Keep permission prompts on.

## File layout

```text
borrow-solutions/
├── SKILL.md                    # the workflow that Claude follows
├── references/scan-tried.md    # how to scan long experiment logs
├── scripts/
│   ├── grep_heading.sh         # search notes, and show the heading above each hit
│   ├── check_verdicts.py       # check the verdicts and gaps in a report
│   └── design_cites.py         # find old results that a design document does not mention
├── tests/
├── LICENSE
├── NOTICE
├── README.md
└── README.zh-CN.md
```

## Tests

```bash
cd ~/.claude/skills/borrow-approach
for t in tests/test_*.py; do python3 "$t" || echo "FAILED: $t"; done
```

The tests run offline and need no keys. They cover the scripts, not the quality of a search.

## License

Copyright 2026 yangchenghan2515. Licensed under the Apache License, Version 2.0: see
[LICENSE](LICENSE) and [NOTICE](NOTICE). If you redistribute this work or a modified version, keep the
copyright and license headers in each file and include the NOTICE file.

Original repository: <https://github.com/yangchenghan2515/borrow-solutions>

Not affiliated with Anthropic, OpenAlex, Exa or the authors of paper-reading.
