# GMailMBoxBackup

Backup Gmail accounts to `.mbox` files using OAuth2 authentication. Supports batch fetching, and folder summaries. Works on Linux and Windows.

## Features

- OAuth2 authentication (no plaintext passwords)
- Batch fetching for large mailboxes to avoid memory issues
- Progress bar with message counts
- Backup summary per folder

## Requirements

- Python 3.10+
- Packages listed in `requirements.txt`
- Google OAuth 2.0 Client ID (JSON)

## Installation

```bash
git clone 
cd GMailMBoxBackup
pip install -r requirements.txt
```

## Usage

```bash
python backup.py [OPTIONS]
```

### Options Arguments
- `--creds-file "my_creds.json"`: path to Google OAuth client secret JSON (default: `creds.json`)
- `--email "hunter2@gmail.com"`: Gmail address to back up (optional as script will prompt you)
- `--backup-dir "my_backup_folder"`: directory to store mbox files (default: `gmail_mbox_backup`)
- `--batch-size 500`: number of messages to fetch in each batch (default: `100`)
- `--verbose`: enable detailed output

Backup directory will be created if it does not exist. If it exists, the script prompts before overwriting.

### Obtaining an OAuth 2.0 Client ID (JSON)

To obtain a client authentication JSON file in Google Cloud, you first need a project. Then, depending on your application's authentication needs, you'll create either an OAuth 2.0 Client ID or a service account key.

#### 1. Create a Google Cloud Project

1.  **Go to the Google Cloud Console:** Open your web browser and go to console.cloud.google.com
2.  **Log in:** Sign in with your Google account
3.  **Create a New Project:**
    *   At the top of the console, click the project dropdown (e.g., "My First Project")
    *   In the "Select a project" dialog, click **NEW PROJECT**
    *   Enter a **Project name** (e.g., "My GCP Application"). A unique Project ID will be automatically generated
    *   (Optional) Choose a **Billing account** if you have more than one
    *   Click **CREATE**
    *   Wait for the project to be created. Ensure your newly created project is selected in the project dropdown

#### Obtaining the OAuth 2.0 Client ID (JSON)

1.  **Navigate to the APIs & Services Dashboard:**
    *   In the Google Cloud Console, use the left-hand navigation menu
    *   Go to **APIs & Services** > **Dashboard**

2.  **Configure OAuth Consent Screen:**
    *   In the left navigation, click **OAuth consent screen**
    *   Select **External** as the user type. Click **CREATE**
    *   Fill in the required information:
        *   **App name**: The name users will see
        *   **User support email**: Your email for user support
        *   **Developer contact information**: Your email for Google to contact you
    *   Click **SAVE AND CONTINUE**
    *   Proceed through the "Scopes" and "Test users" steps, clicking **SAVE AND CONTINUE** on each
    *   On the "Summary" page, if the "Publishing status" is "Testing," you may need to click **PUBLISH APP** to make it available to all users

3.  **Create OAuth Client ID:**
    *   In the left navigation, click **Credentials**
    *   Click **+ CREATE CREDENTIALS** at the top
    *   Select **OAuth client ID**
    *   Choose the **Application type** `Desktop app`
    *   Provide a descriptive **Name** for your client ID
    *   Depending on the application type, provide any additional required details (e.g., "Authorized JavaScript origins" and "Authorized redirect URIs" for web applications)
    *   Click **CREATE**

4.  **Download the JSON file:**
    *   A dialog box will appear showing your Client ID and Client Secret
    *   Click the **DOWNLOAD JSON** button
    *   Save this JSON file as `creds.json` in the project folder or take note of the filename and use it with the `--creds-file` argument