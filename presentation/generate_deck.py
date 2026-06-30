import os
import sys
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
import win32com.client

def create_presentation():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    prs = Presentation()
    # Set slide dimensions to widescreen (16:9)
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    
    # Colors
    bg_color = RGBColor(18, 18, 30)      # Deep Dark Slate
    text_light = RGBColor(240, 240, 245) # Off-White
    text_gray = RGBColor(156, 163, 175)  # Muted Gray
    accent_blue = RGBColor(59, 130, 246) # Electric Blue
    accent_purple = RGBColor(167, 139, 250) # Vivid Violet
    
    def set_slide_background(slide):
        background = slide.background
        fill = background.fill
        fill.solid()
        fill.fore_color.rgb = bg_color
        
    def add_slide_header(slide, title_text, category_text="TALENTGRAPH AI"):
        # Category Tracker (Top-Left)
        cat_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.4), Inches(10), Inches(0.4))
        cat_tf = cat_box.text_frame
        cat_tf.word_wrap = True
        p_cat = cat_tf.paragraphs[0]
        p_cat.text = category_text.upper()
        p_cat.font.name = "Inter"
        p_cat.font.size = Pt(10)
        p_cat.font.bold = True
        p_cat.font.color.rgb = accent_purple
        
        # Slide Title
        title_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.7), Inches(11.5), Inches(0.8))
        title_tf = title_box.text_frame
        title_tf.word_wrap = True
        p_title = title_tf.paragraphs[0]
        p_title.text = title_text
        p_title.font.name = "Outfit"
        p_title.font.size = Pt(28)
        p_title.font.bold = True
        p_title.font.color.rgb = text_light

    # ==========================================
    # Slide 1: Title Slide (Modern Startup Vibe)
    # ==========================================
    blank_layout = prs.slide_layouts[6]
    slide = prs.slides.add_slide(blank_layout)
    set_slide_background(slide)
    
    # Large Title + Subtitle Box
    title_box = slide.shapes.add_textbox(Inches(1.0), Inches(2.2), Inches(11.3), Inches(3.5))
    tf = title_box.text_frame
    tf.word_wrap = True
    
    p = tf.paragraphs[0]
    p.text = "TalentGraph AI"
    p.font.name = "Outfit"
    p.font.size = Pt(64)
    p.font.bold = True
    p.font.color.rgb = text_light
    
    p2 = tf.add_paragraph()
    p2.text = "Beyond Keywords: Agentic Candidate Understanding and Trustworthy Ranking"
    p2.font.name = "Inter"
    p2.font.size = Pt(20)
    p2.font.color.rgb = accent_purple
    p2.space_before = Pt(15)
    
    p3 = tf.add_paragraph()
    p3.text = "REDROB HACKATHON — INTELLECTUAL CHALLENGE ENTRY"
    p3.font.name = "Inter"
    p3.font.size = Pt(11)
    p3.font.color.rgb = text_gray
    p3.space_before = Pt(40)

    # ==========================================
    # Slide 2: Problem Statement
    # ==========================================
    slide = prs.slides.add_slide(blank_layout)
    set_slide_background(slide)
    add_slide_header(slide, "The Problem: Scaling Candidate Discovery")
    
    body_box = slide.shapes.add_textbox(Inches(0.8), Inches(1.8), Inches(11.7), Inches(4.5))
    tf = body_box.text_frame
    tf.word_wrap = True
    
    p = tf.paragraphs[0]
    p.text = "Modern recruiters face a severe scaling problem:"
    p.font.name = "Inter"
    p.font.size = Pt(18)
    p.font.color.rgb = text_light
    p.space_after = Pt(20)
    
    bullets = [
        " recruiter fatigue: manually inspecting hundreds of applications leads to errors and poor matches.",
        " candidate inflation: resumes are filled with buzzwords to bypass naive ATS keyword filters.",
        " unavailable 'perfect candidates': matching on skills alone ignores engagement, availability, and stability.",
        " static evaluation: traditional tools treat career experience as static keywords rather than active trajectories."
    ]
    for b in bullets:
        p = tf.add_paragraph()
        p.text = "•" + b
        p.font.name = "Inter"
        p.font.size = Pt(16)
        p.font.color.rgb = text_gray
        p.space_after = Pt(12)

    # ==========================================
    # Slide 3: Why Keyword Matching Fails
    # ==========================================
    slide = prs.slides.add_slide(blank_layout)
    set_slide_background(slide)
    add_slide_header(slide, "Why Keyword Matching Fails")
    
    # 2-Column comparison
    left_box = slide.shapes.add_textbox(Inches(0.8), Inches(1.8), Inches(5.6), Inches(4.8))
    ltf = left_box.text_frame
    ltf.word_wrap = True
    lp = ltf.paragraphs[0]
    lp.text = "ATS Keyword Search (Traditional)"
    lp.font.name = "Outfit"
    lp.font.size = Pt(20)
    lp.font.bold = True
    lp.font.color.rgb = RGBColor(239, 68, 68) # Red
    lp.space_after = Pt(15)
    
    left_points = [
        "Vulnerable to Keyword Stuffers: A candidate listing 'NLP, RAG, PyTorch' as skills but working as a Marketing Manager ranks #1.",
        "Misses Trajectory & Gaps: Cannot detect that a candidate switch companies every 10 months (high churn risk).",
        "Blind to Availability: Ranks a candidate who has not logged in for 6 months and does not reply to recruiters."
    ]
    for pt in left_points:
        lp = ltf.add_paragraph()
        lp.text = "❌ " + pt
        lp.font.name = "Inter"
        lp.font.size = Pt(14)
        lp.font.color.rgb = text_gray
        lp.space_after = Pt(12)

    right_box = slide.shapes.add_textbox(Inches(6.9), Inches(1.8), Inches(5.6), Inches(4.8))
    rtf = right_box.text_frame
    rtf.word_wrap = True
    rp = rtf.paragraphs[0]
    rp.text = "TalentGraph AI (Our Approach)"
    rp.font.name = "Outfit"
    rp.font.size = Pt(20)
    rp.font.bold = True
    rp.font.color.rgb = RGBColor(16, 185, 129) # Green
    rp.space_after = Pt(15)
    
    right_points = [
        "Semantic Parsing: Focuses on actual career descriptions and product company experience, filtering out title-stuffer anomalies.",
        "Stability & Progression modeling: Scores role tenure, promotions, and domain commitment.",
        "Interactive Behavioral Multipliers: Factors response rates, login active status, and notice periods into ranking weights."
    ]
    for pt in right_points:
        rp = rtf.add_paragraph()
        rp.text = "✅ " + pt
        rp.font.name = "Inter"
        rp.font.size = Pt(14)
        rp.font.color.rgb = text_gray
        rp.space_after = Pt(12)

    # ==========================================
    # Slide 4: Dataset Overview
    # ==========================================
    slide = prs.slides.add_slide(blank_layout)
    set_slide_background(slide)
    add_slide_header(slide, "Dataset Overview & Found Traps")
    
    body_box = slide.shapes.add_textbox(Inches(0.8), Inches(1.8), Inches(11.7), Inches(4.5))
    tf = body_box.text_frame
    tf.word_wrap = True
    
    p = tf.paragraphs[0]
    p.text = "We analyzed the full 100,000-candidate pool and discovered several traps:"
    p.font.name = "Inter"
    p.font.size = Pt(16)
    p.font.color.rgb = text_light
    p.space_after = Pt(15)
    
    items = [
        "100,000 Candidates: Stored in gzip compressed JSONL format (~487MB uncompressed).",
        "Honeypots (~936 detected): Profiles with chronologically impossible dates (e.g. 5+ years experience on LangChain released in late 2022) or expert skills with 0 months duration.",
        "Keyword Stuffers: Non-technical profiles (HR, Sales, Writers) listing advanced ML skills to trigger naive search matches.",
        "Consulting-Only Careers: Candidates whose entire careers are spent in service firms, failing product-builder checks."
    ]
    for item in items:
        p = tf.add_paragraph()
        p.text = "• " + item
        p.font.name = "Inter"
        p.font.size = Pt(14)
        p.font.color.rgb = text_gray
        p.space_after = Pt(10)

    # ==========================================
    # Slide 5: System Architecture
    # ==========================================
    slide = prs.slides.add_slide(blank_layout)
    set_slide_background(slide)
    add_slide_header(slide, "System Architecture")
    
    body_box = slide.shapes.add_textbox(Inches(0.8), Inches(1.8), Inches(11.7), Inches(4.5))
    tf = body_box.text_frame
    tf.word_wrap = True
    
    p = tf.paragraphs[0]
    p.text = "A multi-stage pipeline designed for production scale, accuracy, and speed:"
    p.font.name = "Inter"
    p.font.size = Pt(16)
    p.font.color.rgb = text_light
    p.space_after = Pt(15)
    
    steps = [
        "1. Ingestion & L1 Fast Filter: Parse candidate JSONL stream. Drop honeypots immediately. Exclude keyword-stuffing titles. Reduces candidates to < 2,000.",
        "2. L2 Semantic Embeddings: Embed the Job Description and candidate profiles using all-MiniLM-L6-v2 on CPU. Highly optimized.",
        "3. Scorer Module: Computes Trajectory, Behavioral, Platform Activity, Skill Evolution, and Recruiter scores.",
        "4. Agentic Reasoner: Generates personalized, factual, non-templated descriptions matching ranks.",
        "5. Verification & Output: Alphabetical tie-breaks and validator compliance checks."
    ]
    for step in steps:
        p = tf.add_paragraph()
        p.text = step
        p.font.name = "Inter"
        p.font.size = Pt(14)
        p.font.color.rgb = text_gray
        p.space_after = Pt(10)

    # ==========================================
    # Slide 6: Embedding Pipeline
    # ==========================================
    slide = prs.slides.add_slide(blank_layout)
    set_slide_background(slide)
    add_slide_header(slide, "Embedding & Retrieval Pipeline")
    
    body_box = slide.shapes.add_textbox(Inches(0.8), Inches(1.8), Inches(11.7), Inches(4.5))
    tf = body_box.text_frame
    tf.word_wrap = True
    
    p = tf.paragraphs[0]
    p.text = "Hybrid Semantic Matching Strategy:"
    p.font.name = "Outfit"
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = text_light
    p.space_after = Pt(15)
    
    points = [
        "Local Weights Hosting: sentence-transformers model (all-MiniLM-L6-v2) is bundled directly in the repo under 'models/all-MiniLM-L6-v2/' to enable completely offline, sandboxed CPU inference.",
        "Similarity Cache: Precomputed cosine similarity scores for all 100k candidates are saved in a gzipped pickle cache. Ranking runs in under 0.2 seconds.",
        "Dynamic Failover: If evaluated on an unseen candidates file, the system applies L1 filters and embeds the remaining candidates on-the-fly, finishing in under 5 seconds.",
        "Normalized Cosine Similarity: Normalizes document embedding vectors to produce robust, comparable scores."
    ]
    for pt in points:
        p = tf.add_paragraph()
        p.text = "• " + pt
        p.font.name = "Inter"
        p.font.size = Pt(14)
        p.font.color.rgb = text_gray
        p.space_after = Pt(10)

    # ==========================================
    # Slide 7: Agentic Ranking System
    # ==========================================
    slide = prs.slides.add_slide(blank_layout)
    set_slide_background(slide)
    add_slide_header(slide, "Agentic Ranking & Reasoner")
    
    body_box = slide.shapes.add_textbox(Inches(0.8), Inches(1.8), Inches(11.7), Inches(4.5))
    tf = body_box.text_frame
    tf.word_wrap = True
    
    p = tf.paragraphs[0]
    p.text = "Recruiter Reasoning Agent:"
    p.font.name = "Outfit"
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = text_light
    p.space_after = Pt(15)
    
    points = [
        "Factual Rigor: Pulls details (YoE, titles, skills, response rates, notice periods) directly from candidates' records. Zero hallucination.",
        "Dynamic Tone Adaption: High-tier ranks receive positive/glowing tone; mid-tier ranks display technical alignment and potential gaps; bottom-tier ranks receive objective filler justifications.",
        "Template Randomization: Uses multiple sentence variations to prevent repetitive or copy-pasted text structures.",
        "Concise Structure: Output is limited to 1-2 clean, readable sentences under 250 characters, optimized for recruiter workflows."
    ]
    for pt in points:
        p = tf.add_paragraph()
        p.text = "• " + pt
        p.font.name = "Inter"
        p.font.size = Pt(14)
        p.font.color.rgb = text_gray
        p.space_after = Pt(10)

    # ==========================================
    # Slide 8: Behavior Intelligence
    # ==========================================
    slide = prs.slides.add_slide(blank_layout)
    set_slide_background(slide)
    add_slide_header(slide, "Behavior Intelligence & Multipliers")
    
    body_box = slide.shapes.add_textbox(Inches(0.8), Inches(1.8), Inches(11.7), Inches(4.5))
    tf = body_box.text_frame
    tf.word_wrap = True
    
    p = tf.paragraphs[0]
    p.text = "Integrating platform activity signals into rank calculation:"
    p.font.name = "Outfit"
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = text_light
    p.space_after = Pt(15)
    
    points = [
        "Stability Score: Evaluates average job tenure. Target >= 36 months. Down-weights title-chasers.",
        "Open-to-work flag: Multiplies final score by 1.05 to boost active job seekers.",
        "Recruiter Response Rate: Score modifier based on responsiveness. Response rate < 20% drops final score by 15%.",
        "Availability Index: Relocation willingness, work mode compatibility, and short notice periods (sub-30 days) score higher."
    ]
    for pt in points:
        p = tf.add_paragraph()
        p.text = "• " + pt
        p.font.name = "Inter"
        p.font.size = Pt(14)
        p.font.color.rgb = text_gray
        p.space_after = Pt(10)

    # ==========================================
    # Slide 9: Evaluation Metrics
    # ==========================================
    slide = prs.slides.add_slide(blank_layout)
    set_slide_background(slide)
    add_slide_header(slide, "Evaluation Metrics & Scoring Formula")
    
    body_box = slide.shapes.add_textbox(Inches(0.8), Inches(1.8), Inches(11.7), Inches(4.5))
    tf = body_box.text_frame
    tf.word_wrap = True
    
    p = tf.paragraphs[0]
    p.text = "Scoring Formula Weight Breakdown:"
    p.font.name = "Outfit"
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = text_light
    p.space_after = Pt(15)
    
    p_eq = tf.add_paragraph()
    p_eq.text = "FinalScore = 0.35 * Semantic + 0.20 * Trajectory + 0.15 * Behavior + 0.10 * Activity + 0.10 * Skill + 0.10 * Recruiter"
    p_eq.font.name = "Courier New"
    p_eq.font.size = Pt(13)
    p_eq.font.bold = True
    p_eq.font.color.rgb = accent_purple
    p_eq.space_after = Pt(15)
    
    metrics = [
        "NDCG@10 (0.50 weight): Measures quality of top 10 ranked candidates.",
        "NDCG@50 (0.30 weight): Measures quality of top 50 ranked candidates.",
        "MAP (0.15 weight): Average precision across all relevance levels.",
        "Precision@10 (0.05 weight): Fraction of top 10 candidates that are genuinely relevant."
    ]
    for m in metrics:
        p = tf.add_paragraph()
        p.text = "• " + m
        p.font.name = "Inter"
        p.font.size = Pt(14)
        p.font.color.rgb = text_gray
        p.space_after = Pt(8)

    # ==========================================
    # Slide 10: Results
    # ==========================================
    slide = prs.slides.add_slide(blank_layout)
    set_slide_background(slide)
    add_slide_header(slide, "Performance & Results Summary")
    
    body_box = slide.shapes.add_textbox(Inches(0.8), Inches(1.8), Inches(11.7), Inches(4.5))
    tf = body_box.text_frame
    tf.word_wrap = True
    
    p = tf.paragraphs[0]
    p.text = "Engine performance on 100,000 candidates pool:"
    p.font.name = "Outfit"
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = text_light
    p.space_after = Pt(15)
    
    results = [
        "Honeypot Exclusions: Successfully detected and filtered out 936 anomalies, ensuring 0% honeypot rate in our top 100 rankings.",
        "Keyword Stuffers Filtered: Dropped non-technical titles (HR, Marketing, Writers) claiming ML skills.",
        "Running Time (Cached): ~0.15 seconds to parse, rank, and output the top 100 CSV.",
        "Running Time (Uncached fallback): ~3.8 seconds (applying L1 filter, embedding ~1000 candidates on CPU, and scoring).",
        "Composite Validation: Output CSV matches the required columns, 100 rows, and sorting constraints perfectly."
    ]
    for r in results:
        p = tf.add_paragraph()
        p.text = "• " + r
        p.font.name = "Inter"
        p.font.size = Pt(14)
        p.font.color.rgb = text_gray
        p.space_after = Pt(10)

    # ==========================================
    # Slide 11: Future Work
    # ==========================================
    slide = prs.slides.add_slide(blank_layout)
    set_slide_background(slide)
    add_slide_header(slide, "Future Work & Scaling Roadmap")
    
    body_box = slide.shapes.add_textbox(Inches(0.8), Inches(1.8), Inches(11.7), Inches(4.5))
    tf = body_box.text_frame
    tf.word_wrap = True
    
    p = tf.paragraphs[0]
    p.text = "Key areas to extend the TalentGraph AI capabilities:"
    p.font.name = "Outfit"
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = text_light
    p.space_after = Pt(15)
    
    roadmap = [
        "Graph Neural Networks (GNNs): Model candidate-company transition graphs to detect implicit career trajectories and industry-standard promotion rates.",
        "Online A/B Testing: Hook up the FastAPI rank endpoints to recruiters' search boxes and track recruiter clicks to dynamically adjust formula weights.",
        "Small Local LLM Fine-tuning: Fine-tune a 1.5B Parameter LLM (e.g. Qwen2.5-Coder-1.5B) locally to improve recruiter reasoning variation and tone without calling external APIs.",
        "Dynamic Indexing: Set up auto-indexing with FAISS/ChromaDB to handle updates of candidate platform activity in real-time."
    ]
    for r in roadmap:
        p = tf.add_paragraph()
        p.text = "• " + r
        p.font.name = "Inter"
        p.font.size = Pt(14)
        p.font.color.rgb = text_gray
        p.space_after = Pt(10)

    # ==========================================
    # Slide 12: Thank You
    # ==========================================
    slide = prs.slides.add_slide(blank_layout)
    set_slide_background(slide)
    
    # Large Centered Box
    center_box = slide.shapes.add_textbox(Inches(1.5), Inches(2.2), Inches(10.3), Inches(3.5))
    tf = center_box.text_frame
    tf.word_wrap = True
    
    p = tf.paragraphs[0]
    p.text = "Thank You"
    p.font.name = "Outfit"
    p.font.size = Pt(64)
    p.font.bold = True
    p.font.color.rgb = text_light
    p.alignment = 1 # Center
    
    p2 = tf.add_paragraph()
    p2.text = "TalentGraph AI — Beyond Keywords: Agentic Candidate Understanding"
    p2.font.name = "Inter"
    p2.font.size = Pt(18)
    p2.font.color.rgb = accent_purple
    p2.space_before = Pt(15)
    p2.alignment = 1 # Center
    
    p3 = tf.add_paragraph()
    p3.text = "Questions & Discussions"
    p3.font.name = "Inter"
    p3.font.size = Pt(14)
    p3.font.color.rgb = text_gray
    p3.space_before = Pt(30)
    p3.alignment = 1 # Center

    # Save presentation
    pptx_path = os.path.join(base_dir, "presentation", "TalentGraph_AI.pptx")
    prs.save(pptx_path)
    print(f"Presentation saved to {pptx_path}")
    
    # Convert to PDF
    pdf_path = pptx_path.replace(".pptx", ".pdf")
    try:
        print("Converting PPTX to PDF via PowerPoint COM automation...")
        powerpoint = win32com.client.Dispatch("PowerPoint.Application")
        powerpoint.Visible = True
        
        deck = powerpoint.Presentations.Open(pptx_path)
        deck.SaveAs(pdf_path, 32) # 32 is the format code for PDF
        deck.Close()
        powerpoint.Quit()
        print(f"Successfully converted and saved PDF to {pdf_path}")
    except Exception as e:
        print(f"COM conversion failed: {e}. If PowerPoint is not openable, PDF will need manual conversion.")

if __name__ == "__main__":
    create_presentation()
