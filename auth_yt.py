from pathlib import Path
from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]
base = Path.home() / "ig-agents"
flow = InstalledAppFlow.from_client_secrets_file(str(base / "client_secret.json"), SCOPES)
creds = flow.run_local_server(port=8089, open_browser=False)
(base / "token.json").write_text(creds.to_json(), encoding="utf-8")
print("Saved token.json")
