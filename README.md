
# File Format Converter

A powerful command-line tool for batch file format conversion with support for PDFs, documents, images, and more. Built for Windows 10/11 with Docker support for cross-platform use.

## Features

- **PDF Conversions**: PDF ↔ DOCX, PDF ↔ TXT, PDF ↔ Images
- **Image to PDF**: Convert JPG/PNG to PDF
- **Document Conversions**: DOCX/DOC → PDF, HTML → PDF, TXT → PDF
- **PDF Utilities**: Merge, split, and extract pages from PDFs
- **OCR Support**: Convert scanned PDFs to editable/searchable PDFs
- **Batch Processing**: Process entire folders at once
- **Destination Folder**: Choose where outputs are saved
- **PDF Validation**: Automatically detects and reports corrupt/password-protected PDFs

## Advanced Features

### Page Range Syntax
Use commas and hyphens to specify pages:
- `1-5` - Pages 1 through 5
- `3,7,9` - Pages 3, 7, and 9
- `1-3,7,10-15` - Pages 1-3, 7, and 10-15

### Batch Processing
- Drop a folder path instead of a file path
- Script finds all matching files automatically
- Mismatched file types trigger a warning with skip/abort options
- Progress shown as `[3/10] filename.pdf`
- Summary displayed at end: `5 succeeded, 0 failed`

### PDF Validation
Corrupt or problematic PDFs are detected before processing:
- **Corrupted files**: Clear error message with details
- **Password-protected**: Warns that password must be removed first
- **Truncated files**: Detects incomplete downloads
- **Empty PDFs**: Catches zero-page documents
- **In batches**: Corrupt files are skipped, others continue


---

## Installation

### Windows (Native)

#### Prerequisites
- Python 3.8 or higher
- Microsoft Word (for option 2 only)

#### Step 1: Install Python Dependencies
		pip install -r reqiurements.txt

#### Step 2: Install System Tools

**Poppler** (for option 3 - PDF → Images):
1. Download from [poppler-windows releases](https://github.com/oschwartz10612/poppler-windows/releases)
2. Extract to `C:\poppler`
3. Add `C:\poppler\Library\bin` to your system PATH

**Tesseract** (for option 8 - OCR):
1. Download installer from [Tesseract Wiki](https://github.com/UB-Mannheim/tesseract/wiki)
2. Run installer and tick "Add to PATH"
3. Default install: `C:\Program Files\Tesseract-OCR`

#### Step 3: Run
		python file_converter.py

---

### Docker (Linux/macOS/Windows)

#### Prerequisites
- Docker installed and running

#### Build the Image
```bash
docker build -t file-converter .
```

#### Run the Container
		docker run -it --rm \ 
			-v "$(pwd)/input:/app/input" \ 
			-v "$(pwd)/output:/app/output" \ 
			file-converter


**Windows PowerShell:**
		docker run -it --rm `
			  -v "${PWD}/input:/app/input" `
			  -v "${PWD}/output:/app/output" `
			  file-converter



---

## Usage

### Basic Workflow
1. Run the script: `python file_converter.py`
2. Select an option (1-11)
3. Enter file path or folder path
   - **Single file**: Drag and drop the file, or paste the path
   - **Folder**: Enter folder path to batch-convert all matching files
4. Choose destination folder (or press Enter for same folder as source)
5. Conversion runs automatically

### Docker Workflow
1. Place files to convert in `./input/` folder
2. When prompted for file path, enter `/app/input/yourfile.pdf`
3. When prompted for destination, enter `/app/output`
4. Converted files appear in `./output/` folder

⚠️ **Docker Limitation**: Option 2 (DOCX/DOC → PDF) requires Microsoft Word and will NOT work in Docker. Use native Windows installation for this feature.


---

## Requirements

### Python Dependencies
See `requirements.txt`:
```
pdf2docx
pdfplumber
python-docx
reportlab
weasyprint
pillow
pdf2image
ocrmypdf
pypdf
```

### System Requirements
- **Windows**: 10 or 11
- **Python**: 3.8+
- **Disk Space**: ~500MB for dependencies
- **Optional**: Microsoft Word (for option 2 only)

---

## Troubleshooting

### "Poppler not found"
- Download from [poppler-windows](https://github.com/oschwartz10612/poppler-windows/releases)
- Extract and add `bin` folder to PATH
- Restart terminal/script

### "Tesseract not found"
- Install from [Tesseract Wiki](https://github.com/UB-Mannheim/tesseract/wiki)
- Ensure "Add to PATH" was checked during install
- Restart terminal/script

### "Microsoft Word not found"
- Option 2 requires a licensed copy of Word installed
- Word must be properly activated
- Alternative: Use LibreOffice (requires script modification)

### "PDF is password-protected"
- Remove password using Adobe Acrobat or online tools
- Then retry conversion

### Conversion fails on specific PDF
- Try option 8 (OCR) first if it's a scanned document
- Some PDFs have complex formatting that may not convert perfectly
- Check if the PDF is corrupt using option 9-11 (they validate first)

---
## License

This project is provided as-is for personal and commercial use.

---
## Contributing

Suggestions and improvements welcome! Feel free to fork and submit pull requests.

---
## Credits

Built with:
- [pdf2docx](https://github.com/dothinking/pdf2docx) - PDF to DOCX conversion
- [pdfplumber](https://github.com/jsvine/pdfplumber) - PDF text extraction
- [python-docx](https://github.com/python-openxml/python-docx) - DOCX manipulation
- [ReportLab](https://www.reportlab.com/) - PDF generation
- [WeasyPrint](https://weasyprint.org/) - HTML to PDF
- [Pillow](https://python-pillow.org/) - Image processing
- [pdf2image](https://github.com/Belval/pdf2image) - PDF to image conversion
- [OCRmyPDF](https://github.com/ocrmypdf/OCRmyPDF) - OCR processing
- [pypdf](https://github.com/py-pdf/pypdf) - PDF manipulation