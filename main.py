from ocr_engine import OCREngine
import os

ocr = OCREngine(lang="eng")

# -----------------------------
# Input file (change this)
# -----------------------------
file_path = "sample.pdf"   # you can use .png / .jpg / .jpeg / .pdf

# -----------------------------
# Get file extension
# -----------------------------
ext = os.path.splitext(file_path)[1].lower()

# -----------------------------
# Handle Image Files
# -----------------------------
if ext in [".png", ".jpg", ".jpeg"]:
    print("----- IMAGE OCR -----")
    text = ocr.extract_from_image(file_path)
    print(text)

# -----------------------------
# Handle PDF Files
# -----------------------------
elif ext == ".pdf":
    print("----- PDF OCR -----")
    pdf_result = ocr.extract_from_pdf(file_path)

    for page in pdf_result:
        print(f"\nPage {page['page']}")
        print(page["text"])

# -----------------------------
# Invalid Format
# -----------------------------
else:
    print("Unsupported file format!")