from django.shortcuts import render 
from django.core.files.storage import FileSystemStorage
from .models import Bill
import pytesseract
from PIL import Image
import re
import os
from pdf2image import convert_from_path

# Path to Tesseract
pytesseract.pytesseract.tesseract_cmd = r"C:\Users\Navya Manohar\AppData\Local\Programs\Tesseract-OCR\tesseract.exe" 

POPPLER_PATH = r"C:\Users\Navya Manohar\Downloads\Release-24.08.0-0\poppler-24.08.0\Library\bin"
def upload_bill(request):
    result = None

    if request.method == 'POST' and request.FILES.get('bill'):
        bill_file = request.FILES['bill']
        fs = FileSystemStorage()
        filename = fs.save(bill_file.name, bill_file)
        uploaded_file_path = fs.path(filename)

        text = ""

        # If PDF → convert pages to images first
        if bill_file.name.lower().endswith('.pdf'):
            try:
                pages = convert_from_path(uploaded_file_path, poppler_path=POPPLER_PATH)
                for page in pages:
                    text += pytesseract.image_to_string(page)
            except Exception as e:
                text = f"Error reading PDF: {str(e)}"
        else:
            # If image → extract text directly
            text = pytesseract.image_to_string(Image.open(uploaded_file_path))

        # Clean lines
        lines = [line.strip() for line in text.split('\n') if line.strip()]

        # Extract fields
        shop_name = lines[0] if len(lines) > 0 else 'N/A'
        address = ' '.join(lines[1:4]) if len(lines) > 1 else 'N/A'

        # 💰 Super-smart total extraction (handles messy OCR)
        amount_patterns = [
            r'(?:Grand\s*Total|Net\s*Total|Total\s*Amount|Amount\s*Payable|Bill\s*Amount|Payable\s*Amount|Total)\s*[:\-]?\s*[₹Rs\.]*\s*([\d,]+(?:\.\d{1,2})?)',
            r'₹\s*([\d,]+(?:\.\d{1,2})?)',  # catch standalone ₹ values
        ]

        total_amount = None
        for pattern in amount_patterns:
            match = re.findall(pattern, text, re.IGNORECASE)
            if match:
                 total_amount = match[-1]
                 break

        if not total_amount:
            total_amount = 'N/A'

     

        # Prepare data for template (matching HTML names)
        result = {
            'name': shop_name,
            'address': address,
            'total': total_amount, 
        }

        # Save to database
        Bill.objects.create(
            shop_name=shop_name,
            address=address,
            total_amount=total_amount,          
            image=filename
        )

    return render(request, 'billapp/upload.html', {'result': result})
def bill_history(request):
    bills = Bill.objects.all().order_by('-uploaded_at')
    return render(request, 'billapp/dashboard.html', {'bills': bills})      
  
from django.shortcuts import redirect, get_object_or_404
import os

def delete_bill(request, bill_id):
    bill = get_object_or_404(Bill, id=bill_id)

    # Delete image file from media storage
    if bill.image and os.path.isfile(bill.image.path):
        os.remove(bill.image.path)

    # Delete record from database
    bill.delete()

    # Redirect back to dashboard
    return redirect('bill_history')
