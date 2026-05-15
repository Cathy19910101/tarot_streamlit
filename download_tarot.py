import json
import os
import urllib.request
import time

base_dir = r'C:\Users\86159\Desktop\PythonProject\Life\tarot_images'
os.makedirs(base_dir, exist_ok=True)

with open(r'C:\Users\86159\Desktop\PythonProject\Life\tarot_photos.json', 'r', encoding='utf-8') as f:
    photos = json.load(f)

print(f'Total photos to download: {len(photos)}')

for i, photo in enumerate(photos):
    title = photo['title']
    img_url = photo['img_l']  # use large version

    # Sanitize filename for Windows
    safe_title = title.replace('/', '_').replace('\\', '_').replace(':', '_') \
        .replace('*', '_').replace('?', '_').replace('"', '_') \
        .replace('<', '_').replace('>', '_').replace('|', '_')

    # Get extension from URL
    ext = '.jpg'
    if '.webp' in img_url:
        ext = '.webp'
    elif '.png' in img_url:
        ext = '.png'

    filename = f'{safe_title}{ext}'
    filepath = os.path.join(base_dir, filename)

    if os.path.exists(filepath):
        print(f'  [{i+1}/79] SKIP (exists): {filename}')
        continue

    try:
        req = urllib.request.Request(img_url, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Referer': 'https://www.douban.com/photos/album/1635298144/',
        })
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = resp.read()
        with open(filepath, 'wb') as f:
            f.write(data)
        print(f'  [{i+1}/79] OK: {filename} ({len(data)} bytes)')
    except Exception as e:
        print(f'  [{i+1}/79] FAIL: {filename} - {e}')

    time.sleep(0.3)

print(f'\nDone. Files saved in: {base_dir}')
total = len(os.listdir(base_dir))
print(f'Files in directory: {total}')
