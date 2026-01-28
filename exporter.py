import os
import base64
import dropbox
import requests
from bs4 import BeautifulSoup
from dropbox.exceptions import ApiError, AuthError
import config

# CSS styles to mimic the clean look of Dropbox Paper
PAPER_CSS = """
<style>
    body {
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
        line-height: 1.6;
        color: #1a1a1a;
        max-width: 850px;
        margin: 0 auto;
        padding: 40px 20px;
        background-color: #ffffff;
    }
    h1 { font-size: 2.5em; margin-bottom: 0.5em; font-weight: 700; letter-spacing: -0.03em; }
    h2 { margin-top: 1.5em; border-bottom: 1px solid #eaeaea; padding-bottom: 0.3em; }
    img { max-width: 100%; height: auto; border-radius: 4px; margin: 20px 0; display: block; }
    code { background: #f7f7f7; padding: 2px 6px; border-radius: 4px; font-family: "Menlo", monospace; font-size: 0.9em; color: #d63384; }
    pre { background: #f7f7f7; padding: 15px; border-radius: 8px; overflow-x: auto; border: 1px solid #eaeaea; }
    blockquote { border-left: 4px solid #0061fe; margin: 0; padding-left: 15px; color: #555; }
    a { color: #0061fe; text-decoration: none; }
    a:hover { text-decoration: underline; }
    ul, ol { margin-bottom: 1.5em; }
    li { margin-bottom: 0.5em; }
    hr { border: 0; border-top: 1px solid #eaeaea; margin: 40px 0; }
</style>
"""

class PaperExporter:
    def __init__(self):
        self.dbx = dropbox.Dropbox(config.DROPBOX_TOKEN)
        self.total_processed = 0
        self.errors = []

    def verify_connection(self):
        """Checks if the Dropbox token is valid."""
        try:
            account = self.dbx.users_get_current_account()
            print(f"✅ Connected as: {account.name.display_name}")
            return True
        except AuthError:
            print("❌ Authentication Error: Please check your DROPBOX_TOKEN.")
            return False

    def list_paper_files(self, path=""):
        """
        Recursively scans folders looking for .paper files.
        """
        print(f"🔍 Scanning '{path if path else 'Root'}' for .paper files...")
        try:
            result = self.dbx.files_list_folder(path, recursive=True)
            while True:
                for entry in result.entries:
                    if isinstance(entry, dropbox.files.FileMetadata):
                        if entry.name.endswith('.paper'):
                            yield entry
                
                # Handle pagination
                if result.has_more:
                    result = self.dbx.files_list_folder_continue(result.cursor)
                else:
                    break
        except ApiError as e:
            print(f"❌ Error listing files: {e}")

    def _process_html(self, html_content, title):
        """
        1. Injects CSS for better styling.
        2. Downloads remote images and embeds them as Base64 (Offline support).
        """
        soup = BeautifulSoup(html_content, 'html.parser')

        # 1. CSS INJECTION
        if not soup.head:
            head_tag = soup.new_tag("head")
            soup.insert(0, head_tag)
        
        # Meta charset for proper encoding
        meta_charset = soup.new_tag("meta", charset="utf-8")
        soup.head.insert(0, meta_charset)

        # Append Styles
        style_soup = BeautifulSoup(PAPER_CSS, 'html.parser')
        soup.head.append(style_soup)

        # 2. IMAGE EMBEDDING (Base64)
        images = soup.find_all('img')
        if images:
            print(f"   ↳ Processing {len(images)} images...")
            for img in images:
                src = img.get('src')
                if src and src.startswith('http'):
                    try:
                        response = requests.get(src)
                        if response.status_code == 200:
                            b64_data = base64.b64encode(response.content).decode('utf-8')
                            content_type = response.headers.get('Content-Type', 'image/png')
                            # Replace remote URL with embedded data
                            img['src'] = f"data:{content_type};base64,{b64_data}"
                        else:
                            print(f"      ⚠️ Failed to download image: Status {response.status_code}")
                    except Exception:
                        pass # Continue processing even if one image fails

        return str(soup).encode('utf-8')

    def export_document(self, file_entry):
        try:
            # Prepare paths
            relative_path = file_entry.path_display.lstrip('/')
            local_filename = os.path.splitext(relative_path)[0] + ".html"
            local_path = os.path.join(config.EXPORT_DIR, local_filename)
            local_dir = os.path.dirname(local_path)

            # Idempotency Check
            if os.path.exists(local_path):
                print(f"⏭️  [Skip] Already exists: {local_filename}")
                return

            # Mirror directory structure
            if not os.path.exists(local_dir):
                os.makedirs(local_dir, exist_ok=True)

            print(f"⬇️  Downloading & Styling: {local_filename}...")

            # Download metadata and content
            # files_export returns a tuple (metadata, response)
            metadata, response = self.dbx.files_export(
                file_entry.path_lower,
                export_format='html'
            )
            
            # Process content (Embed images + CSS)
            final_html = self._process_html(response.content, file_entry.name)

            # Save to disk
            with open(local_path, 'wb') as f:
                f.write(final_html)
            
            self.total_processed += 1

        except Exception as e:
            error_msg = f"Error processing {file_entry.name}: {str(e)}"
            print(f"❌ {error_msg}")
            self.errors.append(error_msg)