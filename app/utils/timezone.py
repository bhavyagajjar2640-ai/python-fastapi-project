from datetime import datetime, timedelta, timezone

# Central Standard Time (UTC-6)
CST = timezone(timedelta(hours=-6))

def get_now_cst():
    return datetime.now(CST)
