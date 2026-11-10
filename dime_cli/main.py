import argparse
import sys

from dime_cli.jobs.news.main import run as run_news
from dime_cli.jobs.focus.focus import run as run_focus
from dime_cli.jobs.todo.todo import run as run_todo
from dime_cli.jobs.git_info.git_info import run as run_git
from dime_cli.tui import run_textual_app

ASCII_LOGO = r"""
██████╗ ██╗███╗   ███╗███████╗
██╔══██╗██║████╗ ████║██╔════╝
██║  ██║██║██╔████╔██║█████╗
██║  ██║██║██║╚██╔╝██║██╔══╝
██████╔╝██║██║ ╚═╝ ██║███████╗
╚═════╝ ╚═╝╚═╝     ╚═╝╚══════╝
"""

CLI_EXAMPLES = """Examples:
  dime
    Open the full-screen Textual app.

  dime todo add Buy groceries
  dime todo list
  dime todo complete 1

  dime focus start
  dime focus stop

    dime news tech
    dime news world

    dime git
    dime git status
"""


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="dime",
        description="Personal terminal dashboard for todos, focus tracking, and news.",
        epilog=CLI_EXAMPLES,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    news_parser = subparsers.add_parser(
        "news",
        help="Show current headlines",
        description="Fetch the latest headlines from the selected news source.",
        epilog="Examples:\n  dime news tech\n  dime news world",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    news_parser.add_argument(
        "category",
        choices=["tech", "world"],
        help="News category to display",
    )
    
    focus_parser = subparsers.add_parser(
        "focus",
        help="Control the focus and break timers",
        description="Start, stop, or reset the focus workflow timers.",
        epilog="Examples:\n  dime focus start\n  dime focus stop\n  dime focus reset",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    focus_parser.add_argument(
        "mode",
        choices=["start", "stop", "reset"],
        help="Timer action to run",
    )
    
    todo_parser = subparsers.add_parser(
        "todo",
        help="Manage the todo list",
        description="Add, view, complete, or reset todo items.",
        epilog="Examples:\n  dime todo add Buy groceries\n  dime todo list\n  dime todo complete 1\n  dime todo reset",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    todo_parser.add_argument(
        "param",
        choices=["add", "list", "complete", "reset"],
        help="Todo action to run",
    )
    todo_parser.add_argument(
        "task",
        nargs="*",
        help="Task text for 'add' or task number for 'complete'",
    )

    subparsers.add_parser(
        "app",
        help="Open the full-screen terminal app",
        description="Launch the Textual app with dashboard panels and a command bar.",
        epilog="Example:\n  dime app",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    git_parser = subparsers.add_parser(
        "git",
        help="Show Git repository information",
        description="Inspect the current folder's Git repository status and history.",
        epilog="Examples:\n  dime git\n  dime git status\n  dime git log\n  dime git branch\n  dime git branches\n  dime git prs",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    git_parser.add_argument(
        "action",
        nargs="?",
        default=None,
        choices=["status", "log", "branch", "branches", "prs"],
        help="Git action to run",
    )

    return parser


def main(argv: list[str] | None = None):
    args_list = sys.argv[1:] if argv is None else argv

    if not args_list:
        run_textual_app()
        return

    parser = build_parser()
    args = parser.parse_args(args_list)

    commands = {
        "news": lambda: run_news(args.category),
        "focus": lambda: run_focus(args.mode),
        "todo": lambda: run_todo(args.param, " ".join(args.task) if args.task else None),
        "app": run_textual_app,
        "git": lambda: run_git(args.action or "analyse"),
    }

    commands[args.command]()



if __name__ == "__main__":
    main()