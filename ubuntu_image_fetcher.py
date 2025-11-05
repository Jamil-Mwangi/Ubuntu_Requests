#!/usr/bin/env python3
"""
Ubuntu Image Fetcher
A tool for mindfully collecting images from the web

Ubuntu Philosophy: "A person is a person through other persons."
This program connects us to the work of others across the web.
"""

import requests
import os
import hashlib
from urllib.parse import urlparse
from pathlib import Path
import mimetypes

class UbuntuImageFetcher:
    def __init__(self):
        self.download_dir = "Fetched_Images"
        self.downloaded_hashes = set()
        self.load_existing_hashes()
    
    def load_existing_hashes(self):
        """Load hashes of already downloaded images to prevent duplicates"""
        if os.path.exists(self.download_dir):
            for file in os.listdir(self.download_dir):
                filepath = os.path.join(self.download_dir, file)
                if os.path.isfile(filepath):
                    try:
                        with open(filepath, 'rb') as f:
                            file_hash = hashlib.md5(f.read()).hexdigest()
                            self.downloaded_hashes.add(file_hash)
                    except:
                        continue
    
    def calculate_content_hash(self, content):
        """Calculate MD5 hash of content to check for duplicates"""
        return hashlib.md5(content).hexdigest()
    
    def is_duplicate_image(self, content):
        """Check if image content is already downloaded"""
        content_hash = self.calculate_content_hash(content)
        return content_hash in self.downloaded_hashes
    
    def validate_http_headers(self, response):
        """
        Implement security precautions by validating HTTP headers
        """
        headers = response.headers
        
        # Check Content-Type to ensure it's an image
        content_type = headers.get('content-type', '').lower()
        valid_image_types = [
            'image/jpeg', 'image/jpg', 'image/png', 
            'image/gif', 'image/webp', 'image/bmp', 
            'image/svg+xml'
        ]
        
        if not any(img_type in content_type for img_type in valid_image_types):
            return False, f"Invalid content type: {content_type}"
        
        # Check Content-Length to prevent huge downloads
        content_length = headers.get('content-length')
        if content_length:
            size_mb = int(content_length) / (1024 * 1024)
            if size_mb > 50:  # 50MB limit
                return False, f"File too large: {size_mb:.1f}MB"
        
        return True, "Headers validated"
    
    def sanitize_filename(self, filename):
        """Sanitize filename to prevent path traversal attacks"""
        filename = os.path.basename(filename)
        dangerous_chars = ['/', '\\', ':', '*', '?', '"', '<', '>', '|']
        for char in dangerous_chars:
            filename = filename.replace(char, '_')
        return filename
    
    def extract_filename(self, url, response):
        """Extract or generate appropriate filename"""
        parsed_url = urlparse(url)
        filename = os.path.basename(parsed_url.path)
        
        if not filename or '.' not in filename:
            content_type = response.headers.get('content-type', 'image/jpeg').split(';')[0]
            extension = mimetypes.guess_extension(content_type) or '.jpg'
            filename = f"ubuntu_image{extension}"
        
        return self.sanitize_filename(filename)
    
    def download_single_image(self, url):
        """
        Download a single image with Ubuntu principles
        """
        print(f"\n🔗 Connecting to: {url}")
        
        try:
            headers = {
                'User-Agent': 'Ubuntu-Image-Fetcher/1.0 (Community Tool)',
                'Accept': 'image/*'
            }
            
            response = requests.get(url, headers=headers, timeout=15, stream=True)
            response.raise_for_status()
            
            is_valid, validation_msg = self.validate_http_headers(response)
            if not is_valid:
                return False, validation_msg
            
            content = b''
            for chunk in response.iter_content(chunk_size=8192):
                content += chunk
                if len(content) > 50 * 1024 * 1024:
                    return False, "File exceeds safety size limit"
            
            if self.is_duplicate_image(content):
                return False, "Image already exists in collection"
            
            filename = self.extract_filename(url, response)
            filepath = os.path.join(self.download_dir, filename)
            
            counter = 1
            original_filepath = filepath
            while os.path.exists(filepath):
                name, ext = os.path.splitext(original_filepath)
                filepath = f"{name}_{counter}{ext}"
                counter += 1
            
            with open(filepath, 'wb') as f:
                f.write(content)
            
            content_hash = self.calculate_content_hash(content)
            self.downloaded_hashes.add(content_hash)
            
            return True, filename
            
        except requests.exceptions.HTTPError as e:
            return False, f"HTTP error: {e.response.status_code}"
        except requests.exceptions.ConnectionError:
            return False, "Connection failed"
        except requests.exceptions.Timeout:
            return False, "Connection timeout"
        except requests.exceptions.RequestException as e:
            return False, f"Network error: {e}"
        except Exception as e:
            return False, f"Unexpected error: {e}"
    
    def download_multiple_images(self, urls):
        """
        Download multiple images with progress reporting
        """
        print(f"\n📥 Processing {len(urls)} image(s) from the community...")
        
        successful = 0
        total = len(urls)
        
        for i, url in enumerate(urls, 1):
            print(f"\n[{i}/{total}] Processing...")
            success, message = self.download_single_image(url)
            
            if success:
                print(f"✓ Successfully fetched: {message}")
                successful += 1
            else:
                print(f"✗ Could not fetch: {message}")
        
        return successful, total
    
    def create_download_directory(self):
        """Create download directory with Ubuntu spirit"""
        try:
            os.makedirs(self.download_dir, exist_ok=True)
            return True
        except Exception as e:
            print(f"✗ Could not create directory: {e}")
            return False

def main():
    print("Welcome to the Ubuntu Image Fetcher")
    print("A tool for mindfully collecting images from the web\n")
    
    fetcher = UbuntuImageFetcher()
    
    if not fetcher.create_download_directory():
        return
    
    while True:
        print("\nHow would you like to proceed?")
        print("1. Download a single image")
        print("2. Download multiple images")
        print("3. Exit")
        
        choice = input("\nEnter your choice (1-3): ").strip()
        
        if choice == '1':
            url = input("Please enter the image URL: ").strip()
            if url:
                success, message = fetcher.download_single_image(url)
                if success:
                    print(f"✓ Successfully fetched: {message}")
                    print(f"✓ Image saved to {fetcher.download_dir}/{message}")
                else:
                    print(f"✗ {message}")
            else:
                print("No URL provided.")
                
        elif choice == '2':
            print("\nEnter multiple URLs (one per line). Press Enter twice when done:")
            urls = []
            while True:
                url = input().strip()
                if not url:
                    break
                urls.append(url)
            
            if urls:
                successful, total = fetcher.download_multiple_images(urls)
                print(f"\n🎉 Download complete: {successful}/{total} images fetched successfully")
            else:
                print("No URLs provided.")
                
        elif choice == '3':
            print("\nThank you for using the Ubuntu Image Fetcher!")
            break
            
        else:
            print("Invalid choice. Please enter 1, 2, or 3.")
        
        if choice in ['1', '2']:
            print("\nConnection strengthened. Community enriched.")

if __name__ == "__main__":
    main()