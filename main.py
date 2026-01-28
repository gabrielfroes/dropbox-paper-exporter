import os
import time
from exporter import PaperExporter
import config

def main():
    start_time = time.time()
    
    # Ensure export directory exists
    if not os.path.exists(config.EXPORT_DIR):
        os.makedirs(config.EXPORT_DIR)

    exporter = PaperExporter()

    if not exporter.verify_connection():
        return

    # --- CONFIGURATION ---
    BATCH_LIMIT = 100        # Files per run (to avoid hitting API limits hard)
    TARGET_FOLDER = ""       # Leave empty "" for Root, or specific path e.g. "/Project X"
    # ---------------------

    print(f"🚀 Starting export process (Limit: {BATCH_LIMIT} files)...")
    if TARGET_FOLDER:
        print(f"🎯 Targeting folder: {TARGET_FOLDER}")
    
    count = 0

    # Get file generator
    files_generator = exporter.list_paper_files(path=TARGET_FOLDER)

    for file_entry in files_generator:
        # Progress Feedback
        current = count + 1
        remaining = BATCH_LIMIT - current
        
        print(f"\n[{current}/{BATCH_LIMIT}] ⏳ Remaining: {remaining} | 📄 {file_entry.name}")
        
        # Execute export
        exporter.export_document(file_entry)
        
        count += 1
        
        # Check limit
        if count >= BATCH_LIMIT:
            print(f"\n🛑 Batch limit of {BATCH_LIMIT} reached.")
            print("Check the 'exported_docs' folder to validate results.")
            break

    end_time = time.time()
    duration = end_time - start_time
    
    print(f"\n🏁 Process finished in {duration:.2f} seconds.")
    print(f"📊 Session Summary:")
    print(f"   - Successfully exported: {exporter.total_processed}")
    print(f"   - Skipped (Already existed): {count - exporter.total_processed}")
    
    if exporter.errors:
        print(f"⚠️ Errors encountered ({len(exporter.errors)}):")
        for err in exporter.errors:
            print(f" - {err}")

if __name__ == "__main__":
    main()