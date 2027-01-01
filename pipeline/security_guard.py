from datetime import datetime
from zoneinfo import ZoneInfo

IST = ZoneInfo("Asia/Kolkata")
UNLOCK_TIME = datetime(2027, 1, 1, 16, 28, 55, tzinfo=IST)

def check_upload_permission(manual_approved, confirmation):
    now = datetime.now(IST)
    if now < UNLOCK_TIME:
        return False, "TIME_LOCK_ACTIVE"
    if manual_approved is not True:
        return False, "APPROVAL_REQUIRED"
    if confirmation != "CONFIRM_UPLOAD":
        return False, "CONFIRMATION_REQUIRED"
    return True, "APPROVED"
