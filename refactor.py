import re
import os

with open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

css_match = re.search(r'<style>(.*?)</style>', content, re.DOTALL)
if css_match:
    with open('styles.css', 'w', encoding='utf-8') as f:
        f.write(css_match.group(1).strip())

js_match = re.search(r'<script>(.*?)</script>', content, re.DOTALL)
if js_match:
    with open('temp_all.js', 'w', encoding='utf-8') as f:
        f.write(js_match.group(1).strip())

new_html = re.sub(r'<style>.*?</style>', '<link rel="stylesheet" href="styles.css">', content, flags=re.DOTALL)
new_html = re.sub(r'<script>.*?</script>', '<script src="settings.js"></script>\n    <script src="app.js"></script>', new_html, flags=re.DOTALL)

with open('index.html', 'w', encoding='utf-8') as f:
    f.write(new_html)
