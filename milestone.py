#!/usr/bin/env python3
import argparse
import json
import os
from datetime import datetime, timedelta

DATA_FILE = "milestones.json"


def load_data():
    if not os.path.exists(DATA_FILE):
        return {"milestones": [], "next_id": 1}
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def validate_date(date_str):
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def add_milestone(title, due_date, project):
    if not validate_date(due_date):
        print(f"错误: 日期 '{due_date}' 不合法，请使用 YYYY-MM-DD 格式且日期必须有效")
        return
    data = load_data()
    milestone = {
        "id": data["next_id"],
        "title": title,
        "due_date": due_date,
        "project": project,
        "status": "pending",
        "created_at": datetime.now().strftime("%Y-%m-%d")
    }
    data["milestones"].append(milestone)
    data["next_id"] += 1
    save_data(data)
    print(f"已添加里程碑: [{milestone['id']}] {title}")
    print(f"  项目: {project}")
    print(f"  到期: {due_date}")


def list_milestones(project=None):
    data = load_data()
    milestones = data["milestones"]
    
    if project:
        milestones = [m for m in milestones if m["project"] == project]
        print(f"项目 '{project}' 的里程碑列表:")
    else:
        print("所有里程碑列表:")
    
    if not milestones:
        print("  (暂无里程碑)")
        return
    
    for m in sorted(milestones, key=lambda x: x["due_date"]):
        status_icon = "✓" if m["status"] == "done" else "○"
        print(f"  [{m['id']}] {status_icon} {m['title']}")
        print(f"      到期: {m['due_date']} | 项目: {m['project']}")


def mark_done(milestone_id):
    data = load_data()
    for m in data["milestones"]:
        if m["id"] == milestone_id:
            m["status"] = "done"
            save_data(data)
            print(f"已标记里程碑 [{m['id']}] 完成: {m['title']}")
            return
    print(f"错误: 找不到 ID 为 {milestone_id} 的里程碑")


def show_upcoming(days=14):
    data = load_data()
    today = datetime.now().date()
    end_date = today + timedelta(days=days)
    
    upcoming = []
    for m in data["milestones"]:
        if m["status"] != "done":
            due = datetime.strptime(m["due_date"], "%Y-%m-%d").date()
            if today <= due <= end_date:
                upcoming.append((due, m))
    
    upcoming.sort(key=lambda x: x[0])
    
    print(f"未来 {days} 天内到期的里程碑:")
    if not upcoming:
        print("  (暂无即将到期的里程碑)")
        return
    
    for due, m in upcoming:
        days_left = (due - today).days
        if days_left == 0:
            days_str = "今天到期"
        elif days_left == 1:
            days_str = "明天到期"
        else:
            days_str = f"{days_left} 天后到期"
        print(f"  [{m['id']}] ○ {m['title']}")
        print(f"      {m['due_date']} ({days_str}) | 项目: {m['project']}")


def main():
    parser = argparse.ArgumentParser(description="项目里程碑管理工具")
    subparsers = parser.add_subparsers(dest="command", required=True)
    
    add_parser = subparsers.add_parser("add", help="添加里程碑")
    add_parser.add_argument("title", help="里程碑标题")
    add_parser.add_argument("--due", required=True, help="到期日期 (YYYY-MM-DD)")
    add_parser.add_argument("--project", required=True, help="项目名称")
    
    list_parser = subparsers.add_parser("list", help="列出里程碑")
    list_parser.add_argument("--project", help="项目名称")
    
    done_parser = subparsers.add_parser("done", help="标记完成")
    done_parser.add_argument("id", type=int, help="里程碑 ID")
    
    upcoming_parser = subparsers.add_parser("upcoming", help="显示即将到期的里程碑")
    
    args = parser.parse_args()
    
    if args.command == "add":
        add_milestone(args.title, args.due, args.project)
    elif args.command == "list":
        list_milestones(args.project)
    elif args.command == "done":
        mark_done(args.id)
    elif args.command == "upcoming":
        show_upcoming()


if __name__ == "__main__":
    main()
