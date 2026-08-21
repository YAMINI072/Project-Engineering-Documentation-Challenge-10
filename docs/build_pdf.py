from pathlib import Path
import markdown
from weasyprint import HTML, CSS

root = Path(__file__).resolve().parent
source = root / 'expenseapp-technical-documentation.md'
out = root / 'expenseapp-technical-documentation.pdf'
text = source.read_text(encoding='utf-8')
body = markdown.markdown(text, extensions=['tables', 'fenced_code', 'sane_lists'])
html = f'''<!doctype html>
<html><head><meta charset="utf-8"><title>ExpenseApp Technical Documentation</title></head>
<body>{body}</body></html>'''
css = CSS(string='''
@page { size: A4; margin: 18mm 16mm 18mm 16mm; @bottom-right { content: "Page " counter(page); font-size: 8pt; color: #6b7280; } }
body { font-family: Arial, Helvetica, sans-serif; color: #172033; font-size: 9.2pt; line-height: 1.38; }
h1 { color: #0f3d56; font-size: 22pt; margin: 0 0 12pt; border-bottom: 3px solid #2d8c9f; padding-bottom: 6pt; }
h2 { color: #0f3d56; font-size: 15pt; margin: 20pt 0 7pt; page-break-after: avoid; }
h3 { color: #1e6675; font-size: 11.5pt; margin: 14pt 0 5pt; page-break-after: avoid; }
p { margin: 5pt 0 8pt; }
pre { background: #f3f6f8; border-left: 3px solid #2d8c9f; padding: 8pt; font-family: DejaVu Sans Mono, monospace; font-size: 7.6pt; white-space: pre-wrap; }
code { font-family: DejaVu Sans Mono, monospace; font-size: 8pt; color: #0f3d56; }
table { width: 100%; border-collapse: collapse; margin: 8pt 0 12pt; font-size: 8pt; page-break-inside: avoid; }
th { background: #0f3d56; color: white; text-align: left; padding: 5pt; }
td { border: 0.5pt solid #b9c7cf; padding: 4pt; vertical-align: top; }
tr:nth-child(even) td { background: #f7fafb; }
blockquote { margin: 9pt 0; padding: 7pt 10pt; background: #eef7f8; border-left: 4px solid #2d8c9f; }
ul, ol { margin-top: 3pt; margin-bottom: 8pt; }
li { margin: 2pt 0; }
a { color: #0f667d; }
hr { border: 0; border-top: 1px solid #ccd8dd; margin: 16pt 0; }
''')
HTML(string=html, base_url=str(root)).write_pdf(str(out), stylesheets=[css])
print(out)
