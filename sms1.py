from twilio.rest import Client

TWILIO_ACCOUNT_SID = "Your sid"
TWILIO_AUTH_TOKEN = "Your token"
TWILIO_PHONE_NUMBER = "+xxxxx"   # Twilio number

def format_number(number, country_code='+91'):
    """Convert Indian numbers to E.164 format."""
    number = number.strip().replace(" ", "")
    if number.startswith('+'):
        return number
    elif number.startswith('0'):
        return country_code + number[1:]
    else:
        return country_code + number

def send_sms(to_number: str, msg: str) -> bool:
    """Send SMS via Twilio, auto-format number."""
    try:
        client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
        to_number = format_number(to_number)
        message = client.messages.create(
            body=msg,
            from_=TWILIO_PHONE_NUMBER,
            to=to_number
        )
        print("✅ SMS sent to", to_number, "| SID:", message.sid)
        return True
    except Exception as e:
        print("❌ Twilio error:", e)
        return False
