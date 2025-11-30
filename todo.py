11.30 13:38
#!/usr/bin/env python3
"""
todo.py - Simple Personal To-Do List CLI app
Stores tasks in tasks.json in the same folder.
"""

import json
import os
import tempfile
from dataclasses import dataclass, asdict, field
from datetime import datetime
from typing import List, Optional

TASKS_FILE = "tasks.json"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"


def safe_write_json(path: str, data):
    dirpath = os.path.dirname(os.path.abspath(path)) or "."
    fd, tmpname = tempfile.mkstemp(dir=dirpath)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        os.replace(tmpname, path)
    finally:
        if os.path.exists(tmpname):
            try:
                os.remove(tmpname)
            except Exception:
                pass


@dataclass
class Task:
    id: int
    title: str
    description: str = ""
    category: str = "General"
    completed: bool = False
    created_at: str = field(default_factory=lambda: datetime.now().strftime(DATE_FORMAT))
    completed_at: Optional[str] = None

    def mark_completed(self):
        self.completed = True
        self.completed_at = datetime.now().strftime(DATE_FORMAT)

    def mark_uncompleted(self):
        self.completed = False
        self.completed_at = None


def load_tasks() -> List[Task]:
    try:
        with open(TASKS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return [Task(**item) for item in data]
    except FileNotFoundError:
        return []
    except json.JSONDecodeError:
        print("Warning: tasks.json is corrupted. Starting with an empty list.")
        return []


def save_tasks(tasks: List[Task]):
    safe_write_json(TASKS_FILE, [asdict(t) for t in tasks])


def next_id(tasks: List[Task]) -> int:
    if not tasks:
        return 1
    return max(t.id for t in tasks) + 1


def add_task(tasks: List[Task]):
    title = input("Title: ").strip()
    if not title:
        print("Task must have a title. Cancelled.")
        return
    description = input("Description (optional): ").strip()
    category = input("Category (Work/Personal/Urgent/General): ").strip() or "General"
    t = Task(id=next_id(tasks), title=title, description=description, category=category)
    tasks.append(t)
    save_tasks(tasks)
    print(f"Added task #{t.id} — {t.title}")


def list_tasks(tasks: List[Task], show_all=True, category_filter: Optional[str] = None):
    filtered = tasks
    if not show_all:
        filtered = [t for t in filtered if not t.completed]
    if category_filter:
        filtered = [t for t in filtered if t.category.lower() == category_filter.lower()]

    if not filtered:
        print("No tasks found.")
        return

    filtered.sort(key=lambda x: (x.completed, x.created_at))
    print(f"\n{'ID':>3}  {'Done':4}  {'Category':10}  {'Title'}")
    print("-" * 60)
    for t in filtered:
        status = "✓" if t.completed else " "
        title = t.title if len(t.title) <= 40 else t.title[:37] + "..."
        print(f"{t.id:>3}  [{status}]   {t.category:10}  {title}")
    print("")


def show_task_detail(tasks: List[Task], tid: int):
    t = next((x for x in tasks if x.id == tid), None)
    if not t:
        print(f"No task with id {tid}.")
        return
    print("\n" + ("-" * 40))
    print(f"ID: {t.id}")
    print(f"Title: {t.title}")
    print(f"Description: {t.description or '<none>'}")
    print(f"Category: {t.category}")
    print(f"Completed: {t.completed}")
    print(f"Created at: {t.created_at}")
    if t.completed_at:
        print(f"Completed at: {t.completed_at}")
    print("-" * 40 + "\n")


def find_task(tasks: List[Task], prompt="Enter task ID: ") -> Optional[Task]:
    try:
        tid = int(input(prompt).strip())
    except ValueError:
        print("Invalid ID.")
        return None
    t = next((x for x in tasks if x.id == tid), None)
    if not t:
        print("No task found with that ID.")
    return t


def mark_task_completed(tasks: List[Task]):
    t = find_task(tasks, "Enter ID to mark complete/uncomplete: ")
    if not t:
        return
    if t.completed:
        confirm = input("Task already completed. Mark as uncompleted? (y/N): ").strip().lower()
        if confirm == "y":
            t.mark_uncompleted()
            save_tasks(tasks)
            print(f"Task #{t.id} marked uncompleted.")
        else:
            print("No changes made.")
    else:
        t.mark_completed()
        save_tasks(tasks)
        print(f"Task #{t.id} marked completed.")


def delete_task(tasks: List[Task]):
    t = find_task(tasks, "Enter ID to delete: ")
    if not t:
        return
    confirm = input(f"Delete task #{t.id} '{t.title}'? (y/N): ").strip().lower()
    if confirm == "y":
        tasks.remove(t)
        save_tasks(tasks)
        print("Deleted.")
    else:
        print("Cancelled.")


def edit_task(tasks: List[Task]):
    t = find_task(tasks, "Enter ID to edit: ")
    if not t:
        return
    print("Leave input blank to keep current value.")
    new_title = input(f"Title [{t.title}]: ").strip()
    if new_title:
        t.title = new_title
    new_desc = input(f"Description [{t.description}]: ").strip()
    if new_desc:
        t.description = new_desc
    new_cat = input(f"Category [{t.category}]: ").strip()
    if new_cat:
        t.category = new_cat
    save_tasks(tasks)
    print("Updated.")


def search_tasks(tasks: List[Task]):
    q = input("Search term (title/description): ").strip().lower()
    if not q:
        print("Empty query.")
        return
    results = [t for t in tasks if q in t.title.lower() or q in t.description.lower()]
    if not results:
        print("No matches.")
        return
    for t in results:
        show_task_detail([t], t.id)


def show_menu():
    print("""
1) Add task
2) View tasks
3) View pending tasks
4) View tasks by category
5) Show task details
6) Mark task completed/uncompleted
7) Edit task
8) Delete task
9) Search tasks
0) Exit
""")


def main():
    tasks = load_tasks()
    while True:
        show_menu()
        choice = input("Choose an option: ").strip()
        if choice == "1":
            add_task(tasks)
        elif choice == "2":
            list_tasks(tasks, show_all=True)
        elif choice == "3":
            list_tasks(tasks, show_all=False)
        elif choice == "4":
            cat = input("Category to filter by: ").strip()
            list_tasks(tasks, show_all=True, category_filter=cat)
        elif choice == "5":
            try:
                tid = int(input("Task ID to show: ").strip())
                show_task_detail(tasks, tid)
            except ValueError:
                print("Invalid ID.")
        elif choice == "6":
            mark_task_completed(tasks)
        elif choice == "7":
            edit_task(tasks)
        elif choice == "8":
            delete_task(tasks)
        elif choice == "9":
            search_tasks(tasks)
        elif choice == "0":
            save_tasks(tasks)
            print("Saved. Bye!")
            break
        else:
            print("Unknown option. Try again.")


if __name__ == "__main__":
    main()
