#!/usr/bin/env python3
"""Download YOLOv3 model files"""

import os
import urllib.request
import ssl
import sys

# Bypass SSL verification
ssl._create_default_https_context = ssl._create_unverified_context

URLS = {
    'yolov3.weights': 'https://pjreddie.com/media/files/yolov3.weights',
    'yolov3.cfg': 'https://raw.githubusercontent.com/pjreddie/darknet/master/cfg/yolov3.cfg',
    'coco.names': 'https://raw.githubusercontent.com/pjreddie/darknet/master/data/coco.names'
}

MODEL_DIR = os.path.join(os.path.dirname(__file__), '..', 'models')
os.makedirs(MODEL_DIR, exist_ok=True)

def download_file(url, filepath, filename):
    """Download file with progress indicator"""
    if os.path.exists(filepath):
        size_mb = os.path.getsize(filepath) / 1024 / 1024
        print(f"✓ {filename} already exists ({size_mb:.1f}MB)")
        return True
    
    try:
        print(f"\n📥 Downloading {filename}...")
        print(f"   Source: {url}")
        
        def download_progress(block_num, block_size, total_size):
            downloaded = block_num * block_size
            if total_size > 0:
                percent = min(downloaded * 100 / total_size, 100)
                mb_downloaded = downloaded / 1024 / 1024
                mb_total = total_size / 1024 / 1024
                sys.stdout.write(f"\r   Progress: {percent:.1f}% ({mb_downloaded:.1f}MB / {mb_total:.1f}MB)")
                sys.stdout.flush()
        
        urllib.request.urlretrieve(url, filepath, download_progress)
        print(f"\n✓ {filename} downloaded successfully!")
        return True
        
    except Exception as e:
        print(f"\n✗ Error downloading {filename}: {e}")
        if os.path.exists(filepath):
            os.remove(filepath)
        return False

def main():
    print("\n" + "="*60)
    print("YOLOv3 Model Files Downloader")
    print("="*60)
    
    success = True
    for filename, url in URLS.items():
        filepath = os.path.join(MODEL_DIR, filename)
        if not download_file(url, filepath, filename):
            success = False
    
    print("\n" + "="*60)
    if success:
        print("✓ All model files ready!")
        print(f"Location: {MODEL_DIR}")
        print("="*60)
        return 0
    else:
        print("✗ Some files failed to download.")
        print("="*60)
        return 1

if __name__ == '__main__':
    sys.exit(main())
