
from pathlib import Path


html_data = Path('index.html').read_text(encoding='utf-8')
print(html_data)