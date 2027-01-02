"""Read-only Textual phase tree. All workflow data comes from Reader."""

import argparse
import asyncio
import json
import sys
from dataclasses import dataclass, field, replace
from pathlib import Path

from rich.cells import cell_len
from rich.text import Text
from textual.app import App
from textual.widgets import Static

import viewer_rex as rex
from viewer_data import Reader, Row, ViewerError, label, literal


@dataclass
class Position:
    selected: str = ""
    expanded: set[str] = field(default_factory=set)
    top: str = ""


class Outline:
    """Anchor the viewport, folds and cursor to identities, including during search."""

    def __init__(self):
        self.rows = {}
        self.parents = {}
        self.pos = Position()
        self.saved = None
        self.query = ""
        self.typing = False

    def replace(self, rows):
        old = self.parents
        self.rows, self.parents = {}, {}

        def add(row, parents):
            self.rows[row.key] = row
            self.parents[row.key] = parents
            for child in row.children:
                add(child, (*parents, row.key))

        for row in rows:
            add(row, ())
        missing = False
        for pos in (self.pos, self.saved):
            if not pos:
                continue
            if pos.selected not in self.rows:
                missing |= bool(pos.selected)
                pos.selected = next((k for k in reversed(old.get(pos.selected, ()))
                                     if k in self.rows), next(iter(self.rows), ""))
            pos.expanded.intersection_update(self.rows)
            pos.expanded.update(self.parents.get(pos.selected, ()))
        return missing

    def select(self, key, expand=False):
        if key in self.rows:
            self.pos.selected = key
            self.pos.expanded.update(self.parents[key])
            if expand:
                self.pos.expanded.add(key)

    def visible(self):
        return [k for k in self.rows if self.pos.expanded.issuperset(self.parents[k])]

    def window(self, height):
        keys = self.visible()
        if not keys:
            return []
        index = keys.index(self.pos.selected)
        first = keys.index(self.pos.top) if self.pos.top in keys else 0
        first = max(0, index - height + 1, min(first, index, len(keys) - height))
        self.pos.top = keys[first]
        return keys[first:first + height]

    def move(self, command):
        keys = self.visible()
        if not keys:
            return
        key = self.pos.selected
        row = self.rows[key]
        index = keys.index(key)
        if command in ("j", "k", "gg", "G"):
            delta = {"j": 1, "k": -1, "gg": -len(keys), "G": len(keys)}[command]
            self.select(keys[max(0, min(index + delta, len(keys) - 1))])
        elif command == "h":
            if row.children and key in self.pos.expanded:
                self.pos.expanded.remove(key)
            elif self.parents[key]:
                self.select(self.parents[key][-1])
        elif command == "l" and row.children:
            if key in self.pos.expanded:
                self.select(row.children[0].key)
            else:
                self.pos.expanded.add(key)
        elif command == "za" and row.children:
            self.pos.expanded.symmetric_difference_update({key})
        elif command == "zR":
            self.pos.expanded.update(self.rows)
        elif command == "zM":
            if self.parents[key]:
                self.select(self.parents[key][0])
            self.pos.expanded.clear()

    def search(self):
        if self.saved is None:
            self.saved = self.pos
            self.pos = Position(self.pos.selected, self.pos.expanded.copy(), self.pos.top)
        self.typing = True
        self.query = ""

    def match(self, step=0, root=None):
        needle = self.query.casefold()
        if not needle:
            return True
        matches = [key for key, row in self.rows.items()
                   if needle in row.label.casefold() or needle in row.state.casefold()
                   or (root and needle in str(Path(key).relative_to(root)).casefold())]
        if not matches:
            return False
        key = self.pos.selected
        index = matches.index(key) + step if key in matches else 0
        self.select(matches[index % len(matches)])
        return True

    def end_search(self, restore=False):
        if restore and self.saved:
            self.pos = self.saved
        self.saved = None
        self.query = ""
        self.typing = False


def badge(state):
    for word, icon, color in (
        ("running", "*", "bright_cyan"), ("defect", "x", "bright_red"),
        ("denied", "#", "bright_red"), ("blocked", "#", "bright_yellow"),
        ("interrupted", "?", "bright_yellow"), ("paused", "|", "bright_yellow"),
        ("unknown", "?", "bright_yellow"), ("gap", "!", "bright_yellow"),
        ("issue", "!", "bright_yellow"), ("queued", "~", "cyan"),
        ("done", "+", "bright_green"), ("skipped", "-", "dim"),
        ("expected", "·", "dim"), ("waiting", "|", "yellow"),
    ):
        if word in state.lower():
            return icon, color
    return " ", ""


def compact_label(root, feature, width):
    """Keep the slug and the closest owner components when space is short."""
    title = label(root, feature)
    app = feature.parents[2]
    if cell_len(title) <= width or app == root or not app.is_relative_to(root):
        return title
    slug = literal(feature.name)
    owners = literal(app.relative_to(root)).split("/")
    budget = max(width // 3, width - cell_len(slug) - 3)
    suffix = owners.pop()
    while owners and cell_len("…/" + owners[-1] + "/" + suffix) <= budget:
        suffix = owners.pop() + "/" + suffix
    if cell_len("…/" + suffix) > budget:
        tail = Text(suffix[::-1])
        tail.truncate(max(1, budget - 1))
        owner = "…" + tail.plain[::-1]
    else:
        owner = "…/" + suffix
    return owner + " / " + slug


def split_line(left, right, width, style="", right_style=""):
    """Reserve status columns first. Measure terminal cells instead of characters."""
    left = Text(left, style=style) if isinstance(left, str) else left
    left.truncate(max(1, width - cell_len(right) - 1), overflow="ellipsis")
    line = Text()
    line.append(left)
    line.append(" " * max(1, width - line.cell_len - cell_len(right)))
    line.append(right, style=right_style)
    line.truncate(width, overflow="ellipsis")
    return line


HELP = (
    "j k / arrows     Move",
    "gg / G           First / last",
    "h l / arrows     Parent / child",
    "za  zM  zR       Toggle / fold / expand",
    "Enter            Toggle / read document",
    "/  n  N          Find / next / previous",
    "Esc              Leave search or help",
    "i                Full location and selection",
    "f                Follow current work",
    "r                Choose run",
    "Backspace        All features",
    "q                Quit viewer",
)


class Viewer(App):
    CSS = "Static { width: 100%; height: 100%; overflow: hidden; }"
    ENABLE_COMMAND_PALETTE = False

    def __init__(self, reader, selection, run_id=None, follow=False, anchor=None):
        super().__init__()
        self.reader = reader
        self.initial = selection
        self.root = selection.root
        self.requested = run_id
        self.anchor = anchor
        self.follow = follow
        self.feature = self.run_id = self.snapshot = None
        self.listener = None
        self.generation = 0
        self.read_lock = asyncio.Lock()
        self.panel = Static(markup=False)
        self.reset("features")

    def compose(self):
        yield self.panel

    def reset(self, page):
        self.generation += 1
        self.page = page
        self.outline = Outline()
        self.run_id = self.snapshot = self.confirm = None
        self.prefix = self.notice = self.message = ""
        self.stale = self.halted = self.busy = self.details = self.helping = False

    def on_mount(self):
        self.listener = rex.Listener(self.anchor)
        if self.initial.feature:
            self.choose(self.initial.feature)
        else:
            self.show_features(self.initial)
        self.set_interval(1, self.refresh_snapshot)
        self.set_interval(0.08, self.resume_request)

    def on_unmount(self):
        if self.listener:
            self.listener.close()

    def resume_request(self):
        request = self.listener.poll(self.feature, self.run_id)
        if request:
            self.root, self.anchor = request
            self.helping = self.details = False
            self.message = self.prefix = ""
            self.confirm = None
            self.outline.end_search()
            self.follow = True
            self.focus_work()
            self.refresh_snapshot()
            self.draw()

    def load(self, read, accept):
        """Serialize access to the shared denial record. Discard replies after a switch."""
        generation = self.generation
        self.busy = True

        async def read_once():
            try:
                async with self.read_lock:
                    if generation != self.generation:
                        return
                    result = await asyncio.to_thread(read)
            except ViewerError as exc:
                if generation == self.generation:
                    self.busy = False
                    self.halted = exc.denied
                    self.stale = self.snapshot is not None
                    self.notice = "Unavailable · " + str(exc) if not self.stale else str(exc)
                    self.confirm = None
                    self.draw()
            else:
                if generation == self.generation:
                    self.busy = False
                    accept(result)

        self.run_worker(read_once())
        if not self.snapshot:
            self.draw()

    def show_features(self, selection, previous=None):
        self.outline.replace(Row(str(path), label(self.root, path), "", (), None)
                             for path in selection.features)
        self.outline.select(str(previous))
        self.notice = selection.notice
        self.draw()

    def back(self):
        previous, root = self.feature, self.root
        self.reset("features")
        self.feature = self.requested = None
        self.follow = False
        self.load(lambda: self.reader.resolve(root),
                  lambda selection: self.show_features(selection, previous))

    def choose(self, feature, chooser=False):
        previous = self.run_id
        self.feature = feature
        if self.requested is not None:
            run_id, self.requested = self.requested, None
            self.watch(run_id)
            return

        def show_runs(runs):
            if not runs or (len(runs) == 1 and not chooser):
                self.watch(runs[0].id if runs else None)
                return
            self.outline.replace(Row(run.id, literal(run.id), run.status, (), None)
                                 for run in runs)
            self.outline.select(previous)
            self.draw()

        self.reset("runs")
        self.load(lambda: self.reader.runs(feature), show_runs)

    def watch(self, run_id):
        self.reset("tree")
        self.run_id = run_id
        self.refresh_snapshot()

    def refresh_snapshot(self):
        if self.page != "tree" or self.busy or self.halted:
            return
        feature, run_id = self.feature, self.run_id

        def update(snapshot):
            if self.snapshot == snapshot and not self.stale:
                return
            first = self.snapshot is None
            self.stale = False
            self.notice = snapshot.notice
            self.snapshot = snapshot
            selected = self.outline.pos.selected
            prior = self.outline.rows.get(selected)
            if self.outline.replace(snapshot.rows):
                self.message = "Selection gone · moved to parent"
                self.confirm = None
            elif prior and prior.document and self.outline.rows[selected].document != prior.document:
                self.confirm = None
                self.outline.move("h")
                self.message = "Document changed · select again"
            if first or self.follow:
                self.focus_work()
            self.draw()

        self.load(lambda: self.reader.snapshot(feature, run_id), update)

    def focus_work(self):
        if self.snapshot:
            self.outline.select(self.snapshot.focus, expand=True)

    async def open_document(self, row, confirmed=False):
        async with self.read_lock:
            if self.stale or self.outline.rows.get(self.outline.pos.selected) != row:
                self.message = "View changed · select again"
                return
            try:
                path, warning = self.reader.check(self.feature, self.run_id, row.document)
                if warning and (not confirmed or self.confirm != (row, path, warning)):
                    self.confirm = row, path, warning
                    return
                self.confirm = None
                rex.reader(self.anchor, self.feature.parents[2], path)
                self.message = "Opened current file in Rexidian"
            except (ViewerError, rex.ViewerError) as exc:
                self.confirm = None
                self.message = str(exc)

    async def on_key(self, event):
        key = event.character if event.is_printable else event.key
        tree = self.outline
        row = tree.rows.get(tree.pos.selected)
        self.message = ""
        scope = self.root if self.page == "features" else None
        if self.confirm:
            if key == "y" and row:
                await self.open_document(row, confirmed=True)
            else:
                self.confirm = None
        elif tree.typing:
            if key == "escape":
                tree.end_search(restore=True)
            else:
                if key == "backspace":
                    tree.query = tree.query[:-1]
                elif key == "enter":
                    tree.typing = False
                elif event.is_printable:
                    tree.query += event.character
                if not tree.match(root=scope):
                    self.message = "No matches"
        elif key == "q":
            self.exit()
            return
        elif self.helping or key == "?":
            self.helping = not self.helping
        elif key == "i":
            self.details = not self.details
        elif key == "escape" and self.details:
            self.details = False
        elif key == "escape" and tree.saved:
            tree.end_search(restore=True)
        elif key == "backspace" or (key == "escape" and self.page == "features"):
            self.back()
            return
        elif key == "f" and self.page == "tree":
            tree.end_search()
            self.follow = not self.follow
            if self.follow:
                self.focus_work()
        else:
            self.follow = False
            if key == "r" and self.feature:
                self.choose(self.feature, chooser=True)
                return
            if key == "enter" and row:
                if self.page == "features":
                    self.choose(Path(row.key))
                    return
                if self.page == "runs":
                    self.watch(row.key)
                    return
                if row.document:
                    await self.open_document(row)
                else:
                    tree.move("za")
            elif key == "/":
                tree.search()
            elif key in ("n", "N") and tree.saved:
                if not tree.match(1 if key == "n" else -1, scope):
                    self.message = "No matches"
            elif key in ("z", "g") and not self.prefix:
                self.prefix = key
                self.draw()
                return
            else:
                arrows = {"up": "k", "down": "j", "left": "h", "right": "l"}
                tree.move(self.prefix + arrows.get(key, key))
        self.prefix = ""
        self.draw()

    def on_resize(self):
        if self.is_mounted:
            self.draw()

    def row_line(self, key, width):
        tree = self.outline
        row = tree.rows[key]
        selected = key == tree.pos.selected
        left = Text("▎ " if selected else "  ", style="bold bright_blue")
        if self.page == "tree":
            icon, color = badge(row.state)
            left.append("  " * len(tree.parents[key]))
            left.append(("▾ " if key in tree.pos.expanded else "▸ ") if row.children else "  ")
            left.append(icon + " ", style=color)
        else:
            color = "bright_cyan"
        name = compact_label(self.root, Path(key), width - 3) if self.page == "features" else row.label
        left.append(name, style="bold" if row.children else "")
        line = split_line(left, row.state, width, right_style=color)
        if selected:
            line.stylize("reverse bold")
        return line

    def draw(self):
        width, height = self.size
        if width < 1 or height < 1:
            return
        tree = self.outline
        current = tree.rows.get(tree.pos.selected)
        title = label(self.root, self.feature) if self.feature else "Features / " + literal(self.root.name)
        mode = "FOLLOW" if self.follow else "BROWSE"
        identity = ""
        if self.page == "tree":
            identity = literal(self.run_id) if self.run_id is not None else "Plan"
            if cell_len(title + " / " + identity + " " + mode) <= width:
                title, identity = title + " / " + identity, ""
        else:
            mode = f"{len(tree.rows)} " + ("runs" if self.feature else "found")
        if self.feature and cell_len(title + " " + mode) > width:
            title = compact_label(self.root, self.feature, width - cell_len(mode) - 1)
        lines = [split_line(title, mode, width, "bold", "bold bright_cyan")]
        if identity:
            lines.extend(Text(identity, style="bold").wrap(self.console, width))
        if self.snapshot:
            snap = self.snapshot
            lines.append(split_line(snap.phase, snap.attention, width, "bold"))
            lines.append(split_line(snap.status, "recorded" if self.run_id else "", width))
        if self.stale:
            lines.append(Text("STALE · " + self.notice, style="bold bright_red"))
        elif self.notice:
            lines.extend(Text(self.notice, style="bright_yellow").wrap(self.console, width))
        elif self.busy and not self.snapshot:
            lines.append(Text("Reading…", style="dim"))
        lines.append(Text("─" * width, style="dim"))
        footer = []
        if self.confirm:
            footer.append(Text(self.confirm[2], style="bright_yellow"))
            hints = "Read current file?  y yes  Esc cancel"
        elif tree.typing or tree.saved:
            hints = "/" + tree.query + ("▏" if tree.typing else "   n/N next   Esc restore")
        elif self.helping:
            hints = "Esc return   q quit"
        elif self.prefix:
            hints = self.prefix + "…"
        elif self.page == "tree":
            hints = "⌫ features  r runs  f follow  ? help  q"
        else:
            hints = "Enter open  / find  ? help  q quit"
        if self.message:
            footer.append(Text(self.message, style="bright_yellow"))
        if current and (self.page != "tree" or self.details) and not self.helping:
            if self.feature and self.details:
                location = (self.feature.relative_to(self.root)
                            if self.feature.is_relative_to(self.root) else self.feature.name)
                footer.extend(Text(literal(location), style="bold bright_cyan").wrap(self.console, width))
            if self.page == "features":
                detail = literal(str(Path(current.key).relative_to(self.root)))
            elif current.document:
                detail = literal(str(current.document.path.relative_to(self.feature)))
            else:
                detail = current.label + "  " + current.state
            footer.extend(Text(detail, style="bright_cyan").wrap(self.console, width))
        footer.append(Text(hints, style="bold"))
        available = max(1, height - len(lines) - len(footer))
        if self.helping:
            lines = [Text("Viewer keys", style="bold bright_cyan"), *map(Text, HELP)]
        else:
            lines.extend(self.row_line(key, width) for key in tree.window(available))
        lines.extend(Text() for _ in range(height - len(lines) - len(footer)))
        lines.extend(footer)
        for line in lines:
            line.truncate(width, overflow="ellipsis")
        self.panel.update(Text("\n").join(lines))


def main(argv=None):
    parser = argparse.ArgumentParser(prog="bdd-view", description="Inspect BDD features in Rex.")
    parser.add_argument("target", nargs="?", help="exact slug, directory, feature or spec.md")
    parser.add_argument("--run", help="exact run ID within the selected feature")
    parser.add_argument("--session", help="Rex session ID")
    parser.add_argument("--block", help="work pane ID")
    parser.add_argument("--launch", type=Path, help=argparse.SUPPRESS)
    parser.add_argument("--inside", help=argparse.SUPPRESS)
    parser.add_argument("--follow", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--partial", help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    try:
        root = args.launch if args.inside else Path.cwd()
        reader = Reader()
        if args.inside and (not root or not args.block or not args.session):
            raise ViewerError("Missing viewer launch context")
        if args.inside and args.partial:
            reader.excluded.update(json.loads(args.partial))
        selection = reader.resolve(root, args.target)
        if args.inside:
            if args.follow:
                selection = replace(selection, root=root)
            anchor = rex.Anchor(args.session, args.inside, args.block)
            Viewer(reader, selection, args.run, args.follow, anchor).run()
        else:
            target = str(selection.feature) if selection.feature else args.target
            rex.manual(root, target, args.run, args.session, args.block, sorted(reader.excluded))
    except (ViewerError, rex.ViewerError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    except (OSError, ValueError, TypeError):
        print("Viewer unavailable. Check launch location and Rex target.", file=sys.stderr)
        return 1
    return 0
