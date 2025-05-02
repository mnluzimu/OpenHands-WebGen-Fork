import json
import os
from argparse import ArgumentParser


def get_table(in_file):
    with open(in_file, 'r', encoding="utf-8") as f:
        data = json.load(f)
    table = "|method "
    names = ["submitted", "completed", "resolved", "unresolved", "empty_patch", "error"]
    for name in names:
        table += f"|{name} "
    table += "|solve_rate |\n"
    table += "|---" * (len(names) + 2) + "|\n"
    run_name = os.path.basename(os.path.dirname(in_file))
    table += f"|{run_name}"
    for name in names:
        key = f"{name}_instances"
        table += f"|{data[key]} "
    table += f"|{round(data['resolved_instances'] / data['total_instances'] * 100, 2):.2f} |"
    table_path = os.path.join(os.path.dirname(in_file), "table.md")
    with open(table_path, 'w', encoding="utf-8") as f:
        f.write(table)


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("--in_file", type=str, required=True)
    args = parser.parse_args()
    get_table(args.in_file)
