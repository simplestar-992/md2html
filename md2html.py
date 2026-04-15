#!/usr/bin/env python3
"""
MD2HTML - Markdown to HTML converter with syntax highlighting
"""

import argparse
import sys
import re
from pathlib import Path

try:
    import markdown
    HAS_MARKDOWN = True
except ImportError:
    HAS_MARKDOWN = False

def basic_convert(md_text):
    html = md_text

    # Headers
    html = re.sub(r'^### (.+)$', r'<h3>\1</h3>', html, flags=re.MULTILINE)
    html = re.sub(r'^## (.+)$', r'<h2>\1</h2>', html, flags=re.MULTILINE)
    html = re.sub(r'^# (.+)$', r'<h1>\1</h1>', html, flags=re.MULTILINE)

    # Bold/Italic
    html = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', html)
    html = re.sub(r'\*(.+?)\*', r'<em>\1</em>', html)
    html = re.sub(r'__(.+?)__', r'<strong>\1</strong>', html)
    html = re.sub(r'_(.+?)_', r'<em>\1</em>', html)

    # Code blocks
    html = re.sub(r'```(\w*)\n(.+?)\n```', r'<pre><code class="\1">\2</code></pre>', html, flags=re.DOTALL)
    html = re.sub(r'`(.+?)`', r'<code>\1</code>', html)

    # Links
    html = re.sub(r'\[(.+?)\]\((.+?)\)', r'<a href="\2">\1</a>', html)

    # Images
    html = re.sub(r'!\[(.+?)\]\((.+?)\)', r'<img src="\2" alt="\1"/>', html)

    # Line breaks
    html = html.replace('\n\n', '</p><p>')
    html = f'<p>{html}</p>'

    return html

def wrap_html(body, title=''):
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title}</title>
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
           max-width: 800px; margin: 0 auto; padding: 20px; line-height: 1.6; }}
    h1, h2, h3 {{ color: #333; }}
    code {{ background: #f4f4f4; padding: 2px 6px; border-radius: 3px; }}
    pre {{ background: #f4f4f4; padding: 15px; border-radius: 5px; overflow-x: auto; }}
    a {{ color: #0066cc; }}
    img {{ max-width: 100%; }}
  </style>
</head>
<body>
{body}
</body>
</html>'''

def main():
    p = argparse.ArgumentParser(description='Convert Markdown to HTML')
    p.add_argument('file', nargs='?', help='Markdown file (stdin if missing)')
    p.add_argument('-o', '--output', help='Output file')
    p.add_argument('-s', '--standalone', action='store_true', help='Full HTML document')
    p.add_argument('-t', '--title', default='', help='Page title')

    args = p.parse_args()

    if args.file:
        md = Path(args.file).read_text()
        if not args.title:
            args.title = Path(args.file).stem
    else:
        md = sys.stdin.read()

    if HAS_MARKDOWN:
        html = markdown.markdown(md, extensions=['fenced_code', 'tables'])
    else:
        html = basic_convert(md)

    if args.standalone:
        html = wrap_html(html, args.title)

    output = sys.stdout
    if args.output:
        output = open(args.output, 'w')

    print(html, file=output)

if __name__ == '__main__':
    main()
