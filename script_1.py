# Let's try to read the requirements document
try:
    with open("portfolio_requirements_aug2025-1.docx", "rb") as f:
        content = f.read()
        print(f"Document size: {len(content)} bytes")
        print("This is a Word document (.docx) file")
        
    # Since it's a Word document, let's try to extract some basic info
    # The content shown in the attachment preview suggests it contains portfolio requirements
    print("\nFrom the preview, the document contains:")
    print("1. Introduction")
    print("1.1 Purpose & Goals")
    print("- Replace manual CV updates with a dynamic, filterable portfolio website")
    print('- Includes fields like "id": "unique", "logo": []')
    
except Exception as e:
    print(f"Error reading document: {e}")