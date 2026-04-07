import cv2
import pytesseract
from pdf2image import convert_from_path
import numpy as np

# Set Tesseract path (keep only if not added to PATH)
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'


class OCREngine:
    def __init__(self, lang="eng"):
        self.lang = lang
        # Best config for documents/invoices (multi-column support)
        self.config = "--oem 3 --psm 4 -c preserve_interword_spaces=1"

    # -----------------------------
    # Preprocess Image (Balanced & Safe)
    # -----------------------------
    def preprocess_image(self, image):
        # Resize for better OCR accuracy
        image = cv2.resize(image, None, fx=1.5, fy=1.5, interpolation=cv2.INTER_CUBIC)

        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        # Light denoising (not aggressive)
        blur = cv2.GaussianBlur(gray, (3, 3), 0)

        return blur
    
    def clean_text(self, text):
        """Clean extracted text by removing empty lines and garbage"""
        lines = text.split("\n")
        cleaned_lines = []
        
        for line in lines:
            line = line.strip()
            
            # Remove very short garbage lines
            if len(line) <= 1:
                continue
            
            cleaned_lines.append(line)
        
        return "\n".join(cleaned_lines)

    # -----------------------------
    # OCR from Image
    # -----------------------------
    def extract_from_image(self, image_path):
        """Extract text from a single image file"""
        image = cv2.imread(image_path)

        if image is None:
            raise ValueError("Invalid image path")

        processed = self.preprocess_image(image)

        # Try OCR on processed image
        text = pytesseract.image_to_string(
            processed,
            lang=self.lang,
            config=self.config
        )

        # Fallback: try raw image if processed fails
        if not text.strip():
            text = pytesseract.image_to_string(
                image,
                lang=self.lang,
                config=self.config
            )

        return self.clean_text(text)

    # -----------------------------
    # OCR with Detailed Data
    # -----------------------------
    def extract_with_data(self, image_path):
        """Extract text with detailed bounding box and confidence data"""
        image = cv2.imread(image_path)

        if image is None:
            raise ValueError("Invalid image path")

        data = pytesseract.image_to_data(
            image,
            lang=self.lang,
            config=self.config,
            output_type=pytesseract.Output.DICT
        )

        return data

    # -----------------------------
    # OCR from PDF
    # -----------------------------
    def extract_from_pdf(self, pdf_path):
        """Extract text from all pages of a PDF file"""
        pages = convert_from_path(pdf_path)

        all_text = []

        for i, page in enumerate(pages):
            img = np.array(page)

            processed = self.preprocess_image(img)

            text = pytesseract.image_to_string(
                processed,
                lang=self.lang,
                config=self.config
            )

            # fallback to raw image if needed
            if not text.strip():
                text = pytesseract.image_to_string(
                    img,
                    lang=self.lang,
                    config=self.config
                )

            all_text.append({
                "page": i + 1,
                "text": self.clean_text(text)
            })

        return all_text
