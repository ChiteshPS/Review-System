import re
import os
from difflib import SequenceMatcher

# --- NEW IMPORTS FOR PDF & WORD ---
import PyPDF2
import docx

# ==========================================
# 1. KNOWLEDGE BASE (Configurable Library)
# ==========================================
LIBRARY = {
    "NDA": {
        "Confidentiality": "Recipient shall hold all Confidential Information in strict confidence for 5 years.",
        "Termination": "This Agreement shall terminate 2 years after the disclosure of information.",
        "Remedies": "Disclosing Party is entitled to equitable relief including injunctions."
    },
    "VENDOR_AGREEMENT": {
        "Indemnity": "Vendor shall indemnify Client against all claims arising from Vendor's negligence.",
        "Data_Protection": "Vendor shall process data in compliance with GDPR and SOX regulations.",
        "Termination": "Client may terminate with 30 days notice for convenience.",
        "Liability": "The total liability shall not exceed the total fees paid under this agreement."
    }
}

# ==========================================
# 2. DOCUMENT INGESTION (The Upgrade)
# ==========================================

def read_pdf(filename):
    """Extracts text from a PDF file."""
    text = ""
    try:
        with open(filename, 'rb') as file:
            reader = PyPDF2.PdfReader(file)
            for page in reader.pages:
                text += page.extract_text() + "\n"
    except Exception as e:
        print(f"Error reading PDF: {e}")
        return None
    return text

def read_word(filename):
    """Extracts text from a Word (.docx) file."""
    text = ""
    try:
        doc = docx.Document(filename)
        for para in doc.paragraphs:
            text += para.text + "\n"
    except Exception as e:
        print(f"Error reading Word file: {e}")
        return None
    return text

def read_text(filename):
    """Extracts text from a standard text file."""
    try:
        with open(filename, 'r', encoding='utf-8') as file:
            return file.read()
    except Exception as e:
        print(f"Error reading Text file: {e}")
        return None

def ingest_document(filename):
    """Smart function that picks the right reader."""
    if not os.path.exists(filename):
        print(f"ERROR: File '{filename}' not found.")
        return None

    ext = filename.lower().split('.')[-1]
    
    if ext == 'pdf':
        print(">> Detected PDF format.")
        return read_pdf(filename)
    elif ext == 'docx':
        print(">> Detected Word format.")
        return read_word(filename)
    elif ext == 'txt':
        print(">> Detected Text format.")
        return read_text(filename)
    else:
        print("ERROR: Unsupported file format. Use PDF, DOCX, or TXT.")
        return None

# ==========================================
# 3. ANALYSIS LOGIC
# ==========================================

def extract_clause(text, clause_name):
    # Regex looks for the Clause Name followed by text
    pattern = rf"{clause_name}[:\n](.*?)(?=\n\n|\Z|SECTION)"
    match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
    if match: return match.group(1).strip()
    return None

def calculate_confidence(text1, text2):
    if not text1: return 0.0
    return round(SequenceMatcher(None, text1, text2).ratio() * 100, 2)

def check_regulatory_compliance(text, category):
    risks = []
    if category == "VENDOR_AGREEMENT":
        if "GDPR" not in text and "SOX" not in text:
            risks.append("CRITICAL: Missing mandatory GDPR/SOX Compliance language.")
    return risks

def evaluate_risk(clause_name, extracted_text, standard_text):
    score = calculate_confidence(extracted_text, standard_text)
    is_missing = extracted_text is None
    
    if is_missing:
        if clause_name == "Termination":
            return "CRITICAL (ESCALATE)", "Missing Termination Clause."
        return "HIGH", "Clause missing."
    
    if score == 100.0: return "LOW", "Matches standard."
    elif score > 80.0: return "MEDIUM", "Minor deviation."
    elif score < 50.0: return "HIGH", "Significant deviation."
    else: return "MEDIUM", "Moderate deviation."

# ==========================================
# 4. MAIN USER INTERFACE
# ==========================================
def main():
    print("\n=== ENTERPRISE CONTRACT REVIEW SYSTEM (v6.0) ===")
    print("Supports: .pdf, .docx, .txt\n")
    
    # 1. Input File
    filename = input("Enter filename (e.g., contract.pdf): ").strip()
    
    # 2. Ingest
    print(f"\n...Reading file '{filename}'...")
    incoming_text = ingest_document(filename)
    
    if not incoming_text:
        return # Stop if read failed

    # 3. Select Category
    print("\nSelect Contract Type:")
    print("1. NDA")
    print("2. Vendor Agreement")
    choice = input("Enter selection (1 or 2): ")
    category = "NDA" if choice == "1" else "VENDOR_AGREEMENT"

    # 4. Analyze
    print(f"\n--- ANALYZING DOCUMENT RISKS ({category}) ---\n")
    active_standards = LIBRARY[category]
    gap_report = []
    
    # Regulatory Check
    reg_risks = check_regulatory_compliance(incoming_text, category)
    gap_report.extend(reg_risks)

    print(f"{'CLAUSE':<20} | {'SEVERITY':<20} | {'CONFIDENCE'} | {'STATUS'}")
    print("-" * 85)

    for clause, standard in active_standards.items():
        extracted = extract_clause(incoming_text, clause)
        severity, reason = evaluate_risk(clause, extracted, standard)
        score = calculate_confidence(extracted, standard)

        # Truncate output for clean display
        display_text = (extracted[:30] + '...') if extracted else "NOT FOUND"
        
        print(f"{clause:<20} | {severity:<20} | {score}%{'':<5} | {display_text}")
        
        if "LOW" not in severity:
            gap_report.append(f"[{severity}] {clause}: {reason}")

    # 5. Gap Analysis Report
    print("\n" + "="*85)
    print("FINAL GAP ANALYSIS REPORT")
    print("="*85)
    
    if not gap_report:
        print("No critical risks detected. Document aligns with standards.")
    else:
        for i, item in enumerate(gap_report, 1):
            print(f"{i}. {item}")

    print("\n[Disclaimer]: This system provides analysis only. Final decision remains with legal team.")

if _name_ == "_main_":
    main()
