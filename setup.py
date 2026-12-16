import os
import urllib.request
import zipfile
import shutil
import platform
import logging
import sys
import ssl

# Fix for Windows Python SSL Certificate errors
try:
    _create_unverified_https_context = ssl._create_unverified_context
except AttributeError:
    pass
else:
    ssl._create_default_https_context = _create_unverified_https_context

logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s')

MEDIAMTX_WIN_URL = "https://github.com/bluenviron/mediamtx/releases/download/v1.6.0/mediamtx_v1.6.0_windows_amd64.zip"
FFMPEG_WIN_URL = "https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl.zip"

def progress_hook(count, block_size, total_size):
    if total_size > 0:
        percent = int(count * block_size * 100 / total_size)
        percent = min(percent, 100)
        sys.stdout.write(f"\r[INFO] Downloading... {percent}%")
        sys.stdout.flush()

def download_and_extract(url, extract_to, binary_name, zip_internal_path=""):
    if os.path.exists(binary_name):
        logging.info(f"{binary_name} already exists. Skipping download.")
        return

    zip_path = "temp.zip"
    logging.info(f"Downloading {url}...")
    try:
        urllib.request.urlretrieve(url, zip_path, reporthook=progress_hook)
        print() # New line after progress bar finishes
        logging.info("Download complete. Extracting...")
        
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            if zip_internal_path:
                # Extract specific file
                for file_info in zip_ref.infolist():
                    if file_info.filename.endswith(zip_internal_path):
                        file_info.filename = os.path.basename(file_info.filename)
                        zip_ref.extract(file_info, extract_to)
                        break
            else:
                # Extract all
                zip_ref.extractall(extract_to)
                
        logging.info(f"Successfully extracted {binary_name}.")
    except Exception as e:
        logging.error(f"Failed to download or extract: {e}")
    finally:
        if os.path.exists(zip_path):
            os.remove(zip_path)

def main():
    if platform.system() != "Windows":
        logging.error("This automated setup script currently only supports Windows.")
        logging.error("For Linux, please install ffmpeg via your package manager and download MediaMTX manually.")
        return

    logging.info("Setting up dependencies for Windows...")
    
    # Download MediaMTX
    download_and_extract(MEDIAMTX_WIN_URL, ".", "mediamtx.exe")
    
    # Download FFmpeg (extract just ffmpeg.exe)
    download_and_extract(FFMPEG_WIN_URL, ".", "ffmpeg.exe", zip_internal_path="bin/ffmpeg.exe")
    
    logging.info("Setup complete! You can now run agent.py")

if __name__ == "__main__":
    main()
