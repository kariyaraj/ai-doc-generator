#!/usr/bin/env python3
"""
Perfect PDF Creator - Creates PDFs from DOCX files with multiple strategies
"""

import os
import sys
import time
import subprocess

def create_perfect_pdf(docx_path, pdf_path):
    """Create PDF using multiple strategies."""
    
    print(f"📄 Creating PDF from: {docx_path}")
    print(f"📄 Output PDF: {pdf_path}")
    
    # Ensure output directory exists
    os.makedirs(os.path.dirname(pdf_path), exist_ok=True)
    
    strategies = [
        ("Direct docx2pdf", create_pdf_direct),
        ("Subprocess docx2pdf", create_pdf_subprocess),
        ("LibreOffice", create_pdf_libreoffice),
        ("Preview (macOS)", create_pdf_preview)
    ]
    
    for strategy_name, strategy_func in strategies:
        try:
            print(f"\n🔄 Trying: {strategy_name}")
            if strategy_func(docx_path, pdf_path):
                size = os.path.getsize(pdf_path)
                print(f"✅ SUCCESS with {strategy_name}: {size:,} bytes")
                return True
            else:
                print(f"❌ {strategy_name} failed")
        except Exception as e:
            print(f"❌ {strategy_name} error: {e}")
    
    print("❌ All PDF creation strategies failed")
    return False

def create_pdf_direct(docx_path, pdf_path):
    """Direct docx2pdf conversion."""
    try:
        from docx2pdf import convert
        convert(docx_path, pdf_path)
        time.sleep(3)
        return os.path.exists(pdf_path) and os.path.getsize(pdf_path) > 1000
    except Exception:
        return False

def create_pdf_subprocess(docx_path, pdf_path):
    """Subprocess docx2pdf conversion."""
    try:
        cmd = ['python3', '-c', f'''
import sys
import os
try:
    from docx2pdf import convert
    convert(r"{docx_path}", r"{pdf_path}")
    print("SUCCESS")
except Exception as e:
    print(f"ERROR: {{e}}")
    sys.exit(1)
''']
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        return result.returncode == 0 and os.path.exists(pdf_path)
    except Exception:
        return False

def create_pdf_libreoffice(docx_path, pdf_path):
    """LibreOffice conversion."""
    try:
        outdir = os.path.dirname(pdf_path)
        cmd = ['libreoffice', '--headless', '--convert-to', 'pdf', '--outdir', outdir, docx_path]
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        
        # LibreOffice creates with base name
        base_name = os.path.splitext(os.path.basename(docx_path))[0]
        generated_pdf = os.path.join(outdir, f"{base_name}.pdf")
        
        if os.path.exists(generated_pdf):
            if generated_pdf != pdf_path:
                os.rename(generated_pdf, pdf_path)
            return True
        return False
    except Exception:
        return False

def create_pdf_preview(docx_path, pdf_path):
    """macOS Preview conversion."""
    try:
        # This requires macOS and may not work in all environments
        cmd = ['textutil', '-convert', 'pdf', '-output', pdf_path, docx_path]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        return result.returncode == 0 and os.path.exists(pdf_path)
    except Exception:
        return False

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python3 create_perfect_pdf.py <docx_file> <pdf_file>")
        sys.exit(1)
    
    docx_file = sys.argv[1]
    pdf_file = sys.argv[2]
    
    if not os.path.exists(docx_file):
        print(f"❌ DOCX file not found: {docx_file}")
        sys.exit(1)
    
    success = create_perfect_pdf(docx_file, pdf_file)
    if success:
        print(f"\n🎉 PERFECT PDF CREATED: {pdf_file}")
    else:
        print(f"\n❌ PDF CREATION FAILED")
        sys.exit(1)