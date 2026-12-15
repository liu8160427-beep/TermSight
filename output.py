"""Formatting for visible GNOME Terminal text. Never execute terminal output."""
import re


PROMPT = re.compile(
    r"^(?:\([^()\n]+\) )*(?:[\w.-]+@[\w.-]+:[^\n]*?|\[[^]\n]+\])[$#] (?P<cmd>.*)$"
)
SECRET = re.compile(
    r"""(?ix)
    (?P<key>
        \b(?:authorization|proxy-authorization|cookie|set-cookie)\s*:
        |(?:^|[\s?&'"])(?:--?)?(?:[\w-]*[_-])?
        (?:password|passwd|secret|token|api[_-]?key|access[_-]?key|密码|令牌)
        ['"]?(?:\s*[:=]\s*|\s+)
        |\bbearer\s+
    ).*$
    """
)
TOKEN = re.compile(r"\b(?:gh[pousr]_|github_pat_|sk-|glpat-)[\w-]{10,}")
URL_AUTH = re.compile(r"(://[^/\s:@]+:)[^/\s@]+@")


def redact(text):
    text = re.sub(r"-----BEGIN [^\n]*?PRIVATE KEY-----.*?(?:-----END [^\n]*?PRIVATE KEY-----|\Z)",
                  "[已隐藏私钥]", text, flags=re.S)
    result = []
    for line in text.splitlines():
        line = URL_AUTH.sub(r"\1***@", line)
        line = TOKEN.sub("***", line)
        result.append(SECRET.sub(r"\g<key>***", line))
    return result


def format_output(text, lines, command=False):
    rows = redact(text.rstrip("\n"))
    while rows and not rows[-1].strip():
        rows.pop()
    if not command:
        return "\n".join(rows[-lines:])[-12000:]
    # Treat a final prompt without input as a delimiter, never as a command.
    end = len(rows)
    if rows and (match := PROMPT.match(rows[-1] + " ")) and not match["cmd"].strip():
        end -= 1
    for index in range(end - 1, -1, -1):
        match = PROMPT.match(rows[index])
        if not match:
            continue
        if not match["cmd"].strip():
            break
        output = rows[index + 1:end]
        tail = "\n".join(output[-lines:])
        return {
            "command": match["cmd"][:2000],
            "output": tail[-10000:],
            "truncated": len(output) > lines or len(tail) > 10000 or len(match["cmd"]) > 2000,
            "prompt_returned": end < len(rows),
        }
    return {"command": None, "message": "当前可见区域未识别到命令，请滚动到命令所在位置。"}
