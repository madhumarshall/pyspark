#!/usr/bin/env python3
"""Interactive PySpark learning manual; it displays snippets without executing them."""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import textwrap
from pathlib import Path
from typing import Any, Sequence

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from pyspark_catalog import CHECKED_AT, GROUPS, CatalogError, Topic, group_map, topic_map, validate_catalog
from latest_updates import check_latest_updates, format_latest_updates

BACK = "__back__"
EXIT = "__exit__"


def menu(title: str, choices: list[tuple[str, Any]], *, back: bool = True) -> Any:
    print(f"\n{'=' * 84}\n{title}\n{'=' * 84}")
    for index, (label, value) in enumerate(choices, 1):
        print(f"{index}. {label}")
    if back:
        print("b. Back")
    print("0. Exit")
    while True:
        try:
            selected = input("Select: ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            return EXIT
        if selected == "0":
            return EXIT
        if back and selected in {"b", "back"}:
            return BACK
        if selected.isdigit() and 1 <= int(selected) <= len(choices):
            return choices[int(selected) - 1][1]
        print("Enter a listed number, b for Back, or 0 to exit.")


def wrap(text: str, width: int = 92) -> str:
    return "\n".join(
        textwrap.fill(line, width=width, subsequent_indent="    ")
        if line.strip()
        else ""
        for line in text.splitlines()
    )


def copy_code(text: str) -> tuple[bool, str]:
    if os.name == "nt" and shutil.which("powershell.exe"):
        result = subprocess.run(
            ["powershell.exe", "-NoProfile", "-Command", "$input | Set-Clipboard"],
            input=text,
            text=True,
            capture_output=True,
            check=False,
        )
        if result.returncode == 0:
            return True, "Windows clipboard"
    for executable, arguments in (
        (shutil.which("pbcopy"), []),
        (shutil.which("wl-copy"), []),
        (shutil.which("xclip"), ["-selection", "clipboard"]),
        (shutil.which("xsel"), ["--clipboard", "--input"]),
    ):
        if executable:
            result = subprocess.run(
                [executable, *arguments],
                input=text,
                text=True,
                capture_output=True,
                check=False,
            )
            if result.returncode == 0:
                return True, executable
    cache = (
        Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
        if os.name == "nt"
        else Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache"))
    )
    destination = cache / "pyspark-manual" / "last-snippet.txt"
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(text, encoding="utf-8")
    return False, f"No clipboard tool; saved the snippet to {destination}"


def print_topic(item: Topic) -> None:
    print(f"\n{'=' * 84}\n{item.title} [{item.topic_id}]\n{'=' * 84}")
    print("\nWhat it is:\n" + wrap(item.concept))
    print("\nWhen to use it:\n" + wrap(item.use_when))
    print("\nHow it works:\n" + wrap(item.architecture))
    print("\nHow to use it:")
    for number, step in enumerate(item.steps, 1):
        print(f"{number}. {step}")
    print("\nRequirements:\n" + wrap(item.requirements))
    print("\nSafety/cautions:\n" + wrap(item.cautions))
    print(f"\nExample ({item.example_language}, display only):\n{item.example}")
    print(f"\nSource: {item.source} (catalog checked {CHECKED_AT})")
    print("\nThe manual never calls Spark, AWS, Azure, Databricks, Kafka, or a database.")


def step_reason(line: str) -> str:
    text = line.strip().lower()
    if not text:
        return "Blank line separates the example steps."
    if text.startswith(("#", "//")):
        return "Comment explaining a boundary or placeholder."
    if text.startswith(("from ", "import ")):
        return "Load a standard, PySpark, or optional SDK module."
    if "sparksession.builder" in text:
        return "Create or connect the Spark entry point; the deployment chooses the real master."
    if ".readstream" in text or ".writestream" in text:
        return "Define a streaming source or sink; starting a real query would run indefinitely until stopped."
    if ".read." in text or ".write." in text:
        return "Define an external read or write boundary; running it needs data and permissions."
    if ".explain(" in text:
        return "Inspect the logical or physical plan without manually collecting records."
    if ".collect(" in text:
        return "Bring rows to the driver; first prove that the result is small."
    if ".join(" in text:
        return "Combine distributed rows by key; inspect shuffle or broadcast behavior."
    if ".groupby(" in text or ".groupby(" in text:
        return "Aggregate distributed rows, commonly through a shuffle."
    if ".persist(" in text or ".cache(" in text:
        return "Retain partitions for reuse; later release the storage."
    if "spark.sql(" in text:
        return "Submit a SQL string through Spark's analyzer and catalog."
    if text.startswith("def "):
        return "Define application-owned logic with an explicit parameter contract."
    if "raise " in text:
        return "Fail explicitly when required configuration or validation is missing."
    if "print(" in text:
        return "Display a small local value or explain a result; avoid printing large data."
    return "Configure or transform local metadata; inspect values before running against production."


def walkthrough(item: Topic) -> None:
    print(f"\n=== Safe walkthrough: {item.title} ===")
    print("Display only. Replace placeholders and review credentials, cost, paths, and versions first.")
    print("\nExecution flow:")
    for index, step in enumerate(item.steps, 1):
        print(f"{index}. {step}")
    lines = item.example.splitlines()
    for index, line in enumerate(lines, 1):
        print(f"\n[{index}/{len(lines)}] {line}")
        print("Why: " + step_reason(line))
        try:
            choice = input("Enter=next  a=show remaining  b=back: ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            return
        if choice == "b":
            return
        if choice == "a":
            remaining = lines[index:]
            for remaining_index, remaining_line in enumerate(remaining, index + 1):
                print(f"\n[{remaining_index}/{len(lines)}] {remaining_line}")
                print("Why: " + step_reason(remaining_line))
            return


def show_topic(item: Topic) -> Any:
    while True:
        print_topic(item)
        try:
            selected = input("\nc. Copy code  |  w. Walkthrough  |  b. Back  |  0. Exit: ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            return EXIT
        if selected in {"", "b", "back"}:
            return BACK
        if selected == "0":
            return EXIT
        if selected == "c":
            copied, target = copy_code(item.example)
            print(f"Copied to {target}." if copied else target)
        elif selected == "w":
            walkthrough(item)
        else:
            print("Choose c, w, b, or 0.")


def show_group(group_id: str) -> Any:
    group = group_map()[group_id]
    while True:
        selected = menu(
            f"{group.title}: {group.summary}",
            [(item.title, item) for item in group.topics],
        )
        if selected in {BACK, EXIT}:
            return selected
        result = show_topic(selected)
        if result == EXIT:
            return EXIT


def list_catalog() -> None:
    print(f"PySpark Manual: {len(GROUPS)} groups / "
          f"{sum(len(group.topics) for group in GROUPS)} topics")
    for group in GROUPS:
        print(f"\n[{group.group_id}] {group.title} - {len(group.topics)} topics")
        print(f"  {group.summary}")
        for item in group.topics:
            print(f"  {item.topic_id:<28} {item.title}")


def run_interactive() -> int:
    while True:
        selected = menu(
            "PySpark Engineering Manual",
            [
                ("Latest Updates — official Spark and PySpark references", "latest"),
                *[
                    (f"{group.title} ({len(group.topics)}) - {group.summary}", group.group_id)
                    for group in GROUPS
                ],
            ],
            back=False,
        )
        if selected == EXIT:
            return 0
        if selected == "latest":
            print(format_latest_updates(check_latest_updates()))
            continue
        result = show_group(selected)
        if result == EXIT:
            return 0


def direct_run(
    *,
    group_id: str | None,
    topic_id: str | None,
    list_only: bool,
    copy: bool,
    safe_walkthrough: bool,
    latest: bool = False,
) -> int:
    if latest:
        print(format_latest_updates(check_latest_updates()))
        return 0
    if list_only:
        list_catalog()
        return 0
    if topic_id:
        item = topic_map().get(topic_id)
        if not item:
            print(f"Unknown topic: {topic_id}", file=sys.stderr)
            print("Use --list to see valid topic IDs.", file=sys.stderr)
            return 2
        if group_id:
            group = group_map().get(group_id)
            if not group:
                print(f"Unknown group: {group_id}", file=sys.stderr)
                return 2
            if item not in group.topics:
                print(f"Topic {topic_id} is not in group {group_id}.", file=sys.stderr)
                return 2
        if copy:
            copied, target = copy_code(item.example)
            print(f"Copied to {target}." if copied else target)
        elif safe_walkthrough:
            walkthrough(item)
        else:
            print_topic(item)
        return 0
    if group_id:
        if group_id not in group_map():
            print(f"Unknown group: {group_id}", file=sys.stderr)
            return 2
        return 0 if show_group(group_id) == BACK else 0
    return run_interactive()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--list", action="store_true", help="List all groups and topics.")
    parser.add_argument("--group", dest="group_id", help="Open a group or validate a topic group.")
    parser.add_argument("--topic", dest="topic_id", help="Show a stable topic ID.")
    parser.add_argument("--copy", action="store_true", help="Copy the selected topic snippet.")
    parser.add_argument("--walkthrough", action="store_true", help="Walk through a topic safely.")
    parser.add_argument("--latest", action="store_true", help="Check bounded official Spark documentation sources.")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    try:
        validate_catalog()
    except CatalogError as error:
        print(f"Catalog error: {error}", file=sys.stderr)
        return 2
    args = build_parser().parse_args(argv)
    if args.copy and not args.topic_id:
        print("--copy requires --topic.", file=sys.stderr)
        return 2
    if args.walkthrough and not args.topic_id:
        print("--walkthrough requires --topic.", file=sys.stderr)
        return 2
    if args.copy and args.walkthrough:
        print("Choose --copy or --walkthrough, not both.", file=sys.stderr)
        return 2
    return direct_run(
        group_id=args.group_id,
        topic_id=args.topic_id,
        list_only=args.list,
        copy=args.copy,
        safe_walkthrough=args.walkthrough,
        latest=args.latest,
    )


if __name__ == "__main__":
    raise SystemExit(main())
