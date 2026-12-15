import json
import os
import sys

import gi
from output import format_output

bus = f"/run/user/{os.getuid()}/bus"
if os.path.exists(bus):
    os.environ.setdefault("DBUS_SESSION_BUS_ADDRESS", f"unix:path={bus}")

gi.require_version("Atspi", "2.0")
from gi.repository import Atspi, GLib


# Restrict discovery to terminal emulators; never walk other desktop apps.
TERMINALS = {
    "gnome-terminal-server": "GNOME Terminal",
    "kgx": "GNOME Console",
    "org.gnome.console": "GNOME Console",
    "ptyxis": "Ptyxis",
    "org.gnome.ptyxis": "Ptyxis",
    "xfce4-terminal": "Xfce Terminal",
    "mate-terminal": "MATE Terminal",
    "tilix": "Tilix",
    "terminator": "Terminator",
}


def children(node):
    for i in range(node.get_child_count()):
        child = node.get_child_at_index(i)
        if child is not None:
            yield child


def panes(node, depth=0):
    if node.get_role() == Atspi.Role.TERMINAL:
        if node.get_state_set().contains(Atspi.StateType.SHOWING):
            yield node
    elif depth < 14:
        for child in children(node):
            yield from panes(child, depth + 1)


def discover():
    for app in children(Atspi.get_desktop(0)):
        try:
            name = TERMINALS.get((app.get_name() or "").casefold())
            if not name:
                continue
            for window in children(app):
                for pane in panes(window):
                    key = f"{app.get_process_id()}:{pane.path.rsplit('/', 1)[-1]}"
                    yield key, name, window, pane
        except GLib.Error:
            # A window can disappear while the desktop is being enumerated.
            continue


def main():
    listing = []
    for key, name, window, pane in discover():
        if len(sys.argv) == 1:
            rect = pane.get_extents(Atspi.CoordType.SCREEN)
            listing.append(dict(
                id=key, app=name, window=window.path.rsplit("/", 1)[-1],
                focused=pane.get_state_set().contains(Atspi.StateType.FOCUSED),
                characters=pane.get_character_count(),
                position=[rect.x, rect.y], size=[rect.width, rect.height],
            ))
        elif key == sys.argv[1]:
            text = Atspi.Text.get_text(pane, 0, -1)
            result = format_output(text, int(sys.argv[2]), sys.argv[3:] == ["last"])
            print(result if isinstance(result, str) else json.dumps(result, ensure_ascii=False))
            return
    if len(sys.argv) > 1:
        sys.exit("找不到指定终端，请切换到目标标签并重新列出终端。")
    print(json.dumps(listing))


if __name__ == "__main__":
    main()
