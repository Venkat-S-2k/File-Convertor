import os
import sys
import re

# Enable ANSI colour codes on Windows 10/11
os.system("color")

RESET  = "\033[0m";  BOLD   = "\033[1m";  CYAN  = "\033[96m"
GREEN  = "\033[92m"; YELLOW = "\033[93m"; RED   = "\033[91m"
GREY   = "\033[90m"

def c(text, col): return f"{col}{text}{RESET}"
def ok(msg):      print(c(f"\n  OK  {msg}", GREEN))
def err(msg):     print(c(f"\n  ERR {msg}", RED))
def warn(msg):    print(c(f"\n  !   {msg}", YELLOW))


# ── Menu ──────────────────────────────────────────────────────────────────────

MENU = {
    "1":  ("PDF  ->  DOCX",            ".pdf",              ".docx"),
    "2":  ("DOCX / DOC  ->  PDF",      ".docx / .doc",      ".pdf"),
    "3":  ("PDF  ->  JPG / PNG",       ".pdf",              "(images)"),
    "4":  ("JPG / PNG  ->  PDF",       ".jpg / .png",       ".pdf"),
    "5":  ("PDF  ->  TXT",             ".pdf",              ".txt"),
    "6":  ("TXT  ->  PDF",             ".txt",              ".pdf"),
    "7":  ("HTML  ->  PDF",            ".html / .htm",      ".pdf"),
    "8":  ("Scanned PDF  ->  OCR PDF", ".pdf",              "_ocr.pdf"),
    "9":  ("Merge PDFs",               ".pdf",              ".pdf"),
    "10": ("Split PDF by pages",       ".pdf",              "(parts)"),
    "11": ("Extract pages from PDF",   ".pdf",              ".pdf"),
}

def print_menu():
    try:
        tw = os.get_terminal_size().columns
    except OSError:
        tw = 80

    def cline(text, col=""):
        visible = re.sub(r"\033\[[0-9;]*m", "", text)
        pad = max(0, (tw - len(visible)) // 2)
        return " " * pad + (c(text, col) if col else text)

    BORDER  = "+===========================================+"
    TITLE   = "|       FILE FORMAT CONVERTER  v1.0        |"
    DIVIDER = "+--------------------------------------------------+"

    print()
    print(cline(BORDER, CYAN))
    print(cline(TITLE,  CYAN))
    print(cline(BORDER, CYAN))
    print()
    print(cline(DIVIDER, GREY))
    for num, (label, src_ext, _) in MENU.items():
        row = f"|  {num.rjust(2)}.  {label:<34s}  {src_ext:<16s}|"
        pad = max(0, (tw - len(row)) // 2)
        prefix = " " * pad + c("|  ", GREY)
        num_s  = c(num.rjust(2), YELLOW)
        lbl_s  = c(f"{label:<34s}", BOLD)
        ext_s  = c(f"{src_ext:<16s}", GREY)
        print(f"{prefix}{num_s}.  {lbl_s}  {ext_s}{c('|', GREY)}")
    print(cline(DIVIDER, GREY))
    pad = max(0, (tw - 6) // 2)
    print(f"\n{' ' * pad}{c('q', YELLOW)}.  Quit\n")


# ── Input helpers ─────────────────────────────────────────────────────────────

def ask_option() -> str:
    valid = set(MENU.keys()) | {"q"}
    while True:
        ch = input(c("  Enter option (1-11 or q): ", CYAN)).strip()
        if ch in valid:
            return ch
        err(f"'{ch}' is not a valid choice. Enter a number 1-11 or q.")

def normalise_path(raw: str) -> str:
    return raw.strip().strip('"').strip("'")

def derive_output(src: str, new_ext: str, dest_dir: str = None) -> str:
    base   = os.path.splitext(os.path.basename(src))[0]
    folder = dest_dir if dest_dir else os.path.dirname(src)
    return os.path.join(folder, base + new_ext)

def ask_destination(default_dir: str) -> str:
    print(c(f"\n  Destination folder (press Enter for same as source):", GREY))
    print(c(f"  Default: {default_dir}", GREY))
    while True:
        raw  = input(c("  Dest:   ", CYAN))
        path = normalise_path(raw)
        if not path:
            return default_dir
        if os.path.isdir(path):
            return os.path.abspath(path)
        warn(f"Folder does not exist: {path}")
        ans = input(c("     Create it? (y/N): ", CYAN)).strip().lower()
        if ans == "y":
            try:
                os.makedirs(path, exist_ok=True)
                ok(f"Created folder -> {path}")
                return os.path.abspath(path)
            except Exception as exc:
                err(f"Could not create folder: {exc}")

def collect_files(expected_exts: list[str]) -> list[str] | None:
    ext_display = "  /  ".join(expected_exts)
    print(c(f"\n  Expected file type : {ext_display}", GREY))
    print(c("  Enter a FOLDER path to batch-convert all matching files,", GREY))
    print(c("  or a single FILE path to convert just one.", GREY))
    print(c("  Tip: drag-and-drop onto this window then press Enter.", GREY))
    print(c("  Type 'c' to cancel.\n", GREY))

    while True:
        raw  = input(c("  Path: ", CYAN))
        path = normalise_path(raw)

        if path.lower() == "c":
            return None
        if not path:
            err("No path entered."); continue

        if os.path.isfile(path):
            ext = os.path.splitext(path)[1].lower()
            if ext not in expected_exts:
                warn(f"'{os.path.basename(path)}' has extension '{ext}', expected {expected_exts}.")
                ans = input(c("     (s) Skip  |  (p) Process anyway  |  (c) Cancel: ", CYAN)).strip().lower()
                if ans == "c": return None
                if ans == "s": return []
            return [os.path.abspath(path)]

        if os.path.isdir(path):
            all_files  = [f for f in os.listdir(path)
                          if os.path.isfile(os.path.join(path, f))]
            matched    = [os.path.join(path, f) for f in all_files
                          if os.path.splitext(f)[1].lower() in expected_exts]
            mismatched = [f for f in all_files
                          if os.path.splitext(f)[1].lower() not in expected_exts
                          and not f.startswith(".")]

            if not matched and not mismatched:
                err(f"Folder is empty: {path}"); continue
            if matched:
                print(c(f"\n  Found {len(matched)} matching file(s):", GREY))
                for f in matched:
                    print(c(f"    {os.path.basename(f)}", BOLD))
            if mismatched:
                warn(f"{len(mismatched)} file(s) in the folder do NOT match {expected_exts}:")
                for f in mismatched:
                    print(c(f"    {f}", GREY))
                ans = input(c("\n     (s) Skip them and continue  |  (a) Abort: ", CYAN)).strip().lower()
                if ans == "a":
                    return None
            if not matched:
                err("No matching files remain after skipping mismatches.")
                continue
            return [os.path.abspath(f) for f in matched]

        err(f"Path not found:\n     {path}")


# ── PDF validator ────────────────────────────────────────────────────────────

def validate_pdf(path: str) -> bool:
    """
    Try to open the PDF with pypdf before passing it to any converter.
    Returns True if the file looks valid, False otherwise.
    Prints a clear human-readable error on failure.
    """
    try:
        from pypdf import PdfReader
        from pypdf.errors import PdfReadError
    except ImportError:
        # pypdf not installed — skip validation silently
        return True

    try:
        reader = PdfReader(path)

        # Encrypted / password-protected
        if reader.is_encrypted:
            err(
                f"'{os.path.basename(path)}' is password-protected.\n"
                "     Remove the password first before converting."
            )
            return False

        # Empty — technically valid PDF but nothing to process
        if len(reader.pages) == 0:
            err(
                f"'{os.path.basename(path)}' has no pages.\n"
                "     The file may be empty or severely corrupted."
            )
            return False

        return True

    except PdfReadError as exc:
        err(
            f"'{os.path.basename(path)}' is corrupted or not a valid PDF.\n"
            f"     Detail: {exc}"
        )
        return False
    except Exception as exc:
        msg = str(exc).lower()
        if "eof" in msg or "truncat" in msg or "unexpected" in msg:
            err(
                f"'{os.path.basename(path)}' appears incomplete or truncated.\n"
                "     The file may not have finished downloading or was cut off."
            )
        elif "encrypt" in msg or "password" in msg:
            err(
                f"'{os.path.basename(path)}' is password-protected.\n"
                "     Remove the password first before converting."
            )
        else:
            err(
                f"'{os.path.basename(path)}' could not be read.\n"
                f"     Detail: {exc}"
            )
        return False


# ── Page range parser ─────────────────────────────────────────────────────────

def parse_page_ranges(raw: str, total_pages: int) -> list[int] | None:
    """
    Parse a string like "1-3, 5, 7-10" into a sorted list of 0-based page indices.
    Returns None if the input is invalid.
    User-facing page numbers are 1-based.
    """
    indices = set()
    parts   = raw.replace(" ", "").split(",")
    for part in parts:
        if not part:
            continue
        if "-" in part:
            bounds = part.split("-")
            if len(bounds) != 2 or not bounds[0].isdigit() or not bounds[1].isdigit():
                err(f"Invalid range: '{part}'. Use format like 1-5.")
                return None
            lo, hi = int(bounds[0]), int(bounds[1])
            if lo < 1 or hi > total_pages or lo > hi:
                err(f"Range {lo}-{hi} is out of bounds (document has {total_pages} pages).")
                return None
            indices.update(range(lo - 1, hi))   # convert to 0-based
        elif part.isdigit():
            pg = int(part)
            if pg < 1 or pg > total_pages:
                err(f"Page {pg} is out of bounds (document has {total_pages} pages).")
                return None
            indices.add(pg - 1)
        else:
            err(f"Could not parse '{part}'. Use numbers and ranges like: 1-3, 5, 7-10")
            return None
    return sorted(indices)

def ask_page_ranges(total_pages: int, prompt: str) -> list[int] | None:
    print(c(f"  Document has {total_pages} page(s).", GREY))
    print(c(f"  Use format: 1-3, 5, 7-10  (1-based page numbers)", GREY))
    while True:
        raw = input(c(f"  {prompt}: ", CYAN)).strip()
        if not raw:
            err("No pages entered."); continue
        result = parse_page_ranges(raw, total_pages)
        if result is not None:
            return result


# ── Converters (options 1-12) ─────────────────────────────────────────────────

def pdf_to_docx(src: str, dest_dir: str):
    from pdf2docx import Converter
    dst = derive_output(src, ".docx", dest_dir)
    cv  = Converter(src)
    cv.convert(dst)
    cv.close()
    ok(f"Saved -> {dst}")

def pdf_to_txt(src: str, dest_dir: str):
    import pdfplumber
    dst = derive_output(src, ".txt", dest_dir)
    with pdfplumber.open(src) as pdf:
        text = "\n\n".join((p.extract_text() or "") for p in pdf.pages)
    with open(dst, "w", encoding="utf-8") as f:
        f.write(text)
    ok(f"Saved -> {dst}")

def txt_to_docx(src: str, dest_dir: str):
    from docx import Document
    dst = derive_output(src, ".docx", dest_dir)
    with open(src, "r", encoding="utf-8", errors="replace") as f:
        lines = f.readlines()
    doc = Document()
    for line in lines:
        doc.add_paragraph(line.rstrip())
    doc.save(dst)
    ok(f"Saved -> {dst}")

def txt_to_pdf(src: str, dest_dir: str):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib.units import mm
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer
    dst = derive_output(src, ".pdf", dest_dir)
    with open(src, "r", encoding="utf-8", errors="replace") as f:
        content = f.read()
    doc = SimpleDocTemplate(dst, pagesize=A4,
                            leftMargin=20*mm, rightMargin=20*mm,
                            topMargin=20*mm, bottomMargin=20*mm)
    styles = getSampleStyleSheet()
    story  = []
    for line in content.splitlines():
        story.append(Paragraph(line or "&nbsp;", styles["Normal"]))
        story.append(Spacer(1, 2))
    doc.build(story)
    ok(f"Saved -> {dst}")

def xlsx_to_csv(src: str, dest_dir: str):
    import pandas as pd
    xl     = pd.ExcelFile(src)
    base   = os.path.splitext(os.path.basename(src))[0]
    folder = dest_dir if dest_dir else os.path.dirname(src)
    for sheet in xl.sheet_names:
        df   = xl.parse(sheet)
        safe = "".join(ch for ch in sheet if ch not in r'\/:*?"<>|')
        name = f"{base}_{safe}.csv" if len(xl.sheet_names) > 1 else f"{base}.csv"
        dst  = os.path.join(folder, name)
        df.to_csv(dst, index=False, encoding="utf-8-sig")
        ok(f"Sheet '{sheet}' -> {dst}")

def csv_to_xlsx(src: str, dest_dir: str):
    import pandas as pd
    dst = derive_output(src, ".xlsx", dest_dir)
    df  = pd.read_csv(src, encoding="utf-8-sig")
    df.to_excel(dst, index=False)
    ok(f"Saved -> {dst}")

def html_to_pdf(src: str, dest_dir: str):
    import weasyprint
    dst = derive_output(src, ".pdf", dest_dir)
    weasyprint.HTML(filename=src).write_pdf(dst)
    ok(f"Saved -> {dst}")

def images_to_pdf(src: str, dest_dir: str):
    from PIL import Image
    dst = derive_output(src, ".pdf", dest_dir)
    img = Image.open(src).convert("RGB")
    img.save(dst, "PDF")
    ok(f"Saved -> {dst}")

def pdf_to_images(src: str, fmt: str, dpi: int, dest_dir: str):
    from pdf2image import convert_from_path
    try:
        pages = convert_from_path(src, dpi=dpi)
    except Exception as exc:
        if "poppler" in str(exc).lower() or "pdftoppm" in str(exc).lower():
            err(
                "Poppler not found.\n"
                "     1. Download from https://github.com/oschwartz10612/poppler-windows/releases\n"
                "     2. Extract to e.g. C:\\poppler\n"
                "     3. Add C:\\poppler\\Library\\bin to your system PATH\n"
                "     4. Restart this script."
            )
        else:
            err(str(exc))
        return
    folder = dest_dir if dest_dir else os.path.dirname(src)
    base   = os.path.splitext(os.path.basename(src))[0]
    for i, page in enumerate(pages, 1):
        dst = os.path.join(folder, f"{base}_page{i:03d}.{fmt}")
        page.save(dst, "JPEG" if fmt == "jpg" else "PNG")
        print(c(f"    Page {i}/{len(pages)} -> {dst}", GREY))
    ok(f"Done  {len(pages)} image(s) saved to {folder}")

def scanned_pdf_to_ocr(src: str, dest_dir: str):
    import ocrmypdf
    dst = derive_output(src, "_ocr.pdf", dest_dir)
    try:
        result = ocrmypdf.ocr(src, dst, deskew=True, skip_text=True, output_type="pdfa")
    except Exception as exc:
        if "tesseract" in str(exc).lower():
            err(
                "Tesseract not found.\n"
                "     1. Download installer from https://github.com/UB-Mannheim/tesseract/wiki\n"
                "     2. Run the installer and tick 'Add to PATH'\n"
                "     3. Restart this script."
            )
        else:
            err(str(exc))
        return
    if result == ocrmypdf.ExitCode.ok:
        ok(f"Saved -> {dst}")
    else:
        err(f"OCR finished with exit code: {result}")

def docx_to_pdf(src: str, dest_dir: str):
    try:
        from docx2pdf import convert
    except ImportError:
        err("Missing 'docx2pdf'. Install with: pip install docx2pdf")
        return
    dst = derive_output(src, ".pdf", dest_dir)
    try:
        convert(src, dst)
    except Exception as exc:
        if "word" in str(exc).lower() or "com" in str(exc).lower() or "dispatch" in str(exc).lower():
            err(
                "Microsoft Word not found or not accessible.\n"
                "     Options 11 and 12 require a licensed copy of Microsoft Word\n"
                "     to be installed on this machine."
            )
        else:
            err(str(exc))
        return
    ok(f"Saved -> {dst}")

def docx_to_txt(src: str, dest_dir: str):
    ext      = os.path.splitext(src)[1].lower()
    orig_src = src
    cleanup_tmp = False

    if ext == ".doc":
        try:
            import win32com.client as win32
        except ImportError:
            err("Missing 'pywin32'. Install with: pip install pywin32")
            return
        try:
            word         = win32.Dispatch("Word.Application")
            word.Visible = False
            doc_com      = word.Documents.Open(src)
            tmp          = derive_output(src, "_tmp.docx")
            doc_com.SaveAs2(tmp, FileFormat=16)
            doc_com.Close()
            word.Quit()
            src         = tmp
            cleanup_tmp = True
        except Exception as exc:
            err(f"Could not open .doc via Word COM: {exc}")
            return

    try:
        from docx import Document
        doc  = Document(src)
        text = "\n".join(p.text for p in doc.paragraphs)
    finally:
        if cleanup_tmp and os.path.exists(src):
            os.remove(src)

    dst = derive_output(orig_src, ".txt", dest_dir)
    with open(dst, "w", encoding="utf-8") as f:
        f.write(text)
    ok(f"Saved -> {dst}")


# ── PDF utilities (options 13-15) ─────────────────────────────────────────────

def merge_pdfs(dest_dir: str):
    """
    Option 13 – Merge multiple PDFs into one.
    User enters PDF paths one by one, or a folder of PDFs.
    """
    from pypdf import PdfWriter

    print(c("\n  Add PDFs to merge. Enter file paths one by one.", GREY))
    print(c("  Or enter a FOLDER path to add all PDFs in it (sorted by name).", GREY))
    print(c("  Type 'd' when done, 'c' to cancel.\n", GREY))

    collected = []
    while True:
        raw  = input(c(f"  Add file/folder [{len(collected)} added, 'd'=done, 'c'=cancel]: ", CYAN))
        path = normalise_path(raw)

        if path.lower() == "c":
            print(c("  Cancelled.", YELLOW)); return
        if path.lower() == "d":
            if len(collected) < 2:
                warn("Need at least 2 PDFs to merge."); continue
            break
        if not path:
            continue

        if os.path.isfile(path):
            if os.path.splitext(path)[1].lower() != ".pdf":
                warn(f"'{os.path.basename(path)}' is not a PDF — skipped.")
            elif not validate_pdf(os.path.abspath(path)):
                warn(f"'{os.path.basename(path)}' skipped due to validation failure.")
            else:
                collected.append(os.path.abspath(path))
                print(c(f"    Added: {os.path.basename(path)}", GREY))

        elif os.path.isdir(path):
            pdfs = sorted([
                os.path.join(path, f) for f in os.listdir(path)
                if f.lower().endswith(".pdf") and os.path.isfile(os.path.join(path, f))
            ])
            if not pdfs:
                warn(f"No PDFs found in folder: {path}")
            else:
                collected.extend(pdfs)
                print(c(f"    Added {len(pdfs)} PDF(s) from folder.", GREY))
        else:
            err(f"Path not found: {path}")

    # Show merge order and allow reordering
    print(c("\n  Merge order:", GREY))
    for i, f in enumerate(collected, 1):
        print(f"    {c(str(i), YELLOW)}.  {os.path.basename(f)}")

    reorder = input(c("\n  Reorder? Enter new order as comma-separated numbers (or Enter to keep): ", CYAN)).strip()
    if reorder:
        try:
            order = [int(x.strip()) - 1 for x in reorder.split(",")]
            if sorted(order) != list(range(len(collected))):
                raise ValueError
            collected = [collected[i] for i in order]
            print(c("  New order applied.", GREY))
        except (ValueError, IndexError):
            warn("Invalid order input — keeping original order.")

    # Output filename
    out_name = input(c("\n  Output filename (without .pdf, press Enter for 'merged'): ", CYAN)).strip()
    if not out_name:
        out_name = "merged"
    # Strip illegal Windows filename chars
    out_name = "".join(ch for ch in out_name if ch not in r'\/:*?"<>|')
    dst = os.path.join(dest_dir, out_name + ".pdf")

    print(c(f"\n  Merging {len(collected)} file(s) ...", GREY))
    writer = PdfWriter()
    for f in collected:
        writer.append(f)
    with open(dst, "wb") as out:
        writer.write(out)
    ok(f"Saved -> {dst}  ({len(collected)} files merged)")


def split_pdf(src: str, dest_dir: str):
    """
    Option 14 – Split a PDF into multiple files by page ranges.
    Each range becomes a separate output PDF.
    """
    from pypdf import PdfReader, PdfWriter

    reader      = PdfReader(src)
    total_pages = len(reader.pages)
    base        = os.path.splitext(os.path.basename(src))[0]

    print(c(f"\n  Document has {total_pages} page(s).", GREY))
    print(c("  Define each split part as a page range.", GREY))
    print(c("  Example: first enter '1-5', then '6-10', then '11-20' etc.", GREY))
    print(c("  Type 'd' when done adding parts, 'c' to cancel.\n", GREY))

    parts = []
    while True:
        raw = input(c(f"  Part {len(parts)+1} range ['d'=done, 'c'=cancel]: ", CYAN)).strip()
        if raw.lower() == "c":
            print(c("  Cancelled.", YELLOW)); return
        if raw.lower() == "d":
            if not parts:
                warn("No parts defined yet."); continue
            break
        indices = parse_page_ranges(raw, total_pages)
        if indices is not None:
            parts.append((raw.strip(), indices))
            print(c(f"    Part {len(parts)} — pages {raw.strip()} ({len(indices)} page(s))", GREY))

    print(c(f"\n  Writing {len(parts)} part(s) ...", GREY))
    for i, (label, indices) in enumerate(parts, 1):
        writer = PdfWriter()
        for idx in indices:
            writer.add_page(reader.pages[idx])
        safe_label = label.replace(",", "").replace(" ", "").replace("-", "-")
        dst = os.path.join(dest_dir, f"{base}_part{i:02d}_pages{safe_label}.pdf")
        with open(dst, "wb") as out:
            writer.write(out)
        ok(f"Part {i} ({len(indices)} pages) -> {dst}")


def extract_pages(src: str, dest_dir: str):
    """
    Option 15 – Extract specific pages from a PDF into a new PDF.
    """
    from pypdf import PdfReader, PdfWriter

    reader      = PdfReader(src)
    total_pages = len(reader.pages)
    base        = os.path.splitext(os.path.basename(src))[0]

    print()
    indices = ask_page_ranges(total_pages, "Pages to extract (e.g. 1-3, 5, 7-10)")
    if not indices:
        warn("No valid pages selected."); return

    # Output filename
    out_name = input(c("\n  Output filename (without .pdf, press Enter for default): ", CYAN)).strip()
    if not out_name:
        page_label = f"pages{'_'.join(str(i+1) for i in indices)}"
        out_name   = f"{base}_extracted_{page_label}"
    out_name = "".join(ch for ch in out_name if ch not in r'\/:*?"<>|')
    dst = os.path.join(dest_dir, out_name + ".pdf")

    print(c(f"\n  Extracting {len(indices)} page(s) ...", GREY))
    writer = PdfWriter()
    for idx in indices:
        writer.add_page(reader.pages[idx])
    with open(dst, "wb") as out:
        writer.write(out)
    ok(f"Saved -> {dst}  ({len(indices)} page(s) extracted)")


# ── Dispatch table ────────────────────────────────────────────────────────────

HANDLERS = {
    "1":  (pdf_to_docx,        [".pdf"]),
    "2":  (docx_to_pdf,        [".docx", ".doc"]),
    "3":  (None,               [".pdf"]),   # handled specially (needs fmt + dpi)
    "4":  (images_to_pdf,      [".jpg", ".jpeg", ".png", ".bmp", ".tiff"]),
    "5":  (pdf_to_txt,         [".pdf"]),
    "6":  (txt_to_pdf,         [".txt"]),
    "7":  (html_to_pdf,        [".html", ".htm"]),
    "8":  (scanned_pdf_to_ocr, [".pdf"]),
    "9":  (None,               [".pdf"]),   # handled specially (merge flow)
    "10": (None,               [".pdf"]),   # handled specially (split flow)
    "11": (None,               [".pdf"]),   # handled specially (extract flow)
}


# ── Main loop ─────────────────────────────────────────────────────────────────

def main():
    while True:
        print_menu()
        choice = ask_option()

        if choice == "q":
            print(c("\n  Goodbye!\n", CYAN))
            sys.exit(0)

        fn, exts = HANDLERS[choice]
        label    = MENU[choice][0]
        print(c(f"\n  -- {label} --", BOLD))

        # ── Option 9: Merge — has its own file-collection flow ──
        if choice == "9":
            dest_dir = ask_destination(os.getcwd())
            try:
                merge_pdfs(dest_dir)
            except Exception as exc:
                err(f"Merge failed: {exc}")

        # ── Options 10 & 11: Single-file operations with page selection ──
        elif choice in ("10", "11"):
            files = collect_files(exts)
            if not files:
                warn("No files to process.")
            else:
                src = files[0]
                if not validate_pdf(src):
                    pass   # error already printed
                else:
                    dest_dir = ask_destination(os.path.dirname(src))
                    print(c(f"\n  Output folder: {dest_dir}", GREY))
                    try:
                        if choice == "10":
                            split_pdf(src, dest_dir)
                        else:
                            extract_pages(src, dest_dir)
                    except Exception as exc:
                        err(f"Operation failed: {exc}")

        # ── Option 3: PDF -> images (needs fmt + dpi first) ──
        elif choice == "3":
            fmt = ""
            while fmt not in ("jpg", "png"):
                fmt = input(c("\n  Output format  (jpg / png): ", CYAN)).strip().lower()
            dpi_s = input(c("  DPI  (press Enter for 150): ", CYAN)).strip()
            dpi   = int(dpi_s) if dpi_s.isdigit() else 150

            files = collect_files(exts)
            if files is None:
                print(c("  Cancelled.", YELLOW))
            elif not files:
                warn("No files to process.")
            else:
                dest_dir = ask_destination(os.path.dirname(files[0]))
                print(c(f"\n  Output folder: {dest_dir}", GREY))
                total = len(files); passed = 0; failed = 0
                for i, src in enumerate(files, 1):
                    print(c(f"\n  [{i}/{total}] {os.path.basename(src)}", BOLD))
                    if not validate_pdf(src):
                        failed += 1; continue
                    try:
                        pdf_to_images(src, fmt, dpi, dest_dir); passed += 1
                    except Exception as exc:
                        err(f"Failed: {exc}"); failed += 1
                print()
                print(c(f"  Batch complete: {passed} succeeded, {failed} failed.", CYAN))

        # ── All other options: standard batch flow ──
        else:
            files = collect_files(exts)
            if files is None:
                print(c("  Cancelled.", YELLOW))
            elif not files:
                warn("No files to process.")
            else:
                dest_dir = ask_destination(os.path.dirname(files[0]))
                print(c(f"\n  Output folder: {dest_dir}", GREY))
                total = len(files); passed = 0; failed = 0
                for i, src in enumerate(files, 1):
                    print(c(f"\n  [{i}/{total}] {os.path.basename(src)}", BOLD))
                    # Validate PDFs before processing
                    if exts == [".pdf"] and not validate_pdf(src):
                        failed += 1; continue
                    try:
                        fn(src, dest_dir); passed += 1
                    except Exception as exc:
                        err(f"Failed: {exc}"); failed += 1
                print()
                print(c(f"  Batch complete: {passed} succeeded, {failed} failed.", CYAN))

        print()
        if input(c("  Convert more files? (Y/n): ", CYAN)).strip().lower() == "n":
            print(c("\n  Goodbye!\n", CYAN))
            sys.exit(0)


if __name__ == "__main__":
    main()