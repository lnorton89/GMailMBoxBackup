#!/usr/bin/env python3
import os
import argparse
import mailbox
import pickle
import re
import shutil
from tqdm import tqdm
from imapclient import IMAPClient
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request

def sanitize_label(label):
    return re.sub(r"[\\/]", "_", label)

def parse_args():
    parser = argparse.ArgumentParser(
        description="Backup Gmail to mbox files (with OAuth2 authentication)"
    )
    parser.add_argument("--creds-file", default="creds.json", help="Path to Google OAuth client secret JSON")
    parser.add_argument("--email", help="Gmail address to back up")
    parser.add_argument("--backup-dir", default="gmail_mbox_backup", help="Directory to store mbox files")
    parser.add_argument("--batch-size", default=500, help="The number of messages to fetch in each batch")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    return parser.parse_args()

def verbose_print(verbose, *args, **kwargs):
    if verbose:
        print(*args, **kwargs)

def main():
    args = parse_args()
    CREDS_FILE = args.creds_file
    EMAIL_ARG = args.email
    BACKUP_DIR = args.backup_dir
    BATCH_SIZE = int(args.batch_size)
    VERBOSE = args.verbose
    SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
    TOKEN_FILE = os.path.join(SCRIPT_DIR, "token.pickle")

    # Prompt if backup folder exists
    if os.path.exists(BACKUP_DIR):
        response = input(f"Backup directory '{BACKUP_DIR}' already exists. Delete and recreate? [y/N]: ").strip().lower()
        if response == "y":
            shutil.rmtree(BACKUP_DIR)
        else:
            print("Exiting without overwriting backup.")
            return

    os.makedirs(BACKUP_DIR, exist_ok=True)

    # Authenticate / load credentials
    creds = None
    if os.path.exists(TOKEN_FILE):
        with open(TOKEN_FILE, "rb") as token:
            creds = pickle.load(token)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(CREDS_FILE, ["https://mail.google.com/"])
            creds = flow.run_local_server(port=0)
        with open(TOKEN_FILE, "wb") as token:
            pickle.dump(creds, token)

    email_address = EMAIL_ARG
    if not email_address:
        email_address = input("Enter the Gmail address to back up: ").strip()

    verbose_print(VERBOSE, f"Backing up Gmail account: {email_address}")

    # Connect to Gmail via IMAPClient
    with IMAPClient("imap.gmail.com", ssl=True) as server:
        server.oauth2_login(email_address, creds.token)
        folders = server.list_folders()
        folder_summary = []

        for _, _, folder in folders:
            folder_name = folder
            try:
                server.select_folder(folder_name, readonly=True)
                messages = server.search("ALL")
                total_msgs = len(messages)
                if total_msgs == 0:
                    verbose_print(VERBOSE, f"Backing up folder: {folder_name} (0 messages)")
                    folder_summary.append((folder_name, 0))
                    continue

                verbose_print(VERBOSE, f"Backing up folder: {folder_name} ({total_msgs} messages)")
                mbox_path = os.path.join(BACKUP_DIR, sanitize_label(folder_name) + ".mbox")
                mbox = mailbox.mbox(mbox_path)
                mbox.lock()  # Acquire dot lock

                with tqdm(total=total_msgs, unit="msg", desc=folder_name, dynamic_ncols=True) as pbar:
                    for i in range(0, total_msgs, BATCH_SIZE):
                        batch = messages[i:i + BATCH_SIZE]
                        fetched = server.fetch(batch, ["RFC822"])
                        for uid, data in fetched.items():
                            mbox.add(data[b"RFC822"])
                        mbox.flush()
                        pbar.update(len(batch))

                mbox.close()
                folder_summary.append((folder_name, total_msgs))

            except Exception as e:
                verbose_print(VERBOSE, f"Skipping folder '{folder_name}' due to error: {e}")

    # Summary
    print("\nBackup Summary:")
    for folder, count in folder_summary:
        print(f"{folder}: {count} messages backed up")

    print(f"\nBackup completed in directory: {BACKUP_DIR}")

if __name__ == "__main__":
    main()
