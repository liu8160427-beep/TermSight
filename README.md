# TermSight · 终端之眼

[简体中文](#简体中文) · [English](#english)

让 AI 助手按需读取你正在使用的 GNOME 终端，无需复制输出或切换到 tmux。

A read-only MCP server that lets your AI assistant inspect the GNOME Terminal you already use. No copy-pasting or tmux session required.

## 简体中文

在普通终端里运行命令，然后问助手：「帮我看一下刚才那条命令为什么报错？」TermSight 通过 Linux 桌面的 AT-SPI 无障碍接口读取指定终端的可见文字。它不发送按键、不执行终端命令，也不持续记录屏幕。

### 安装与连接

已验证环境：Ubuntu 24.04、GNOME Terminal、X11、Bash。其他终端、Wayland 和纯 SSH 服务器尚未验证。MCP 客户端需要在同一用户的图形桌面会话中运行。

```bash
sudo apt install git python3-venv python3-gi gir1.2-atspi-2.0
git clone https://github.com/liu8160427-beep/TermSight.git
cd TermSight
python3 -m venv venv
venv/bin/python -m pip install -r requirements.txt
opencode mcp add terminal_reader --global -- "$PWD/venv/bin/python" "$PWD/server.py"
opencode mcp list
```

使用其他支持本地 stdio 的 MCP 客户端时，将启动命令设为项目内 `venv/bin/python` 的绝对路径，参数为 `server.py` 的绝对路径。系统的 `/usr/bin/python3` 负责访问桌面接口。

### 试一试

1. 在 GNOME 终端运行 `echo '你好，TermSight'`，保持结果可见。
2. 告诉助手：「用 TermSight 看看我刚才输入了什么。」有多个窗口时，可以补充「看左侧窗口」。
3. 如果读到的是助手自己的界面，请重新列出终端，按位置、大小或 ID 选择目标窗口。

| 工具 | 用途 |
|---|---|
| `list_terminals()` | 列出可见面板的 ID、窗口、焦点、位置和大小，不读取正文。 |
| `last_command(terminal_id, lines=15)` | 根据常见 Bash 提示符推断最近可见的输入，分开返回命令和输出。 |
| `read_terminal(terminal_id, lines=15)` | 读取指定面板末尾的可见文字，适合查看报错或自定义提示符。 |

`lines` 可选 1–100。`prompt_returned` 表示检测到后续空提示符，不代表命令成功。`truncated` 只表示工具自身截断了内容。清屏、滚动、命令换行或自定义提示符都可能影响识别。找不到命令时，请把命令滚回可见区域再试。

**隐私：** 返回的文本会进入模型上下文。TermSight 会尝试遮盖常见的密码赋值、令牌、Cookie 和私钥，但无法识别所有敏感内容。在 OpenCode 中可用 `/mcps` 断开连接。

## English

Run a command in your usual terminal, then ask your assistant, “Why did that command fail?” TermSight reads visible text from the selected pane through Linux’s AT-SPI accessibility interface. It does not send keystrokes, run commands in your terminal, or continuously record the screen.

### Installation

Tested on Ubuntu 24.04 with GNOME Terminal, X11, and Bash. Other terminals, Wayland, and SSH-only environments are unverified. Run your MCP client in the same user's graphical desktop session.

```bash
sudo apt install git python3-venv python3-gi gir1.2-atspi-2.0
git clone https://github.com/liu8160427-beep/TermSight.git
cd TermSight
python3 -m venv venv
venv/bin/python -m pip install -r requirements.txt
opencode mcp add terminal_reader --global -- "$PWD/venv/bin/python" "$PWD/server.py"
opencode mcp list
```

For other local stdio MCP clients, use the absolute path to `venv/bin/python` as the command and the absolute path to `server.py` as its argument. The reader uses the system `/usr/bin/python3` to access the desktop.

### Try it

1. Run `echo 'Hello, TermSight'` in GNOME Terminal and keep the result visible.
2. Ask your assistant, “Use TermSight to tell me what I just typed.” If needed, specify a window, such as “the one on the left.”
3. If the assistant sees its own interface, list the panes again and select one by position, size, or ID.

| Tool | Purpose |
|---|---|
| `list_terminals()` | List visible pane IDs, windows, focus, positions, and sizes without reading text. |
| `last_command(terminal_id, lines=15)` | Infer the last visible input from common Bash prompts and return its output separately. |
| `read_terminal(terminal_id, lines=15)` | Read the last visible lines of a pane, useful for error messages or custom prompts. |

`lines` accepts 1–100. `prompt_returned` means a trailing empty prompt was detected, not that the command succeeded. `truncated` only reports clipping by the tool. Clearing the screen, scrolling, wrapped commands, and custom prompts can affect detection. If the command is missing, scroll it back into view.

**Privacy:** Returned text enters the model context. TermSight masks common password assignments, tokens, cookies, and private keys on a best-effort basis. Some secrets may remain visible. Use `/mcps` in OpenCode to disconnect.

## 测试 · Tests

在项目目录运行以下命令，检查命令识别和脱敏逻辑。

Run the command below from the project directory to test prompt detection and redaction.

```bash
python3 -m unittest -v
```
