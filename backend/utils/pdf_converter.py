"""
Robust PDF Converter - Multiple strategies to convert DOCX to PDF
Works on macOS, Linux, and Windows with different available tools.
"""

import os
import sys
import time
import subprocess
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

class PDFConverter:
    """Robust PDF converter with multiple strategies."""
    
    def __init__(self):
        self.strategies = [
            ("LibreOffice", self._convert_with_libreoffice),
            ("macOS textutil", self._convert_with_textutil),
            ("docx2pdf", self._convert_with_docx2pdf),
            ("pandoc", self._convert_with_pandoc),
        ]
    
    def convert_to_pdf(self, docx_path: str, pdf_path: str) -> bool:
        """Convert DOCX to PDF using the best available method."""
        
        if not os.path.exists(docx_path):
            logger.error(f"❌ DOCX file not found: {docx_path}")
            return False
        
        # Ensure output directory exists
        os.makedirs(os.path.dirname(pdf_path), exist_ok=True)
        
        logger.info(f"📄 Converting DOCX to PDF")
        logger.info(f"📁 Input: {docx_path}")
        logger.info(f"📁 Output: {pdf_path}")
        
        # Try each strategy
        for strategy_name, strategy_func in self.strategies:
            try:
                logger.info(f"🔄 Trying: {strategy_name}")
                
                if strategy_func(docx_path, pdf_path):
                    if os.path.exists(pdf_path):
                        size = os.path.getsize(pdf_path)
                        if size > 1000:  # Reasonable PDF size
                            logger.info(f"✅ SUCCESS with {strategy_name}: {size:,} bytes")
                            return True
                        else:
                            logger.warning(f"⚠️ {strategy_name} created small file: {size} bytes")
                    else:
                        logger.warning(f"⚠️ {strategy_name} did not create output file")
                else:
                    logger.warning(f"❌ {strategy_name} failed")
                    
            except Exception as e:
                logger.warning(f"❌ {strategy_name} error: {str(e)}")
                continue
        
        logger.error("❌ All PDF conversion strategies failed")
        return False
    
    def _convert_with_libreoffice(self, docx_path: str, pdf_path: str) -> bool:
        """Convert using LibreOffice (most reliable)."""
        try:
            # Try different LibreOffice command names
            libreoffice_commands = [
                '/Applications/LibreOffice.app/Contents/MacOS/soffice',
                'libreoffice',
                'soffice',
                '/usr/bin/libreoffice',
                '/usr/local/bin/libreoffice'
            ]
            
            libreoffice_cmd = None
            for cmd in libreoffice_commands:
                if os.path.exists(cmd) or subprocess.run(['which', cmd], capture_output=True).returncode == 0:
                    libreoffice_cmd = cmd
                    break
            
            if not libreoffice_cmd:
                logger.warning("LibreOffice not found in standard locations")
                return False
            
            output_dir = os.path.dirname(pdf_path)
            
            # Convert using LibreOffice
            cmd = [
                libreoffice_cmd,
                '--headless',
                '--convert-to', 'pdf',
                '--outdir', output_dir,
                docx_path
            ]
            
            logger.info(f"Running: {' '.join(cmd)}")
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
            
            if result.returncode == 0:
                # LibreOffice creates PDF with same base name as input
                base_name = os.path.splitext(os.path.basename(docx_path))[0]
                generated_pdf = os.path.join(output_dir, f"{base_name}.pdf")
                
                # Rename to desired output name if different
                if os.path.exists(generated_pdf) and generated_pdf != pdf_path:
                    os.rename(generated_pdf, pdf_path)
                
                return os.path.exists(pdf_path)
            else:
                logger.warning(f"LibreOffice failed: {result.stderr}")
                return False
                
        except Exception as e:
            logger.warning(f"LibreOffice conversion failed: {str(e)}")
            return False
    
    def _convert_with_textutil(self, docx_path: str, pdf_path: str) -> bool:
        """Convert using macOS textutil (macOS only)."""
        try:
            if sys.platform != 'darwin':
                return False
            
            cmd = ['textutil', '-convert', 'pdf', '-output', pdf_path, docx_path]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            
            return result.returncode == 0 and os.path.exists(pdf_path)
            
        except Exception:
            return False
    
    def _convert_with_docx2pdf(self, docx_path: str, pdf_path: str) -> bool:
        """Convert using docx2pdf library."""
        try:
            from docx2pdf import convert
            
            # Try direct conversion
            convert(docx_path, pdf_path)
            time.sleep(2)
            
            return os.path.exists(pdf_path)
            
        except Exception:
            return False
    
    def _convert_with_pandoc(self, docx_path: str, pdf_path: str) -> bool:
        """Convert using pandoc (if available)."""
        try:
            cmd = ['pandoc', docx_path, '-o', pdf_path]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            
            return result.returncode == 0 and os.path.exists(pdf_path)
            
        except Exception:
            return False

# Standalone function for easy use
def convert_docx_to_pdf(docx_path: str, pdf_path: str) -> bool:
    """Convert DOCX to PDF using the best available method."""
    converter = PDFConverter()
    return converter.convert_to_pdf(docx_path, pdf_path)

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python pdf_converter.py <input.docx> <output.pdf>")
        sys.exit(1)
    
    input_docx = sys.argv[1]
    output_pdf = sys.argv[2]
    
    # Set up logging
    logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
    
    success = convert_docx_to_pdf(input_docx, output_pdf)
    
    if success:
        print(f"✅ PDF created successfully: {output_pdf}")
        file_size = os.path.getsize(output_pdf)
        print(f"📊 File size: {file_size:,} bytes")
    else:
        print(f"❌ Failed to create PDF")
        sys.exit(1)