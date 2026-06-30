import zipfile
import xml.etree.ElementTree as ET
import os

def docx_to_text(docx_path):
    try:
        with zipfile.ZipFile(docx_path) as z:
            xml_content = z.read('word/document.xml')
            root = ET.fromstring(xml_content)
            
            # The namespace for Word XML tags
            ns = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
            
            # Find all paragraph elements
            paragraphs = []
            for para in root.findall('.//w:p', ns):
                # Find all text elements in this paragraph
                texts = para.findall('.//w:t', ns)
                p_text = "".join([t.text for t in texts if t.text])
                paragraphs.append(p_text)
                
            return "\n\n".join(paragraphs)
    except Exception as e:
        return f"Error reading {docx_path}: {e}"

def convert_all():
    data_dir = r"C:\Users\dell\.gemini\antigravity\scratch\talentgraph-ai\data"
    for filename in os.listdir(data_dir):
        if filename.endswith(".docx"):
            docx_path = os.path.join(data_dir, filename)
            txt_filename = filename.replace(".docx", ".txt")
            txt_path = os.path.join(data_dir, txt_filename)
            print(f"Converting {filename} to {txt_filename}...")
            text = docx_to_text(docx_path)
            with open(txt_path, "w", encoding="utf-8") as f:
                f.write(text)

if __name__ == "__main__":
    convert_all()
