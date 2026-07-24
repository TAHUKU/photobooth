import os
import pickle
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

# If modifying these SCOPES, delete the file token.json.
SCOPES = ["https://www.googleapis.com/auth/drive.file"]


class DriveUploader:
    """Handles Google Drive authentication and file upload."""

    def __init__(
        self,
        credentials_path: str = "config/credentials.json",
        token_path: str = "config/token.json",
    ):
        self.credentials_path = credentials_path
        self.token_path = token_path
        self.service = None
        self.folder_id = None

    def authenticate(self) -> bool:
        """Authenticate with Google Drive using OAuth2.
        Returns True if authentication was successful.
        """
        creds = None

        # Load previously saved token
        if os.path.exists(self.token_path):
            try:
                with open(self.token_path, "rb") as token:
                    creds = pickle.load(token)
            except Exception as e:
                print(f"[WARN] Could not load token: {e}")

        # If no valid credentials available, let user log in
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                try:
                    creds.refresh(Request())
                except Exception as e:
                    print(f"[WARN] Token refresh failed: {e}")
                    creds = None

            if not creds:
                if not os.path.exists(self.credentials_path):
                    print(
                        "[ERROR] credentials.json not found. "
                        "Please download it from Google Cloud Console."
                    )
                    return False

                try:
                    flow = InstalledAppFlow.from_client_secrets_file(
                        self.credentials_path, SCOPES
                    )
                    creds = flow.run_local_server(port=0)
                except Exception as e:
                    print(f"[ERROR] Authentication failed: {e}")
                    return False

            # Save token for next run
            try:
                os.makedirs(os.path.dirname(self.token_path), exist_ok=True)
                with open(self.token_path, "wb") as token:
                    pickle.dump(creds, token)
            except Exception as e:
                print(f"[WARN] Could not save token: {e}")

        try:
            self.service = build("drive", "v3", credentials=creds)
            print("[INFO] Google Drive authentication successful.")
            return True
        except Exception as e:
            print(f"[ERROR] Failed to build Drive service: {e}")
            return False

    def set_folder(self, folder_id: str):
        """Set the target Google Drive folder ID for uploads."""
        self.folder_id = folder_id

    def find_or_create_folder(self, folder_name: str = "Photobooth Captures") -> str | None:
        """Find a folder by name in Google Drive, or create it if not found.
        Returns the folder ID.
        """
        if self.service is None:
            print("[ERROR] Not authenticated. Call authenticate() first.")
            return None

        try:
            # Search for existing folder
            response = (
                self.service.files()
                .list(
                    q=f"name='{folder_name}' and mimeType='application/vnd.google-apps.folder' and trashed=false",
                    spaces="drive",
                    fields="files(id, name)",
                )
                .execute()
            )
            files = response.get("files", [])
            if files:
                folder_id = files[0]["id"]
                print(f"[INFO] Using existing folder: {folder_name} (ID: {folder_id})")
                return folder_id

            # Create new folder
            file_metadata = {
                "name": folder_name,
                "mimeType": "application/vnd.google-apps.folder",
            }
            folder = (
                self.service.files()
                .create(body=file_metadata, fields="id")
                .execute()
            )
            folder_id = folder.get("id")
            print(f"[INFO] Created folder: {folder_name} (ID: {folder_id})")
            return folder_id
        except Exception as e:
            print(f"[ERROR] Failed to find/create folder: {e}")
            return None

    def upload_photo(self, file_path: str) -> bool:
        """Upload a photo file to the specified Google Drive folder.
        Returns True if upload succeeded.
        """
        if self.service is None:
            print("[ERROR] Not authenticated. Call authenticate() first.")
            return False

        if not os.path.exists(file_path):
            print(f"[ERROR] File not found: {file_path}")
            return False

        if self.folder_id is None:
            print("[ERROR] No folder selected. Call set_folder() or find_or_create_folder() first.")
            return False

        try:
            file_name = os.path.basename(file_path)
            file_metadata = {
                "name": file_name,
                "parents": [self.folder_id],
            }
            media = MediaFileUpload(file_path, mimetype="image/png")
            uploaded = (
                self.service.files()
                .create(body=file_metadata, media_body=media, fields="id")
                .execute()
            )
            print(f"[INFO] Uploaded {file_name} to Drive (ID: {uploaded.get('id')})")
            return True
        except Exception as e:
            print(f"[ERROR] Upload failed: {e}")
            return False