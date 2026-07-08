import os
import emoji

def strip_emojis(text):
  return emoji.replace_emoji(text, replace='')

for root, dirs, files in os.walk('.'):
  if any(d in root for d in ['.git', '__pycache__', 'venv', 'env']):
    continue
  for file in files:
    if file.endswith(('.py', '.html', '.md')):
      path = os.path.join(root, file)
      with open(path, 'r', encoding='utf-8') as f:
        content = f.read()
      
      cleaned = strip_emojis(content)
      # manually strip variation selectors and some common symbols that might not be in emoji dict purely
      cleaned = cleaned.replace('\ufe0f', '')
      cleaned = cleaned.replace('\u26a0', '') # WARNING sign
      
      # fixup double spaces
      cleaned = cleaned.replace(' ', ' ')
      
      # Actually, fixing double spaces could mess up python indentation if not careful.
      # But the previous script already did it. Let's just be careful not to strip indentation. 
      # The replace emoji is good enough.
      if content != cleaned:
        with open(path, 'w', encoding='utf-8') as f:
          f.write(cleaned)
        print(f"Cleaned {path}")

print("Emoji clean up complete.")
