import pdfplumber
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

# --------------------------------------------------
# STEP 1: PDF मधून मजकूर काढणे
# --------------------------------------------------
def extract_text_from_pdf(pdf_path):
    text = ""
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            text += page.extract_text() + "\n"
    return text

# --------------------------------------------------
# STEP 2: मजकूरातून Key-Value डेटा शोधणे (Auto Parse Logic)
# --------------------------------------------------
def parse_data(text):

    fields = {
        "अर्जदाराचे नाव": "name",
        "अर्जदाराचा पत्ता": "address",
        "अर्जदाराचे बँकेचे नाव": "bank",
        "अर्जदाराचे बँक अकाउंट नंबर": "account_no",
        "अर्जदाराचे बँक आय.एफ.एस.सी.कोड": "ifsc",
        "अर्जदाराचे मोबाइल क्रमांक": "mobile",

        "ऑन लाईन अर्ज सादर करण्याचा दिनांक": "online_submit_date",
        "ऑन लाईन अर्जाचा क्रमांक": "online_no",
        "ऑन लाईन कार्यालयात प्राप्त झाल्याचा दिनांक": "office_receive_date",

        "मु्द्रांक खरेदी दिनांक": "stamp_purchase_date",
        "दुय्यम निवंधक": "sub_registrar",
        "दस्तऐवज प्रकार": "document_type",
        "मु्द्रांक प्रकार": "stamp_type",
        "CIN नंबर": "cin_no",
        "GRN नंबर": "grn_no",
        "स्क्रॉल दिनांक": "scroll_date",
        "मु्द्रांक रकम": "stamp_amount",
        "कपात रकम": "deduction_amount",
        "मु्द्रांक परतावा रकम": "refund_amount"
    }

    extracted = {}

    for mar_field, eng_key in fields.items():
        for line in text.split("\n"):
            if mar_field in line:
                parts = line.split()
                value = parts[-1]
                extracted[eng_key] = value

    return extracted

# --------------------------------------------------
# STEP 3: नवीन PDF रिपोर्ट तयार करणे
# --------------------------------------------------
def generate_pdf_report(data, output_file):

    c = canvas.Canvas(output_file, pagesize=A4)
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, 800, "स्वयंचलित छाननी अहवाल (AUTO REPORT)")
    c.setFont("Helvetica", 12)

    y = 770

    for key, value in data.items():
        mar_key = key.replace("_", " ").title()
        c.drawString(50, y, f"{key} : {value}")
        y -= 22

        if y < 50:
            c.showPage()
            c.setFont("Helvetica", 12)
            y = 800

    c.save()

# --------------------------------------------------
# MAIN LOGIC
# --------------------------------------------------

pdf_path = "छाननी_पत्र_23 (1) (1).pdf"   # तुमची इनपुट PDF
output_pdf = "Auto_Generated_Report.pdf"

# Step 1
text = extract_text_from_pdf(pdf_path)

# Step 2
data = parse_data(text)

# Step 3
generate_pdf_report(data, output_pdf)

print("Auto Report तयार झाले:", output_pdf)
