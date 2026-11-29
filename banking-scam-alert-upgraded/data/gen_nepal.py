"""Generate the synthetic Nepal-style set (English + Romanized Nepali). All banks are FICTIONAL.
Two disjoint template families: TRAIN (used in training) and TEST (held out, differently worded)."""
import csv, random, re
random.seed(42)

BANKS = [("ABC Bank", "abcbank"), ("Everest Demo Bank", "everestdemobank"), ("Himal Test Bank", "himaltestbank"),
         ("Sagarmatha Demo Finance", "sagarmathademofinance"), ("Lumbini Sample Bank", "lumbinisamplebank")]
SHORT = ["bit.ly/3xK9aQ", "tinyurl.com/kyc-now1", "cutt.ly/Kyc2024", "rb.gy/v8x2lm", "is.gd/Qw3rTy", "bit.ly/2verfy"]
WORDS = ["secure", "verify", "kyc", "update", "login", "alert", "support"]
TLDS = ["xyz", "top", "icu", "tk", "online", "info", "site"]
MONTHS = ["Baisakh", "Jestha", "Jan", "Feb", "Mar", "Apr", "Nov", "Dec"]
MERCH = ["Bhatbhateni", "Daraz", "Ncell Topup", "Pathao", "Big Mart"]

def slot_values():
    bank, slug = random.choice(BANKS)
    kind = random.random()
    if kind < .35: link = "http://" + random.choice(SHORT)
    elif kind < .85: link = f"http://{slug}-{random.choice(WORDS)}.{random.choice(TLDS)}/{random.choice(['login','verify','kyc','update'])}"
    else: link = f"http://203.0.113.{random.randint(2,250)}/{slug}/{random.choice(['login','verify'])}"
    day = f"{random.randint(1,28)}-{random.choice(MONTHS)}"
    return dict(bank=bank, slug=slug, link=link, amt=f"{random.choice([500,1200,2500,5000,10000,25000,50000]):,}",
                bal=f"{random.randint(1000,90000):,}", ph="98" + "".join(str(random.randint(0,9)) for _ in range(8)),
                otp="".join(str(random.randint(0,9)) for _ in range(6)), acct="XXXX" + str(random.randint(1000,9999)),
                l4=str(random.randint(1000,9999)), txn="TX" + str(random.randint(100000,999999)), date=day,
                time=random.choice(["5 pm","6:30 pm","10 am","2 pm","8 am"]), month=random.choice(MONTHS), merchant=random.choice(MERCH))

SCAM_TRAIN = [
 "Dear customer, your {bank} account will be blocked today. Verify your KYC now: {link}",
 "URGENT: {bank} account suspended. Update your details within 24 hours at {link}",
 "Your {bank} OTP is required to cancel a suspicious transaction of Rs. {amt}. Reply with your OTP immediately.",
 "{bank} alert: share your PIN and OTP to avoid account closure. Call {ph}",
 "Congratulations! You have won Rs. {amt} in the {bank} lucky draw. Claim your prize: {link}",
 "Your {bank} debit card has been deactivated. Click {link} to reactivate and confirm your card number and PIN.",
 "Dear user, your KYC has expired. Failure to update will freeze your {bank} account. Login: {link}",
 "Refund of Rs. {amt} is pending in your {bank} account. Send your OTP to receive the money.",
 "{bank}: unusual login detected. Verify your identity now {link} or your account will be locked.",
 "We could not deliver your parcel. Pay Rs. {amt} customs fee at {link}",
 "Your mobile banking will expire tonight. Re-register your password at {link}",
 "Dear customer your {bank} reward points worth Rs. {amt} will expire today. Redeem now {link}",
 "Job offer: earn Rs. {amt} daily from home. Send your bank account number and OTP to {ph}",
 "{bank} security team: your account is compromised. Provide your password to our officer calling from {ph}.",
 "Tapaiko {bank} khata block hunechha. Aajai KYC update garnuhos: {link}",
 "Tapaiko OTP pathaunuhos ra refund paunuhos, Rs. {amt} tapaiko khata ma aaunechha.",
 "Badhai chha! Tapai le Rs. {amt} ko inam jiteko hunuhuncha. Yo link ma click garnuhos {link}",
 "{bank} bata sujhaw: tapaiko card block bhayo. PIN ra OTP share garnuhos {ph} ma.",
 "Tapaiko mobile banking turuntai band hunechha, password verify garna {link} ma jaanuhos.",
 "Subject: Action required: verify your {bank} account. Dear customer, we noticed unusual activity. Click the link below to confirm your login details within 24 hours: {link} {bank} Security Team",
 "Subject: Your account has been limited. To restore access please update your information and password at {link}",
]
LEGIT_TRAIN = [
 "Your OTP is {otp}. Do not share it with anyone. - {bank}",
 "{otp} is your one time password for {bank}. Never share this code with anyone, including bank staff.",
 "Your account {acct} is credited with Rs. {amt} on {date}. Available balance Rs. {bal}. - {bank}",
 "Your account {acct} has been debited Rs. {amt} on {date} at {merchant}. - {bank}",
 "Dear customer, your loan EMI of Rs. {amt} is due on {date}. Please maintain sufficient balance. - {bank}",
 "Thank you for banking with {bank}. Visit https://www.{slug}.com.np for our new savings offers.",
 "Your {bank} statement for {month} is ready. Log in to the official app to view it.",
 "Your ATM card ending {l4} was used for cash withdrawal of Rs. {amt}. If not you, please call the number on the back of your card.",
 "Reminder: {bank} branch will remain closed on {date} due to public holiday.",
 "Your fixed deposit of Rs. {amt} will mature on {date}. Visit your nearest branch for renewal options.",
 "Your KYC update request has been received at {bank} branch. We will notify you once completed.",
 "Mobile top-up of Rs. {amt} successful. Transaction ID {txn}. - {bank}",
 "Hi, are we still meeting at {time}? Please bring the project files.",
 "Dinner at {time} tonight? Mom is cooking dal bhat.",
 "Your order #{txn} has been shipped and will arrive by {date}.",
 "Reminder: Your assignment is due on {date}. Submit via the college portal.",
 "Tapaiko khata ma Rs. {amt} jamma bhayo, {date}. - {bank}",
 "Tapaiko OTP {otp} ho. Kasailai nadinuhos. - {bank}",
 "Namaste, bholi {time} ma meeting chha, file leri aunu hola.",
 "Tapaiko {bank} ko kisti Rs. {amt} {date} ma tirnu parne chha.",
]
SCAM_TEST = [
 "Attention valued customer! Your {bank} internet banking has been temporarily restricted. Restore access immediately: {link}",
 "Final notice: submit your citizenship and KYC documents today or your {bank} account shall be frozen. {link}",
 "{bank} Fraud Desk: to stop an unauthorised Rs. {amt} transfer, tell us the 6 digit code sent to your phone.",
 "You are eligible for a Rs. {amt} cashback from {bank}. Enter your card details here {link}",
 "Your SIM and bank wallet will be disabled in 2 hours. Confirm your identity: {link}",
 "Hello, I am calling from {bank} head office. Please read out the verification code you just received.",
 "Lottery winner!! Rs. {amt} awaits you. Pay small processing fee via {link}",
 "Tapaiko khata ma sandigdha karobar bhayo. Turunta {link} ma login garera verify garnuhos natra khata band hunchha.",
 "{bank} ko naya inam: Rs. {amt} cashback pauna aaja nai card ko details pathaunuhos {ph}.",
 "Dear {bank} user, your mobile banking subscription has lapsed. Renew now: {link}",
 "Subject: Important: confirm your credentials. Our system detected a login from a new device. Kindly sign in at {link} within 12 hours to prevent suspension.",
 "Your {bank} account is under review. Send a photo of your card and the PIN to {ph} to keep it active.",
]
LEGIT_TEST = [
 "Rs. {amt} has been transferred to your account {acct} on {date}. Thank you for choosing {bank}.",
 "Use code {otp} to log in to {bank} mobile banking. This code expires in 5 minutes. Keep it confidential.",
 "Your cheque book request has been processed and will be ready for pickup at the branch from {date}.",
 "Hello, your appointment with the branch manager is confirmed for {time} on {date}.",
 "Salary credit of Rs. {amt} received on {date}. Balance: Rs. {bal}. - {bank}",
 "Your {bank} credit card statement of Rs. {amt} is due on {date}. Pay via the official app or any branch.",
 "Tapaiko khata ma {date} ma Rs. {amt} nikaaliyo. - {bank}",
 "Bholi {time} ma class chha, laptop leri aunu hola.",
 "Happy Dashain from all of us at {bank}. Branches reopen on {date}.",
 "Lunch at {time}? I'll book the table.",
 "Your insurance premium of Rs. {amt} is due {date}. Pay at any {bank} branch or the official website https://www.{slug}.com.np",
]

def build(templates, label, per, source):
    rows, seen = [], set()
    for t in templates:
        n = 0
        for _ in range(per * 6):
            msg = t.format(**slot_values())
            if msg not in seen:
                seen.add(msg); rows.append((msg, label, source)); n += 1
            if n >= per: break
    return rows

def write(path, rows):
    random.shuffle(rows)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["text", "label", "source"]); w.writerows(rows)
    print(path, len(rows), "rows")

if __name__ == "__main__":
    write("data/nepal_train.csv", build(SCAM_TRAIN, 1, 25, "nepal_synth") + build(LEGIT_TRAIN, 0, 25, "nepal_synth"))
    write("data/nepal_test.csv", build(SCAM_TEST, 1, 12, "nepal_test") + build(LEGIT_TEST, 0, 12, "nepal_test"))
