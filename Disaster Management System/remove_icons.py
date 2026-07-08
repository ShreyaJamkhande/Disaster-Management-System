import os
import re

# We will remove characters outside the basic ascii + latin ranges typically used
# Specifically emojis like , , , , , , , , , , , , , , , , , , 
# And emoji-like symbols.
patterns = [
 r'[\U00010000-\U0010ffff]', # SMP emojis
 r'[\u2600-\u27bf]',   # Misc symbols
 r'[\u2300-\u23ff]',   # Tech symbols
 r'[\u25a0-\u25ff]',   # Geometric shapes
 r'\u2139\uFE0F?',   # Info
 r'\u2B50'     # Star
]
regex = re.compile('|'.join(patterns))

def clean_file(path):
 with open(path, 'r', encoding='utf-8') as f:
  content = f.read()
 
 cleaned = regex.sub('', content)
 # Also strip out double spaces that might be left behind after emoji removal
 # but not inside indentation (which is mostly spaces at start of lines)
 # So just basic string fixups for known removed icons
 cleaned = cleaned.replace(' ', ' ')
 
 # We shouldn't mess up python indents, so let's be careful about double space replacements:
 # Actually, instead of regex string replacement on spaces, let's just let the single space remain.
 # We will just write the exact cleaned string.
 
 if content != cleaned:
  with open(path, 'w', encoding='utf-8') as f:
   f.write(cleaned)
  print(f"Cleaned {path}")

for root, dirs, files in os.walk('.'):
 # Skip virtual environments, pycache, git, etc.
 if any(d in root for d in ['.git', '__pycache__', 'venv', 'env']):
  continue
 for file in files:
  if file.endswith('.py') or file.endswith('.html') or file.endswith('.md'):
   clean_file(os.path.join(root, file))

print("Emoji cleanup complete.")
