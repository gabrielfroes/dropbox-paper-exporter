# Dropbox Paper to HTML Exporter

A Python tool to batch export Dropbox Paper documents to local HTML files.

Unlike the standard Dropbox export, this tool **preserves folder structures**, **embeds images directly into the HTML** (Base64), and **injects CSS styling** to make the offline files look and feel like the original Paper documents.

## 🚀 Features

- **Recursive Export:** Mirrors your Dropbox Paper folder hierarchy locally.
- **Offline-Ready:** Images are downloaded and embedded as Base64 data. No broken links when you are offline.
- **Styled Output:** Injects CSS to replicate the clean, readable interface of Dropbox Paper.
- **Idempotency:** Skips files that have already been downloaded to save time and API calls.
- **New Paper Architecture:** Supports the "2020 Release" of Dropbox Paper (where Paper docs live in the filesystem).

## 🛠 Prerequisites

- Python 3.8+
- A Dropbox Account

## 📦 Installation

1. Clone the repository:

   ```bash
   git clone [https://github.com/gabrielfroes/dropbox-paper-exporter.git](https://github.com/gabrielfroes/dropbox-paper-exporter.git)
   cd dropbox-paper-exporter
   ```

2. Create a virtual environment:

   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # macOS/Linux
   source venv/bin/activate
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

## 🔑 Setup

1. Go to the [Dropbox App Console](https://www.dropbox.com/developers/apps).
2. Click **Create App**.
   - Choose **Scoped Access API**.
   - Choose **Full Dropbox** access type.
3. Go to the **Permissions** tab and check the following scopes:
   - `files.content.read`
4. Go to the **Settings** tab and click **Generate** under "Generated access token".
5. Rename `.env.example` to `.env` and paste your token:

   ```ini
   DROPBOX_TOKEN=your_generated_access_token_here
   ```

## ▶️ Usage

Run the main script to start the export:

```bash
python main.py
```

## ⚙️ Advanced Configuration

ou can fine-tune the script behavior by editing the variables inside the main() function in `main.py`:

1. Batch Limit (BATCH_LIMIT)
   Use this to control how many files are processed in a single run. This is useful to avoid hitting Dropbox API rate limits or for testing purposes.
   - Default: 100

   - How to change:

   ```python
   # main.py
   BATCH_LIMIT = 500  # Will stop after processing 500 files
   ```

2. Target Specific Folder (TARGET_FOLDER)
   If you only want to export a specific subfolder (and its children) instead of scanning the entire Dropbox account.
   - Default: "" (Empty string scans the root directory)

   - How to change:

   ```python
   # main.py
   # Must start with a slash /. Example: "/Work/Project Alpha"
   TARGET_FOLDER = "/Paper Docs/Marketing"
   ```

## ⚠️ Notes

API Rate Limits: If you have thousands of documents, the script may pause or fail due to Dropbox API limits. Just run the script again; it is idempotent, meaning it will detect existing files, skip them, and resume exactly where it left off.

Paper 2020 vs Legacy: This script is optimized for the "New Paper" (2020) architecture where .paper files act like regular files in your directory.

## 🤖 Acknowledgments

This script was developed with the help of Gemini 3 Pro.
