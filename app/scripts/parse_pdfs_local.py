import os
from pathlib import Path
from langchain_text_splitters import RecursiveCharacterTextSplitter
import fitz


def detect_headings(pdf_path: str):
    """
    Detect chapter headings based on font size and bold formatting.
    Returns a list of (char_position, heading_text) tuples.
    """
    doc = fitz.open(pdf_path)
    headings = []
    char_position = 0
    font_sizes = []
    
    for page in doc:
        blocks = page.get_text("dict")["blocks"]
        for block in blocks:
            if block["type"] == 0:
                for line in block["lines"]:
                    line_text = ""
                    line_font_size = 0
                    is_bold = False
                    
                    for span in line["spans"]:
                        line_text += span["text"]
                        line_font_size = max(line_font_size, span["size"])
                        if span["flags"] & 2**4:
                            is_bold = True
                        font_sizes.append(span["size"])
                    
                    line_text = line_text.strip()
                    if line_text:
                        avg_font_size = sum(font_sizes) / len(font_sizes) if font_sizes else 12
                        
                        is_numbered = line_text[0].isdigit() and '. ' in line_text[:10]
                        is_short_caps = line_text.isupper() and len(line_text) < 80
                        
                        line_has_only_large_font = all(span["size"] > avg_font_size + 1 for span in line["spans"])
                        
                        is_heading = (
                            (is_bold and is_numbered) or
                            line_has_only_large_font or
                            (is_short_caps and is_numbered)
                        )
                        
                        if is_heading:
                            headings.append((char_position, line_text))
                        
                        char_position += len(line_text) + 1
    
    doc.close()
    return headings


def get_chapter_for_position(position: int, headings: list):
    """
    Get the chapter heading for a given character position.
    Returns (chapter_name, is_continued).
    """
    current_chapter = None
    current_chapter_pos = None
    
    for heading_pos, heading_text in headings:
        if heading_pos <= position:
            current_chapter = heading_text
            current_chapter_pos = heading_pos
        else:
            break
    
    if current_chapter:
        first_occurrence_pos = next((pos for pos, text in headings if text == current_chapter), None)
        is_continued = current_chapter_pos != first_occurrence_pos or position > current_chapter_pos + len(current_chapter) + 100
        return current_chapter, is_continued
    
    return None, False


def parse_pdfs_in_folder(folder_path: str = "."):
    """
    Parse all PDF files in the specified folder and chunk them.
    
    Args:
        folder_path: Path to folder containing PDFs (default: current directory)
    """
    folder = Path(folder_path)
    pdf_files = list(folder.glob("*.pdf"))
    
    if not pdf_files:
        print(f"No PDF files found in {folder.absolute()}")
        return
    
    print(f"Found {len(pdf_files)} PDF file(s)\n")
    
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=100,
        length_function=len,
        separators=["\n\n", "\n", " ", ""]
    )
    
    all_results = []
    
    for pdf_file in pdf_files:
        print(f"Processing: {pdf_file.name}")
        print("-" * 80)
        
        try:
            headings = detect_headings(str(pdf_file))
            print(f"  📑 Detected {len(headings)} headings")
            for pos, heading in headings:
                print(f"     - {heading}")
           
            print()
            
            doc = fitz.open(str(pdf_file))
            full_text = ""
            for page in doc:
                full_text += page.get_text() + "\n"
            doc.close()
            
            if not full_text.strip():
                print(f"  ⚠️  No text extracted from {pdf_file.name}\n")
                continue
            
            chunks = text_splitter.split_text(full_text)
            
            num_pages = len(fitz.open(str(pdf_file)))
            print(f"  📄 Total pages: {num_pages}")
            print(f"  📝 Total characters: {len(full_text)}")
            print(f"  🔪 Number of chunks: {len(chunks)}")
            print()
            
            current_pos = 0
            for idx, chunk in enumerate(chunks, start=1):
                chunk_start_pos = full_text.find(chunk, current_pos)
                if chunk_start_pos == -1:
                    chunk_start_pos = current_pos
                
                chunk_end_pos = chunk_start_pos + len(chunk)
                
                chapter = None
                is_continued = True
                
                for heading_pos, heading_text in headings:
                    if chunk_start_pos <= heading_pos < chunk_end_pos:
                        chapter = heading_text
                        is_continued = False
                        break
                
                if not chapter:
                    chapter, is_continued = get_chapter_for_position(chunk_start_pos, headings)
                
                metadata = {
                    "file_name": pdf_file.name,
                    "chunk_index": idx,
                    "total_chunks": len(chunks),
                    "char_count": len(chunk)
                }
                
                if chapter:
                    if is_continued:
                        metadata["chapter"] = f"{chapter} - CONTINUED"
                    else:
                        metadata["chapter"] = chapter
                
                chunk_data = {
                    "chunk_index": idx,
                    "total_chunks": len(chunks),
                    "content": chunk,
                    "metadata": metadata
                }
                all_results.append(chunk_data)
                
                print(f"  Chunk {idx}/{len(chunks)} (metadata: {chunk_data['metadata']})")
                print(f"  Content: {chunk}")
                print()
                
                current_pos = chunk_start_pos + len(chunk)
            
            print("=" * 80)
            print()
            
        except Exception as e:
            print(f"  ❌ Error processing {pdf_file.name}: {str(e)}\n")
            continue
    
    print(f"\n✅ Processing complete!")
    print(f"📊 Total chunks created: {len(all_results)}")
    
    return all_results


if __name__ == "__main__":
    results = parse_pdfs_in_folder(".")
