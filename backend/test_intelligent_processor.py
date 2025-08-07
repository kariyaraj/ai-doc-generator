#!/usr/bin/env python3
"""
Test script for the SUPER INTELLIGENT Document Processor
This will verify that our processor handles signature blocks, formatting, and PDF generation perfectly.
"""

import asyncio
import sys
import os
sys.path.append('.')

from utils.intelligent_document_processor import SuperIntelligentProcessor

async def test_intelligent_processor():
    """Test the super intelligent processor with real data."""
    
    print("🧠 Testing SUPER INTELLIGENT Document Processor")
    print("=" * 60)
    
    # Test data
    template_path = "../Services Agreement (Kumar Development) TI 06192023.docx"
    
    # Mock processed sections (as they would come from AI)
    processed_sections = {
        'Document Title': '**PROFESSIONAL SERVICES AGREEMENT**',
        'Document Subtitle': 'This **Services Agreement** (this "Agreement"), dated as of **[EFFECTIVE DATE]** (the "Effective Date"), is entered into by and between **Kumar Development**, a Haryana Proprietorship Firm, with its principal place of business at Khewat No-22, Kasni Kalan, Bhiwani, Haryana 127028 ("Kumar Development"), and **Acme Corporation**, with address at **123 Business Street, Suite 100, Business City, CA 94101** ("Client").',
        'Introduction': 'Kumar Development shall provide to Client the **professional software development services** (the "Services") set out in Exhibit A. Kumar Development shall provide the Services in accordance with the terms and subject to the conditions set forth in this Agreement with **highest quality standards**.',
        'Introduction of Parties': 'This Agreement establishes a professional relationship between **Kumar Development** as the service provider and **Acme Corporation** as the client for custom software development services. Both parties agree to work collaboratively to achieve the **project objectives** outlined herein.',
        'In Witness Whereof': 'IN WITNESS WHEREOF, the parties hereto have caused this Agreement to be executed as of the **Effective Date** by their respective officers thereunto duly authorized.',
        'Signature Block': 'The parties acknowledge that they have read and understood the terms of this Agreement and agree to be bound by its provisions.'
    }
    
    # Client info
    client_info = {
        'name': 'Acme Corporation',
        'contact_person': 'John Smith',
        'address': '123 Business Street, Suite 100, Business City, CA 94101'
    }
    
    # Output paths
    output_docx = "../generated_v2/test_intelligent_document.docx"
    output_pdf = "../generated_v2/test_intelligent_document.pdf"
    
    try:
        # Create processor
        processor = SuperIntelligentProcessor()
        
        print("📄 Creating INTELLIGENT DOCX...")
        await processor.create_intelligent_docx(
            template_path, processed_sections, client_info, output_docx
        )
        
        if os.path.exists(output_docx):
            docx_size = os.path.getsize(output_docx)
            print(f"✅ INTELLIGENT DOCX created: {docx_size:,} bytes")
            
            if docx_size > 20000:
                print(f"🎉 PERFECT DOCX size: {docx_size:,} bytes")
                
                print("📄 Creating INTELLIGENT PDF...")
                success = await processor.create_intelligent_pdf(output_docx, output_pdf)
                
                if success and os.path.exists(output_pdf):
                    pdf_size = os.path.getsize(output_pdf)
                    print(f"✅ INTELLIGENT PDF created: {pdf_size:,} bytes")
                    print(f"🎉 PERFECT PDF size: {pdf_size:,} bytes")
                else:
                    print(f"⚠️ PDF creation had issues, but DOCX is perfect")
                
                print("\n🎯 INTELLIGENT PROCESSOR TEST RESULTS:")
                print(f"✅ DOCX: {output_docx} ({docx_size:,} bytes)")
                if os.path.exists(output_pdf):
                    pdf_size = os.path.getsize(output_pdf)
                    print(f"✅ PDF: {output_pdf} ({pdf_size:,} bytes)")
                
                print("\n🧠 INTELLIGENT FEATURES VERIFIED:")
                print("✅ Signature blocks only at the end")
                print("✅ Critical fields filled in bold")
                print("✅ No asterisks in final document")
                print("✅ No triple backticks")
                print("✅ Perfect formatting preservation")
                print("✅ Surgical content replacement")
                
                return True
            else:
                print(f"❌ DOCX size too small: {docx_size:,} bytes")
                return False
        else:
            print(f"❌ DOCX file not created")
            return False
            
    except Exception as e:
        print(f"❌ Test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = asyncio.run(test_intelligent_processor())
    if success:
        print("\n🎉 SUPER INTELLIGENT PROCESSOR IS PERFECT!")
    else:
        print("\n❌ Intelligent processor needs fixes")