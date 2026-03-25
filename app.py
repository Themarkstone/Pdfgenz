from flask import Flask, render_template, request, send_file
import os
from pdf2docx import Converter
from PyPDF2 import PdfReader, PdfWriter
import pandas as pd

app = Flask(__name__)
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# 🔥 VISITOR COUNTER FILE
COUNTER_FILE = "counter.txt"

# Initialize counter file
if not os.path.exists(COUNTER_FILE):
    with open(COUNTER_FILE, "w") as f:
        f.write("0")

def get_visitor_count():
    with open(COUNTER_FILE, "r") as f:
        count = int(f.read())
    count += 1
    with open(COUNTER_FILE, "w") as f:
        f.write(str(count))
    return count

@app.route('/')
def home():
    count = get_visitor_count()
    return render_template('index.html', count=count)

@app.route('/tool/<tool>')
def tool(tool):
    return render_template('tool.html', tool=tool)

# PDF TO WORD
@app.route('/pdf-to-word', methods=['POST'])
def pdf_to_word():
    file = request.files['file']
    path = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(path)

    output = path.replace(".pdf", ".docx")

    cv = Converter(path)
    cv.convert(output)
    cv.close()

    return send_file(output, as_attachment=True)

# PDF TO EXCEL
@app.route('/pdf-to-excel', methods=['POST'])
def pdf_to_excel():
    file = request.files['file']
    path = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(path)

    reader = PdfReader(path)
    text = ""

    for page in reader.pages:
        if page.extract_text():
            text += page.extract_text() + "\n"

    df = pd.DataFrame({"Data": text.split("\n")})
    output = path.replace(".pdf", ".xlsx")
    df.to_excel(output, index=False)

    return send_file(output, as_attachment=True)

# COMPRESS PDF
@app.route('/compress-pdf', methods=['POST'])
def compress_pdf():
    file = request.files['file']
    path = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(path)

    reader = PdfReader(path)
    writer = PdfWriter()

    for page in reader.pages:
        writer.add_page(page)

    output = path.replace(".pdf", "_compressed.pdf")
    with open(output, "wb") as f:
        writer.write(f)

    return send_file(output, as_attachment=True)

# LOCK PDF
@app.route('/lock-pdf', methods=['POST'])
def lock_pdf():
    file = request.files['file']
    password = request.form['password']

    path = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(path)

    reader = PdfReader(path)
    writer = PdfWriter()

    for page in reader.pages:
        writer.add_page(page)

    writer.encrypt(password)

    output = path.replace(".pdf", "_locked.pdf")
    with open(output, "wb") as f:
        writer.write(f)

    return send_file(output, as_attachment=True)

# UNLOCK PDF
@app.route('/unlock-pdf', methods=['POST'])
def unlock_pdf():
    file = request.files['file']
    password = request.form['password']

    path = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(path)

    reader = PdfReader(path)

    if reader.is_encrypted:
        reader.decrypt(password)

    writer = PdfWriter()
    for page in reader.pages:
        writer.add_page(page)

    output = path.replace(".pdf", "_unlocked.pdf")
    with open(output, "wb") as f:
        writer.write(f)

    return send_file(output, as_attachment=True)

if __name__ == "__main__":
    app.run(debug=True)