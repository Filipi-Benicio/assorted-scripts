#!/usr/bin/env python3
import os
import sys
import argparse

LIST_FILE = "list_input.txt"

def welcome():
    print("👋 Welcome to the Lazy HTML List Injector!")

def create_temp_list_file():
    with open(LIST_FILE, "w") as f:
        f.write("# Enter your list items below, one per line.\n")
    os.system(f"${{EDITOR:-nano}} {LIST_FILE}")

def read_list_items():
    with open(LIST_FILE, "r") as f:
        lines = f.readlines()
    return [line.strip() for line in lines if line.strip() and not line.startswith("#")]

def generate_html_list(tag, items, base_indent=""):
    inner_indent = base_indent + "  "
    html = f"{base_indent}<{tag}>\n"
    for item in items:
        html += f"{inner_indent}<li>{item}</li>\n"
    html += f"{base_indent}</{tag}>"
    return html

def inject_into_html(html_path, html_list, placeholder):
    with open(html_path, "r", encoding="utf-8") as f:
        lines = f.readlines()

    for i, line in enumerate(lines):
        if placeholder in line:
            base_indent = line[:line.index(placeholder)]
            lines[i] = line.replace(placeholder, html_list)
            with open(html_path, "w", encoding="utf-8") as f:
                f.writelines(lines)
            return True
    return False

def main():
    parser = argparse.ArgumentParser(description="Inject a list into an HTML file using a placeholder.")
    parser.add_argument("html_path", help="Path to your HTML file")
    parser.add_argument("-p", "--placeholder", default="<!-- INSERT_LIST_HERE -->", help="Placeholder text in HTML")
    parser.add_argument("-o", "--ordered", action="store_true", help="Use ordered list <ol> instead of unordered <ul>")

    args = parser.parse_args()

    welcome()
    if not os.path.exists(args.html_path):
        print("❌ HTML file not found. Exiting.")
        return

    create_temp_list_file()
    list_items = read_list_items()
    if not list_items:
        print("⚠️ No valid list items found. Exiting.")
        return

    tag = "ol" if args.ordered else "ul"

    # Attempt injection
    injected = inject_into_html(args.html_path, generate_html_list(tag, list_items), args.placeholder)

    if not injected:
        print(f"⚠️ Placeholder '{args.placeholder}' not found in HTML file.")
        retry = input("🔁 Would you like to insert it and retry? (Y/N): ").strip().lower()
        if retry == "y":
            input(f"✍️ Please insert the placeholder '{args.placeholder}' into your HTML file and press Enter when ready...")
            injected = inject_into_html(args.html_path, generate_html_list(tag, list_items), args.placeholder)
            if injected:
                print("✅ List successfully injected on retry.")
            else:
                print("❌ Still couldn't find the placeholder. Exiting.")
        else:
            print("❌ Exiting without injecting.")
    else:
        print("✅ List successfully injected into HTML.")

    # Clean up temp file
    try:
        os.remove(LIST_FILE)
    except Exception as e:
        print(f"⚠️ Could not delete temp file: {e}")

if __name__ == "__main__":
    main()
