import re
import datetime

def is_valid_email(email):
    pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
    return re.match(pattern, email) is not None

def is_valid_dob(dob):
    if isinstance(dob, datetime.datetime):
        return dob.date() <= datetime.datetime.now().date()
    elif isinstance(dob, datetime.date):
        return dob <= datetime.datetime.now().date()
    return False
