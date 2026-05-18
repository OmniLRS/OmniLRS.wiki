#!/usr/bin/env python3
"""Generate root and nested _Sidebar.md files for the OmniLRS GitHub wiki.

Pages are auto-discovered from the folder structure. Each folder must contain
a .md file matching the folder name (e.g. installation/installation.md).
Home.md lives at the root.

Page ordering is read from sidebar_order.conf (one folder name per line).
Display names are derived from folder names in Title Case.

Usage:
    cd OmniLRS.wiki
    python3 generate_sidebars.py          # preview what would be written
    python3 generate_sidebars.py --write  # overwrite all _Sidebar.md files

Workflow:
    1. Edit/add/remove .md files and folders as needed
    2. If you added or reordered a page, update sidebar_order.conf
    3. Run this script with --write to regenerate all sidebars
"""

import argparse
import difflib
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

# ANSI color codes (disabled when stdout is not a TTY)
if sys.stdout.isatty():
    _RED = "\033[31m"
    _GREEN = "\033[32m"
    _CYAN = "\033[36m"
    _DIM = "\033[2m"
    _RESET = "\033[0m"
else:
    _RED = _GREEN = _CYAN = _DIM = _RESET = ""

SPECIAL_FILES = {"_Sidebar.md", "_Footer.md"}
SKIP_DIRS = {"media", ".git"}
CONFIG_FILE = "sidebar_order.conf"


# ── Data model ─────────────────────────────────────────────────────────────

@dataclass
class Page:
    slug: str               # wiki page name (filename without .md)
    directory: str | None   # subfolder name (None for Home)
    md_path: Path | None = None
    nav_name: str = ""      # display name derived from folder name
    headings: list = field(default_factory=list)


# ── Helpers ────────────────────────────────────────────────────────────────

def folder_to_title(name: str) -> str:
    """Convert folder name to Title Case display name.

    'getting_started' -> 'Getting Started'
    'FAQ'             -> 'FAQ'
    """
    return name.replace("_", " ").replace("-", " ").title()


# ── Config parsing ─────────────────────────────────────────────────────────

def parse_config(config_path: Path) -> list[str]:
    """Parse sidebar_order.conf into an ordered list of folder names."""
    entries = []
    if not config_path.exists():
        return entries
    with open(config_path, encoding="utf-8") as f:
        for raw_line in f:
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue
            entries.append(line)
    return entries


# ── Page discovery ─────────────────────────────────────────────────────────

def find_content_md(directory: Path) -> Path | None:
    """Find the content .md file matching the directory name."""
    # Prefer file matching directory name
    target = directory / f"{directory.name}.md"
    if target.exists():
        return target
    # Case-insensitive fallback
    for f in directory.iterdir():
        if f.is_file() and f.suffix == ".md" and f.name not in SPECIAL_FILES:
            if f.stem.lower() == directory.name.lower():
                return f
    # Last resort: any content .md
    for f in directory.iterdir():
        if f.is_file() and f.suffix == ".md" and f.name not in SPECIAL_FILES:
            return f
    return None


def discover_pages(wiki_root: Path, ordered_dirs: list[str]) -> list[Page]:
    """Build ordered page list from config + auto-discovery."""
    pages = []
    seen_dirs = set()

    for dirname in ordered_dirs:
        if dirname == ".":
            # Home.md at root
            home_path = wiki_root / "Home.md"
            if not home_path.exists():
                print(f"  WARNING: Home.md not found, skipping", file=sys.stderr)
                continue
            pages.append(Page(
                slug="Home",
                directory=None,
                md_path=home_path,
                nav_name="Home",
            ))
            seen_dirs.add(".")
            continue

        dir_path = wiki_root / dirname
        if not dir_path.is_dir():
            print(f"  WARNING: Directory '{dirname}' not found, skipping",
                  file=sys.stderr)
            continue

        md_path = find_content_md(dir_path)
        if md_path is None:
            print(f"  WARNING: No .md content file in '{dirname}', skipping",
                  file=sys.stderr)
            continue

        pages.append(Page(
            slug=md_path.stem,
            directory=dirname,
            md_path=md_path,
            nav_name=folder_to_title(dirname),
        ))
        seen_dirs.add(dirname)

    # Auto-discover any directories not listed in config (append at end)
    for child in sorted(wiki_root.iterdir()):
        if not child.is_dir():
            continue
        if child.name.startswith(".") or child.name in seen_dirs:
            continue
        if child.name in SKIP_DIRS:
            continue
        md_path = find_content_md(child)
        if md_path is None:
            continue
        pages.append(Page(
            slug=md_path.stem,
            directory=child.name,
            md_path=md_path,
            nav_name=folder_to_title(child.name),
        ))
        print(f"  NOTE: Auto-discovered '{child.name}' (not in {CONFIG_FILE})",
              file=sys.stderr)

    return pages


# ── Heading parsing ────────────────────────────────────────────────────────

def heading_to_anchor(text: str) -> str:
    """Convert heading text to a GitHub-style anchor slug.

    GitHub preserves double-hyphens from stripped characters like &,
    e.g. 'RTXRealTime & RTXInteractive' -> 'rtxrealtime--rtxinteractive'
    """
    anchor = text.lower()
    anchor = re.sub(r"[^\w\s-]", "", anchor)
    anchor = anchor.strip()
    anchor = re.sub(r"\s", "-", anchor)
    return anchor


def parse_headings(filepath: Path) -> list[tuple[int, str]]:
    """Return list of (level, title) from a markdown file."""
    headings = []
    if not filepath.exists():
        print(f"  WARNING: {filepath} not found, skipping", file=sys.stderr)
        return headings

    with open(filepath, encoding="utf-8") as f:
        in_code_block = False
        for line in f:
            stripped = line.strip()
            if stripped.startswith("```"):
                in_code_block = not in_code_block
                continue
            if in_code_block:
                continue
            m = re.match(r"^(#{1,6})\s+(.+)$", stripped)
            if m:
                level = len(m.group(1))
                title = m.group(2).strip()
                headings.append((level, title))
    return headings


def get_h1(page: Page) -> str | None:
    """Return the first H1 title from a page's headings."""
    for level, title in page.headings:
        if level == 1:
            return title
    return None


# ── Sidebar generation ─────────────────────────────────────────────────────

def generate_root_sidebar(pages: list[Page]) -> str:
    """Generate the root _Sidebar.md content."""
    lines = ["## Table of Contents"]

    for page in pages:
        # Display title: H1 from the file, fallback to folder-derived name
        h1 = get_h1(page)
        title = h1 or page.nav_name

        # Top-level link
        if h1 and heading_to_anchor(h1) != page.slug.lower():
            # H1 anchor differs from slug — include it (e.g., Robots)
            lines.append(f"- [{title}]({page.slug}#{heading_to_anchor(h1)})")
        else:
            lines.append(f"- [{title}]({page.slug})")

        # Sub-headings (H2 only, indented)
        for level, heading_text in page.headings:
            if level == 2:
                indent = "  " * (level - 1)
                anchor = heading_to_anchor(heading_text)
                lines.append(f"{indent}- [{heading_text}]({page.slug}#{anchor})")

    return "\n".join(lines) + "\n"


def generate_nested_sidebar(page: Page, prev_page: Page | None,
                            next_page: Page | None) -> str:
    """Generate a nested _Sidebar.md for a specific page."""
    lines = ["## Table of Contents"]

    if prev_page:
        lines.append(f"- [Previous ({prev_page.nav_name})]({prev_page.slug})")

    for level, title in page.headings:
        if level == 1:
            anchor = heading_to_anchor(title)
            lines.append(f"- [{title}](#{anchor})")
        elif level >= 2:
            indent = "  " * (level - 1)
            anchor = heading_to_anchor(title)
            lines.append(f"{indent}- [{title}](#{anchor})")

    if next_page:
        lines.append(f"- [Next ({next_page.nav_name})]({next_page.slug})")

    lines.append("- [Back to Home](Home)")
    return "\n".join(lines) + "\n"


# ── Diff display ───────────────────────────────────────────────────────────

def _print_diff(filepath: Path, new_content: str) -> None:
    """Print a colored diff between the existing file and the new content."""
    if not filepath.exists():
        print(f"  {_GREEN}(new file){_RESET}")
        for line in new_content.splitlines():
            print(f"  {_GREEN}+ {line}{_RESET}")
        return

    old_content = filepath.read_text(encoding="utf-8")
    if old_content == new_content:
        print(f"  {_DIM}(no changes){_RESET}")
        return

    old_lines = old_content.splitlines(keepends=True)
    new_lines = new_content.splitlines(keepends=True)
    diff = difflib.unified_diff(
        old_lines, new_lines,
        fromfile=f"current {filepath.name}",
        tofile=f"generated {filepath.name}",
    )
    for line in diff:
        line = line.rstrip("\n")
        if line.startswith("+++") or line.startswith("---"):
            print(f"{_CYAN}{line}{_RESET}")
        elif line.startswith("+"):
            print(f"{_GREEN}{line}{_RESET}")
        elif line.startswith("-"):
            print(f"{_RED}{line}{_RESET}")
        elif line.startswith("@@"):
            print(f"{_CYAN}{line}{_RESET}")
        else:
            print(f" {line}")


# ── Main ───────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--write", action="store_true",
                        help="Write files to disk (default: preview only)")
    parser.add_argument("--wiki-root", type=Path, default=Path("."),
                        help="Path to wiki repo root (default: current dir)")
    args = parser.parse_args()

    wiki_root = args.wiki_root.resolve()
    config_path = wiki_root / CONFIG_FILE

    if not (wiki_root / "Home.md").exists():
        print(f"ERROR: {wiki_root} doesn't look like a wiki repo "
              "(no Home.md found)", file=sys.stderr)
        sys.exit(1)

    if not config_path.exists():
        print(f"ERROR: {config_path} not found. Create it with page ordering.\n"
              f"See comments in this script for format.", file=sys.stderr)
        sys.exit(1)

    # Discover and parse pages
    print("Discovering pages...")
    ordered_dirs = parse_config(config_path)
    pages = discover_pages(wiki_root, ordered_dirs)

    print("Parsing headings...")
    for page in pages:
        page.headings = parse_headings(page.md_path)
        h_count = len([h for h in page.headings if h[0] >= 2])
        rel_path = page.md_path.relative_to(wiki_root)
        print(f"  {page.slug}: {h_count} sub-headings from {rel_path}")

    # Generate root sidebar
    root_content = generate_root_sidebar(pages)
    root_path = wiki_root / "_Sidebar.md"

    # Generate nested sidebars
    nested = {}
    for i, page in enumerate(pages):
        if page.directory is None:
            continue
        prev_page = pages[i - 1] if i > 0 else None
        next_page = pages[i + 1] if i < len(pages) - 1 else None
        content = generate_nested_sidebar(page, prev_page, next_page)
        nested_path = wiki_root / page.directory / "_Sidebar.md"
        nested[nested_path] = content

    # Output
    if args.write:
        print(f"\nWriting {root_path.relative_to(wiki_root)}")
        root_path.write_text(root_content, encoding="utf-8")
        for path, content in nested.items():
            print(f"Writing {path.relative_to(wiki_root)}")
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
        print(f"\nDone. Wrote {1 + len(nested)} sidebar files.")
    else:
        all_files = [(root_path, root_content, "ROOT")] + [
            (p, c, "NESTED") for p, c in nested.items()
        ]
        for filepath, new_content, kind in all_files:
            label = filepath.relative_to(wiki_root)
            print(f"\n{'='*60}")
            print(f"{kind}: {label}")
            print(f"{'='*60}")
            _print_diff(filepath, new_content)
        print(f"\nPreview only. Use --write to save files.")


if __name__ == "__main__":
    main()
