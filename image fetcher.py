import requests
import os
import hashlib
from urllib.parse import urlparse

def hash_file_content(content):
    """Generate SHA256 hash for file content (used to avoid duplicates)."""
    return hashlib.sha256(content).hexdigest()

def fetch_image(url, save_dir, known_hashes):
    try:
        # Fetch with stream for big files
        response = requests.get(url, stream=True, timeout=10)
        response.raise_for_status()

        # --------- SAFETY CHECKS ---------
        content_type = response.headers.get("Content-Type", "")
        if not content_type.startswith("image/"):
            print(f"✗ Skipped (Not an image): {url}")
            return

        content_length = response.headers.get("Content-Length")
        if content_length and int(content_length) > 10 * 1024 * 1024:  # > 10MB
            print(f"⚠ Warning: File is large ({int(content_length)//1024} KB). Skipping for safety.")
            return

        # Download content
        content = response.content
        file_hash = hash_file_content(content)

        # Check if duplicate by hash
        if file_hash in known_hashes:
            print(f"✗ Duplicate detected, skipping: {url}")
            return
        known_hashes.add(file_hash)

        # Extract filename
        parsed_url = urlparse(url)
        filename = os.path.basename(parsed_url.path) or "downloaded_image.jpg"
        filepath = os.path.join(save_dir, filename)

        # Avoid overwriting
        base, ext = os.path.splitext(filename)
        counter = 1
        while os.path.exists(filepath):
            filename = f"{base}_{counter}{ext}"
            filepath = os.path.join(save_dir, filename)
            counter += 1

        # Save file
        with open(filepath, "wb") as f:
            f.write(content)

        print(f"Saved: {filename} ({content_type})")

    except requests.exceptions.RequestException as e:
        print(f"Connection error for {url}: {e}")
    except Exception as e:
        print(f"An error occurred for {url}: {e}")

def main():
    print("Welcome to the Safe Ubuntu Image Fetcher")
    print("Mindfully downloading images while avoiding risks.\n")

    # Input multiple URLs
    urls = input("Enter image URLs (comma-separated): ").split(",")

    # Create save directory
    save_dir = "Fetched_Images"
    os.makedirs(save_dir, exist_ok=True)

    # Store hashes to avoid duplicates
    known_hashes = set()

    # Process each URL
    for url in [u.strip() for u in urls if u.strip()]:
        fetch_image(url, save_dir, known_hashes)

    print("\n Task complete. Images saved mindfully.")

if __name__ == "__main__":
    main()
