import argparse
import json
from pathlib import Path


def load_tasks(path):
    path = Path(path)
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8"))


def save_tasks(path, tasks):
    Path(path).write_text(json.dumps(tasks, indent=2) + "\n", encoding="utf-8")


def add_task(path, title):
    title = title.strip()
    if not title:
        raise ValueError("Task title cannot be empty")
    tasks = load_tasks(path)
    task = {
        "id": max((task["id"] for task in tasks), default=0) + 1,
        "title": title,
        "done": False,
    }
    tasks.append(task)
    save_tasks(path, tasks)
    return task


def complete_task(path, task_id):
    tasks = load_tasks(path)
    for task in tasks:
        if task["id"] == task_id:
            task["done"] = True
            save_tasks(path, tasks)
            return task
    raise ValueError(f"Task {task_id} not found")


def main(argv=None):
    parser = argparse.ArgumentParser(description="A small local task tracker")
    parser.add_argument("--file", type=Path, default=Path("tasks.json"))
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("add").add_argument("title")
    commands.add_parser("list")
    commands.add_parser("done").add_argument("id", type=int)
    args = parser.parse_args(argv)
    try:
        if args.command == "add":
            task = add_task(args.file, args.title)
            print(f"Added task {task['id']}")
        elif args.command == "done":
            task = complete_task(args.file, args.id)
            print(f"Completed task {task['id']}")
        else:
            for task in load_tasks(args.file):
                mark = "x" if task["done"] else " "
                print(f"[{mark}] {task['id']}: {task['title']}")
    except (OSError, ValueError) as error:
        parser.exit(1, f"Error: {error}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
