import re

def sanitize_filename(filename):
    """
    Removes characters that are invalid for file names on Windows/Linux/macOS.
    """
    # Remove invalid characters (e.g., < > : " / \ | ? *)
    s = re.sub(r'[<>:"/\\|?*]', '', filename)
    # Strip leading/trailing whitespace
    return s.strip()