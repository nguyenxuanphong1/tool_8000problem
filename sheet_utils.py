import gspread
from google.oauth2.service_account import Credentials

def connect_sheet(creds_file, sheet_id):
    creds = Credentials.from_service_account_file(
        creds_file,
        scopes=["https://www.googleapis.com/auth/spreadsheets"]
    )
    client = gspread.authorize(creds)
    return client.open_by_key(sheet_id)
