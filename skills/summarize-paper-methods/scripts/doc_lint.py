#!/usr/bin/env python3
r"""doc_lint.py — 跨论文方法汇总文档的机械检查（仅标准库，只读）。

用法:
    python3 -I doc_lint.py <doc.md> [<doc2.md> ...]

检查项:
  1. 代码围栏成对；统计围栏数与公式块数（含单行 $$…$$ 与 ```math 围栏）
  2. 以 | 开头（可缩进）的表格行：块内列数一致（按未转义 | 切分）；
     行内代码里的裸 | 也会拆列，按错误报出
  3. 围栏外的行内反引号成对（奇数报错）
  4. 围栏外的裸 HTML 标签（允许 <br>）
  5. 行内公式用 $…$（站点 MathJax 渲染）；$ 必须成对、紧贴非空白字符，且数字开头的片段
     需要显式数学记号（否则视为货币）。公式块外未配对的 $、疑似货币的 $ 报错；货币符号请放进行内代码或改写为「美元」
  6. 相对链接目标存在（跳过 http/https/#/mailto；代码段内的链接不检查）
  7. Mermaid 节点/边标签以 `1.`、`2.`、`1)` 这类有序列表标记开头、且同一标签内含 `<br`：
     站点阅读页用 `htmlLabels:false`，标签**较宽、需要自动换行**时，Mermaid 11.12 会抛
     `splitLineToFitWidth does not support newlines in the line`，导致整页渲染失败
     （标签较短时可能侥幸通过）。此项按「提示」输出，不改变退出码；建议改用
     `①②③`、`第 1 步` 或去掉 `<br>`。
  8. 公式或行内代码里用了站点 MathJax 加载不到/未定义的 TeX 命令（`\bm`、`\boldsymbol`、`\color`、
     `\cancel`、`\enclose`、`\braket`、`\unicode`、`\href`、`\argmax` 等）：`\bm` 会排成
     红字且不写 `data-mjx-error`，`\boldsymbol` 抛错并让整页公式失效。按「提示」输出，
     建议改用 `\mathbf`、`\arg\max` 等受支持写法。
  9. 行内代码里像数学记号的内容（`y_i`、`A_t`、`π_θ`）或 LaTeX 命令（`\mathcal R`）：
     网页上会原样显示成等宽代码（实际发生过：整张符号表写成行内代码）。按「提示」输出；
     API 名、路径、命令、配置名（`d_model`、`step_end`）不算。

约定：独立公式块首选 **```math 围栏**（站点与 GitHub 都支持，列表项内也可用；新文档一律用它）；短行内公式用 `$…$`，由站点 MathJax 渲染。仅为兼容
旧文档才接受顶格的 $$ 起止（各自单独成行）。**单行 $$…$$ 与带缩进/列表项内的 $$ 在 GitHub 上
不可靠**，脚本会把它们报为问题，建议统一改为 ```math 围栏。Markdown 自动链接
<https://…>、<http://…>、<mailto:…> 与邮箱 <user@example.com> 不算裸 HTML。
已知限制：识别行首或缩进的 ``` 围栏（不识别 ~~~ 围栏）；链接标题里含 `)` 时可能误报。
退出码: 0 = 无问题；1 = 发现问题或读取失败；2 = 用法错误。
"""

from __future__ import annotations

import os
import re
import sys

TABLE_CELL_SEP = re.compile(r"(?<!\\)\|")
HTML_TAG = re.compile(r"<(/?[a-zA-Z][a-zA-Z0-9-]*)")
MD_LINK = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
SKIP_LINK_PREFIXES = ("http://", "https://", "#", "mailto:")
MERMAID_NODE = re.compile(r"\[([^\]]*)\]|\(([^)]*)\)")
MERMAID_EDGE = re.compile(r"\|([^|]*)\|")
INLINE_MATH = re.compile(
    r"(?<![\\$])\$(?![\s$])((?:\\.|[^$\\\n])+?)(?<!\s)(?<!\\)\$(?!\$)"
)
INLINE_MATH_MARKER = re.compile(
    r"[_^\\{}]|[=<>≤≥≈≠≃→←↔↦⊕⊙∘∈∉⊂⊆∪∩]|[πθαβγδεζηικλμνξρστυφχψωΔΩΨΦΛΣΠΓΘΞ]"
)

# 站点 vendor 的 tex-svg.js 是自定义构建，下列命令会按需去加载缺失的 TeX 扩展：
# 找不到扩展时 `\boldsymbol` 一类直接抛错、整页公式全部不渲染，`\bm` 一类只把片段
# 排成红色却仍算「渲染成功」。两类都不会让 build/check_render 失败，所以在这里提示。
UNSUPPORTED_TEX = {
    "bm", "boldsymbol", "color", "textcolor", "colorbox", "fcolorbox", "definecolor",
    "cancel", "bcancel", "xcancel", "cancelto", "enclose", "bbox",
    "bra", "ket", "braket", "Braket", "set", "Set",
    "unicode", "href", "url", "class", "cssId", "htmlClass", "htmlId", "htmlStyle", "style",
    "mathclap", "mathllap", "mathrlap", "overgroup", "undergroup",
    "xleftrightarrow", "xRightarrow", "toggle", "mathtip", "texttip",
    "argmax", "argmin", "edef", "gdef", "raisebox", "displaylimits",
}

# 行内代码里的「单字母 + 短下标」几乎总是数学记号（`y_i`、`A_t`、`π_θ`、`N_RFT`）；
# 多字母基底的 `step_end`、`no_op`、`d_model` 这类代码名不在此列。
MATH_IN_CODE = re.compile(
    r"[A-Za-z\u0370-\u03ff](?:[_^]\{?[^{}\s]{1,3}\}?)+"
)
# 形如 `\boxed{}` 的整段只是原文要求模型输出的字面 token，不算「公式写进了行内代码」。
VERBATIM_TEX_TOKEN = re.compile(r"\\[A-Za-z]+\{\}")
# 路径/URL 里也会出现反斜杠（`C:\Users\to\file`、`~/a/b\to`），不能当 LaTeX。
PATH_LIKE = re.compile(r"(?:[A-Za-z]:\\|https?://|(?:^|[\s(\"'])(?:~|\.{1,2})?/)")
# 常见的数学命令：行内代码里出现这些，基本可以断定是公式而不是代码。
# 用白名单而不是「反斜杠 + 字母」，避免把字符串里的 `\nFree` 当成命令。
MATH_COMMANDS = {
    "mathcal", "mathbf", "mathbb", "mathrm", "mathsf", "mathfrak", "boldsymbol", "bm",
    "hat", "tilde", "bar", "vec", "dot", "ddot", "frac", "dfrac", "tfrac", "binom",
    "sqrt", "sum", "prod", "int", "oint", "log", "ln", "exp", "min", "max", "arg",
    "left", "right", "big", "Big", "bigl", "bigr", "Bigl", "Bigr", "cdot", "times",
    "le", "leq", "ge", "geq", "ne", "neq", "approx", "sim", "simeq", "propto",
    "in", "notin", "subset", "subseteq", "supset", "supseteq", "cup", "cap",
    "odot", "oplus", "otimes", "lVert", "rVert", "lvert", "rvert", "vert", "mid",
    "lfloor", "rfloor", "lceil", "rceil", "langle", "rangle", "vert", "parallel",
    "alpha", "beta", "gamma", "delta", "epsilon", "varepsilon", "zeta", "eta",
    "theta", "vartheta", "iota", "kappa", "lambda", "mu", "nu", "xi", "pi", "rho",
    "sigma", "tau", "upsilon", "phi", "varphi", "chi", "psi", "omega",
    "Gamma", "Delta", "Theta", "Lambda", "Xi", "Pi", "Sigma", "Phi", "Psi", "Omega",
    "operatorname", "mathop", "text", "textbf", "textit", "boxed", "underbrace",
    "overbrace", "begin", "end", "quad", "qquad", "dots", "cdots", "ldots", "vdots",
    "prime", "partial", "infty", "to", "rightarrow", "leftarrow", "mapsto",
    "Rightarrow", "iff", "forall", "exists", "neg", "wedge", "land", "star", "circ",
}


def math_command_warnings(text: str, lineno: int, where: str) -> list[str]:
    out: list[str] = []
    seen: set[str] = set()
    for name in re.findall(r"\\([A-Za-z]+)", text):
        if name in UNSUPPORTED_TEX and name not in seen:
            seen.add(name)
            out.append(
                f"行 {lineno}: {where}用了 `\\{name}`，站点 MathJax 没有这个命令"
                "（会红字或让整页公式失效），请换等价的受支持写法"
            )
    return out


def inline_math_allowed(content: str) -> bool:
    if not content or not content.strip():
        return False
    if content[0].isdigit() and not INLINE_MATH_MARKER.search(content):
        return False
    return True


def split_inline_math(line: str) -> tuple[str, int, list[str]]:
    """Remove valid `$...$` spans; return (rest, count, math_contents)."""
    contents: list[str] = []

    def replace(match: re.Match[str]) -> str:
        content = match.group(1)
        if not inline_math_allowed(content):
            return match.group(0)
        contents.append(content)
        return " "

    rest = INLINE_MATH.sub(replace, line)
    return rest, len(contents), contents


def mermaid_label_warning(lineno: int, line: str) -> str | None:
    """提示可能让站点阅读页整页渲染失败的 Mermaid 标签组合（与标签宽度有关）。"""
    candidates = [m.group(1) or m.group(2) or "" for m in MERMAID_NODE.finditer(line)]
    candidates += [m.group(1) or "" for m in MERMAID_EDGE.finditer(line)]
    for text in candidates:
        text = text.strip().strip('"').strip("'").strip()
        if "<br" in text.lower() and re.match(r"\s*\d+[.)]\s", text):
            return (
                f"行 {lineno}: Mermaid 标签以 `1.`/`1)` 这类有序列表标记开头且含 `<br>`；"
                "标签较宽、需要自动换行时，站点（htmlLabels:false）下 Mermaid 11.12 会抛 "
                "splitLineToFitWidth 错误、整页渲染失败（较短时可能侥幸通过）。"
                "建议改用 ①②③、`第 1 步` 或去掉 `<br>`"
            )
    return None


def lint(path: str) -> tuple[list[str], list[str], int, int, int]:
    """返回 (问题列表, 提示列表, 围栏行数, 公式块数, 行内公式数)。"""
    with open(path, encoding="utf-8") as fh:
        lines = fh.read().split("\n")

    problems: list[str] = []
    warnings: list[str] = []
    in_fence = False
    in_mermaid = False
    fence_lines: list[int] = []
    in_math = False
    math_blocks = 0
    inline_math = 0
    table: list[tuple[int, int]] = []

    def flush_table() -> None:
        if len(table) > 1:
            counts = {n for _, n in table}
            if len(counts) != 1:
                rows = [lineno for lineno, _ in table]
                problems.append(
                    f"表格列数不一致（行 {rows}，列数 {sorted(counts)}）"
                )
        table.clear()

    for lineno, line in enumerate(lines, 1):
        if line.lstrip().startswith("```"):
            flush_table()
            opening = not in_fence
            info = line.strip().lower()
            if opening:
                if info.startswith("```math"):
                    math_blocks += 1
                in_mermaid = info.startswith("```mermaid")
            else:
                in_mermaid = False
            in_fence = opening
            fence_lines.append(lineno)
            continue
        if in_fence:
            if in_mermaid:
                warning = mermaid_label_warning(lineno, line)
                if warning:
                    warnings.append(warning)
            elif info.startswith("```math"):
                warnings.extend(math_command_warnings(line, lineno, "公式块"))
            continue

        stripped = line.strip()
        if stripped == "$$":
            flush_table()
            if in_math:
                math_blocks += 1
            elif line != line.lstrip():
                # 列表项/缩进内的 $$ 在 GitHub 上经常不被识别，而 ```math 围栏不受缩进影响。
                problems.append(
                    f"行 {lineno}: 缩进/列表内的 $$ 公式块在 GitHub 上不可靠，请改用 ```math 围栏"
                )
            in_math = not in_math
            continue
        if in_math:
            continue
        # 单行显示公式：整行恰好是一个 $$…$$（内部不再含 $）。混有其他内容时不按块处理，
        # 交给后面的 $ 检查与链接检查，避免"整行跳过"造成漏检。
        if re.fullmatch(r"\$\$[^$]+\$\$", stripped):
            flush_table()
            math_blocks += 1
            problems.append(
                f"行 {lineno}: 单行 $$…$$ 在 GitHub 上不可靠，请改用 ```math 围栏"
            )
            continue

        if line.lstrip().startswith("|"):
            inner = line.strip().strip("|")
            # GFM 在解析行内内容之前按未转义 | 切列：公式里的裸 | 同样会拆列。
            for match in INLINE_MATH.finditer(line):
                if inline_math_allowed(match.group(1)) and "|" in match.group(1):
                    problems.append(
                        f"行 {lineno}: 表格行内公式含裸 '|'（会拆列，应写 \\vert 或 \\mid）"
                    )
            # GFM 在解析行内内容之前按未转义 | 切列：代码段里的裸 | 同样会拆列，
            # 必须写成 \|。这里按原文切分，让这类行以列数不一致的形式暴露。
            table.append((lineno, len(TABLE_CELL_SEP.split(inner))))
            for span in re.finditer(r"`([^`]*)`", line):
                if re.search(r"(?<!\\)\|", span.group(1)):
                    problems.append(
                        f"行 {lineno}: 表格行内代码含未转义 '|'（会拆列，应写 \\|）"
                    )
        else:
            flush_table()

        if line.count("`") % 2 == 1:
            problems.append(f"行 {lineno}: 反引号数为奇数")

        # 行内代码里的内容不算正文：先剥掉再查裸 HTML 与 $，
        # 避免把 `$$…$$`、`<slug>` 这类记号误报成渲染问题。
        prose = re.sub(r"`[^`]*`", "", line)
        # Markdown 自动链接（URL / mailto / 邮箱）是合法写法，不算裸 HTML。
        prose_no_autolink = re.sub(
            r"<(?:https?://[^>]*|mailto:[^>]*|[^<>\s]+@[^<>\s]+)>", "", prose
        )
        # `[x](<path with space>)` 里的尖括号是链接目标定界符，不是 HTML。
        prose_no_link_target = re.sub(
            r"\]\(\s*<[^>]*>(?:\s+(['\"]).*?\1)?\s*\)", "]", prose_no_autolink
        )
        # 站点 MathJax 把 $…$ 当行内公式：先剥掉合法的行内公式，再做 HTML / $
        # 检查，避免把公式里的 `<p`、`<untracked>` 误报成裸 HTML。
        # 合法 span 必须紧贴非空白字符；数字开头且无数学记号的内容按货币处理、不剥掉。
        prose_masked, line_math, math_contents = split_inline_math(prose_no_link_target)
        inline_math += line_math

        for match in HTML_TAG.finditer(prose_masked):
            tag = match.group(1).lower()
            if tag != "br":
                problems.append(f"行 {lineno}: 疑似裸 HTML 标签 <{tag}>")

        if "$" in prose_masked:
            problems.append(
                f"行 {lineno}: 公式块外出现未配对的 '$'（行内公式需写成 $…$；若是货币符号，请放进行内代码或改写为「美元」）"
            )

        # 行内公式里用了站点不支持的 TeX 命令：`\bm` 会红字、`\boldsymbol` 会让整页公式失效。
        if line_math:
            for content in math_contents:
                warnings.extend(math_command_warnings(content, lineno, "行内公式"))
        # 行内代码里的数学记号/LaTeX：网页上会原样显示成代码（符号表整表中招过）。
        for span in re.finditer(r"`([^`]*)`", line):
            content = span.group(1)
            if "\\" in content:
                warnings.extend(math_command_warnings(content, lineno, "行内代码"))
                # 反斜杠紧跟在字母/数字后多半是路径分隔符（`path\to`），不是 LaTeX 命令
                latex_cmds = re.findall(r"(?<![A-Za-z0-9])\\([A-Za-z]+)", content)
                if (
                    any(cmd in MATH_COMMANDS for cmd in latex_cmds)
                    and not VERBATIM_TEX_TOKEN.fullmatch(content.strip())
                    and not PATH_LIKE.search(content)
                ):
                    warnings.append(
                        f"行 {lineno}: 行内代码里有 LaTeX（{content[:40]}），网页会显示原文；"
                        "数学记号请改用 $…$"
                    )
            elif MATH_IN_CODE.fullmatch(content.strip()) and not re.search(
                r"\.(py|md|json|ya?ml|js|mjs|ts|css|html)$", content
            ):
                warnings.append(
                    f"行 {lineno}: 行内代码 `{content}` 看起来是数学记号，"
                    "网页会显示成代码；如确为公式请改用 $…$"
                )

        for match in MD_LINK.finditer(prose):
            target = match.group(1).strip()
            # 支持 [x](<path with space>) 与 [x](path "title") 两种合法写法：
            # 先去掉可选的 title，再剥掉尖括号。
            target = re.sub(r"\s+(['\"]).*\1$", "", target).strip()
            if target.startswith("<") and target.endswith(">"):
                target = target[1:-1].strip()
            if target.startswith(SKIP_LINK_PREFIXES):
                continue
            target = target.split("#", 1)[0].split("?", 1)[0]
            if not target:
                continue
            base = os.path.dirname(os.path.abspath(path))
            resolved = os.path.normpath(os.path.join(base, target))
            if not os.path.exists(resolved):
                problems.append(f"行 {lineno}: 相对链接目标不存在: {target}")

    flush_table()
    if in_fence:
        problems.append("代码围栏未闭合")
    if in_math:
        problems.append("$$ 公式块未闭合")
    return problems, warnings, len(fence_lines), math_blocks, inline_math


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__)
        return 2

    exit_code = 0
    for path in argv[1:]:
        try:
            problems, warnings, fences, math_blocks, inline_math = lint(path)
        except OSError as exc:
            print(f"== {path} ==\n无法读取: {exc}")
            exit_code = 1
            continue

        print(f"== {path} ==")
        fence_state = "成对" if fences % 2 == 0 else "未闭合"
        print(f"代码围栏: {fences} 行（{fence_state}）；独立公式块: {math_blocks} 个；行内公式: {inline_math} 个")
        if problems:
            exit_code = 1
            for problem in problems:
                print(f"  - {problem}")
        else:
            print("问题：无")
        if warnings:
            print("提示（不阻断）：")
            for warning in warnings:
                print(f"  - {warning}")

    return exit_code


if __name__ == "__main__":
    sys.exit(main(sys.argv))
