import streamlit as st
import json
from dotenv import load_dotenv
from langchain_mistralai import ChatMistralAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from pydantic import BaseModel, Field
from typing import List, Optional
import os

# --- PAGE CONFIG ---
st.set_page_config(
    page_title='CinemaAI - Movie Info Extractor',
    page_icon='🎬',
    layout='wide',
    initial_sidebar_state='expanded',
)

load_dotenv()

# --- INITIALIZE SESSION STATE ---
if 'history' not in st.session_state:
    st.session_state.history = []
if 'extracted_movie' not in st.session_state:
    st.session_state.extracted_movie = None
if 'edited_movie' not in st.session_state:
    st.session_state.edited_movie = None
if 'movie_paragraph_input' not in st.session_state:
    st.session_state.movie_paragraph_input = ""
if 'input_text' not in st.session_state:
    st.session_state.input_text = ""
if 'error_msg' not in st.session_state:
    st.session_state.error_msg = None

# --- MISTRAL CLIENT SETUP ---
api_key = os.getenv("MISTRAL_API_KEY")

class Movie(BaseModel):
    title: str = Field(description="The exact title of the movie")
    release_year: int = Field(description="The 4-digit release year of the movie")
    genre: List[str] = Field(description="List of genres associated with the movie")
    director: str = Field(description="The director of the movie")
    cast: Optional[str] = Field(None, description="Comma-separated list of main cast members or actors")
    rating: Optional[float] = Field(None, description="The movie rating, typically out of 10")
    summary: str = Field(description="A concise plot summary of the movie")

parser = PydanticOutputParser(pydantic_object=Movie)

template = ChatPromptTemplate(
    [
        ("system", "Extract movie information from the paragraph. Be precise and clean.\n{format_instructions}"),
        ("human", "{paragraph}")
    ]
)

# --- CINEMA PRESET PARAGRAPHS ---
PRESETS = {
    "🌌 Inception (2010)": "Christopher Nolan's 2010 mind-bending sci-fi heist thriller Inception stars Leonardo DiCaprio as Dom Cobb, a thief who enters people's dreams to steal their secrets. The ensemble cast includes Joseph Gordon-Levitt, Elliot Page, Tom Hardy, and Ken Watanabe. With a rating of 8.8, the movie explores the concept of dreams within dreams and subconscious extraction.",
    "🕶️ The Matrix (1999)": "The Matrix, directed by Lana and Lilly Wachowski in 1999, is a cyberpunk masterpiece. Keanu Reeves stars as Neo, a computer hacker who learns the shocking truth about his reality from mysterious rebels led by Morpheus (Laurence Fishburne) and Trinity (Carrie-Anne Moss). Rated 8.7/10, the film is famous for introducing bullet-time effects and raising profound philosophical questions about human existence.",
    "🦁 The Lion King (1994)": "Disney's 1994 animated musical drama The Lion King, directed by Roger Allers and Rob Minkoff, tells the epic story of Simba, a young lion prince who must overcome the tragedy of his father Mufasa's death to reclaim his throne from his wicked uncle Scar. The voice cast features Matthew Broderick, Jeremy Irons, and James Earl Jones. Boasting an outstanding soundtrack by Elton John and Hans Zimmer, the movie holds an impressive rating of 8.5.",
    "🏛️ Gladiator (2000)": "Gladiator is a 2000 historical drama directed by Ridley Scott. Starring Russell Crowe as the betrayed Roman general Maximus Decimus Meridius, who seeks vengeance against the corrupt emperor Commodus (played brilliantly by Joaquin Phoenix). The film co-stars Connie Nielsen and Oliver Reed. Gladiator won multiple Academy Awards, including Best Picture, and holds a superb rating of 8.5 for its gripping story and spectacular coliseum battles."
}

# --- CUSTOM CSS FOR PREMIUM CYBER CINEMA THEME ---
st.markdown('''
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&family=Space+Grotesk:wght@400;500;700&display=swap');

:root {
    --accent: #f59e0b; /* Amber/Gold */
    --accent-soft: rgba(245, 158, 11, 0.12);
    --accent-glow: rgba(245, 158, 11, 0.25);
    --bg-dark: #070913;
    --bg-card: rgba(255, 255, 255, 0.03);
    --border: rgba(255, 255, 255, 0.08);
    --text-primary: #f8fafc;
    --text-muted: #94a3b8;
    --text-dim: #64748b;
}

*, *::before, *::after { box-sizing: border-box; }
html, body, [class*="css"] {
    font-family: 'Outfit', sans-serif;
}

.stApp {
    background-color: var(--bg-dark);
    color: var(--text-primary);
}

/* Cyber Cinema Neon Backdrop */
.stApp::before {
    content: '';
    position: fixed; inset: 0;
    background:
        radial-gradient(ellipse 65% 55% at 20% -10%, rgba(245, 158, 11, 0.15), transparent 50%),
        radial-gradient(ellipse 55% 45% at 80% 110%, rgba(139, 92, 246, 0.15), transparent 50%);
    pointer-events: none; z-index: 0;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 5rem !important;
    max-width: 1100px;
    position: relative; z-index: 1;
}

/* HIDE DEFAULT HEADER & FOOTER */
#MainMenu, footer, header[data-testid='stHeader'] { visibility: hidden; }

section[data-testid='stSidebar'] {
    background: rgba(4, 5, 12, 0.95) !important;
    backdrop-filter: blur(30px);
    border-right: 1px solid var(--border);
}
section[data-testid='stSidebar'] .block-container { padding-top: 2.2rem; }

/* HERO SECTION */
.hero {
    display: flex; align-items: center; justify-content: space-between; gap: 20px;
    padding: 24px 28px; margin-bottom: 24px;
    background: var(--bg-card); backdrop-filter: blur(20px);
    border: 1px solid var(--border); border-radius: 24px;
    position: relative; overflow: hidden;
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.4);
}
.hero::before {
    content: ''; position: absolute; left: 0; top: 0; bottom: 0; width: 5px;
    background: linear-gradient(180deg, var(--accent), #e11d48);
    border-radius: 24px 0 0 24px;
}
.hero-left { display: flex; align-items: center; gap: 18px; min-width: 0; }
.hero-icon {
    width: 60px; height: 60px; border-radius: 18px;
    background: var(--accent-soft); border: 1.5px solid var(--accent);
    display: flex; align-items: center; justify-content: center;
    font-size: 2rem; flex-shrink: 0; box-shadow: 0 0 24px var(--accent-glow);
}
.hero-title { font-family: 'Space Grotesk', sans-serif; font-size: 1.6rem; font-weight: 700; margin: 0 0 4px; color: var(--text-primary); }
.hero-sub { margin: 0; color: var(--text-muted); font-size: 0.9rem; }
.hero-stats { display: flex; gap: 12px; flex-shrink: 0; }
.hero-stat {
    text-align: center; padding: 10px 16px;
    background: rgba(255, 255, 255, 0.04); border: 1px solid rgba(255, 255, 255, 0.06);
    border-radius: 16px; min-width: 70px;
}
.hero-stat .num { font-family: 'Space Grotesk', sans-serif; font-size: 1.25rem; font-weight: 700; color: var(--accent); }
.hero-stat .lbl { font-size: 0.65rem; color: var(--text-dim); margin-top: 4px; text-transform: uppercase; letter-spacing: 0.05em; }

.preset-chip-title {
    font-size: 0.8rem;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: var(--text-dim);
    margin-bottom: 10px;
    font-weight: 600;
}

/* PREMIUM MOVIE TICKET CSS */
.ticket-wrapper {
    display: flex;
    justify-content: center;
    margin: 20px 0;
    filter: drop-shadow(0 15px 35px rgba(0,0,0,0.6));
    width: 100%;
}
.movie-ticket {
    background: linear-gradient(135deg, #151829 0%, #0c0e18 100%);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 20px;
    display: flex;
    width: 100%;
    max-width: 820px;
    overflow: hidden;
    position: relative;
}

/* Half Circles on Sides for Ticket Stub Punch Effect */
.movie-ticket::before, .movie-ticket::after {
    content: '';
    position: absolute;
    width: 28px;
    height: 28px;
    background: var(--bg-dark);
    border-radius: 50%;
    z-index: 2;
}
.movie-ticket::before {
    top: 50%;
    left: -14px;
    transform: translateY(-50%);
    border-right: 1px solid rgba(255, 255, 255, 0.08);
}
.movie-ticket::after {
    top: 50%;
    right: -14px;
    transform: translateY(-50%);
    border-left: 1px solid rgba(255, 255, 255, 0.08);
}

/* Ticket Main Body */
.ticket-body {
    flex: 3;
    padding: 30px 40px;
    border-right: 2px dashed rgba(255, 255, 255, 0.12);
    position: relative;
}

/* Ticket Stub (Right portion) */
.ticket-stub {
    flex: 1.1;
    padding: 30px 24px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    align-items: center;
    background: rgba(255, 255, 255, 0.01);
    position: relative;
}

.ticket-header {
    margin-bottom: 20px;
}
.ticket-tag {
    background: var(--accent-soft);
    color: var(--accent);
    font-size: 0.72rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.15em;
    padding: 4px 10px;
    border-radius: 6px;
    border: 1px solid var(--accent);
    display: inline-block;
    margin-bottom: 12px;
}
.ticket-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 2.2rem;
    font-weight: 800;
    line-height: 1.1;
    color: #ffffff;
    margin: 0 0 6px 0;
    text-shadow: 0 0 20px rgba(255, 255, 255, 0.1);
}
.ticket-meta {
    font-size: 0.9rem;
    color: var(--text-muted);
    font-weight: 500;
    display: flex;
    gap: 16px;
}
.ticket-meta span {
    display: flex;
    align-items: center;
    gap: 6px;
}

.ticket-divider {
    height: 1px;
    background: linear-gradient(90deg, rgba(255,255,255,0.08), transparent);
    margin: 18px 0;
}

.ticket-section-title {
    font-size: 0.72rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.12em;
    color: var(--text-dim);
    margin-bottom: 6px;
}
.ticket-plot {
    color: #e2e8f0;
    font-size: 0.92rem;
    line-height: 1.6;
    margin-bottom: 18px;
}
.ticket-genres {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    margin-bottom: 18px;
}
.genre-badge {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.08);
    color: #e2e8f0;
    font-size: 0.78rem;
    padding: 4px 10px;
    border-radius: 8px;
    font-weight: 500;
}
.ticket-cast {
    color: #e2e8f0;
    font-size: 0.88rem;
    font-weight: 500;
}

/* Ticket Stub Content */
.stub-rating-title {
    font-size: 0.68rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.12em;
    color: var(--text-dim);
    margin-bottom: 4px;
    text-align: center;
}
.stub-rating-val {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 2.8rem;
    font-weight: 800;
    color: var(--accent);
    line-height: 1;
    margin-bottom: 4px;
    text-shadow: 0 0 15px var(--accent-glow);
}
.stub-stars {
    color: var(--accent);
    font-size: 1rem;
    margin-bottom: 12px;
}
.stub-code-label {
    font-size: 0.58rem;
    color: var(--text-dim);
    font-weight: 600;
    letter-spacing: 0.1em;
    margin-top: auto;
    margin-bottom: 4px;
}
.stub-barcode {
    width: 110px;
    height: 38px;
    background: repeating-linear-gradient(
      90deg,
      #e2e8f0,
      #e2e8f0 2px,
      transparent 2px,
      transparent 4px,
      #e2e8f0 4px,
      #e2e8f0 7px,
      transparent 7px,
      transparent 9px,
      #e2e8f0 9px,
      #e2e8f0 10px,
      transparent 10px,
      transparent 13px
    );
    opacity: 0.75;
}

/* SIDEBAR STAT PILLS */
.stat-pill {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 12px 16px;
    text-align: center;
    margin-bottom: 12px;
}
.stat-pill .num {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.5rem;
    font-weight: 700;
    color: var(--accent);
    line-height: 1;
}
.stat-pill .lbl {
    font-size: 0.68rem;
    color: var(--text-dim);
    margin-top: 4px;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}

/* ==========================================================
   FORCE HIGH CONTRAST DARK STYLING ON STREAMLIT INPUTS/WIDGETS
   ========================================================== */

/* Textarea Override - Solid dark slate background, white text */
div[data-baseweb="textarea"] {
    background-color: #121526 !important;
    border: 2px solid rgba(255, 255, 255, 0.12) !important;
    border-radius: 12px !important;
    box-shadow: inset 0 2px 4px rgba(0, 0, 0, 0.4) !important;
    transition: border-color 0.25s ease !important;
}
div[data-baseweb="textarea"]:focus-within {
    border-color: var(--accent) !important;
}
div[data-baseweb="textarea"] textarea {
    color: #f8fafc !important;
    -webkit-text-fill-color: #f8fafc !important;
    background-color: transparent !important;
    font-family: 'Outfit', sans-serif !important;
    font-size: 0.96rem !important;
    line-height: 1.5 !important;
}
div[data-baseweb="textarea"] textarea::placeholder {
    color: #4b5563 !important;
    -webkit-text-fill-color: #4b5563 !important;
    opacity: 1 !important;
}

/* Text & Number Inputs Override - Solid dark slate background, white text */
div[data-baseweb="input"] {
    background-color: #121526 !important;
    border: 2px solid rgba(255, 255, 255, 0.12) !important;
    border-radius: 12px !important;
    box-shadow: inset 0 2px 4px rgba(0, 0, 0, 0.4) !important;
    transition: border-color 0.25s ease !important;
}
div[data-baseweb="input"]:focus-within {
    border-color: var(--accent) !important;
}
div[data-baseweb="input"] input {
    color: #f8fafc !important;
    -webkit-text-fill-color: #f8fafc !important;
    background-color: transparent !important;
    font-family: 'Outfit', sans-serif !important;
}

/* Sidebar Select Box styling override */
div[data-baseweb="select"] > div {
    background-color: #121526 !important;
    border: 2px solid rgba(255, 255, 255, 0.12) !important;
    border-radius: 12px !important;
    color: #f8fafc !important;
}

/* Expander background styling */
div[data-testid="stExpander"] {
    background-color: rgba(18, 21, 38, 0.6) !important;
    border: 1px solid rgba(255, 255, 255, 0.1) !important;
    border-radius: 16px !important;
    backdrop-filter: blur(10px) !important;
}

/* Style all standard Buttons to look premium & dark by default */
div.stButton > button {
    background-color: #121526 !important;
    color: #e2e8f0 !important;
    border: 2px solid rgba(255, 255, 255, 0.12) !important;
    border-radius: 14px !important;
    padding: 10px 18px !important;
    font-weight: 600 !important;
    font-size: 0.9rem !important;
    transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1) !important;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3) !important;
    height: 44px !important;
}
div.stButton > button:hover {
    background-color: var(--accent-soft) !important;
    border-color: var(--accent) !important;
    color: var(--accent) !important;
    transform: translateY(-2px) !important;
    box-shadow: 0 6px 16px var(--accent-glow) !important;
}

/* Style download buttons similarly to other buttons */
div.stDownloadButton > button {
    background-color: #121526 !important;
    color: #e2e8f0 !important;
    border: 2px solid rgba(255, 255, 255, 0.12) !important;
    border-radius: 14px !important;
    padding: 10px 18px !important;
    font-weight: 600 !important;
    font-size: 0.9rem !important;
    transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1) !important;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3) !important;
    width: 100% !important;
    height: 44px !important;
}
div.stDownloadButton > button:hover {
    background-color: var(--accent-soft) !important;
    border-color: var(--accent) !important;
    color: var(--accent) !important;
    transform: translateY(-2px) !important;
    box-shadow: 0 6px 16px var(--accent-glow) !important;
}

/* Extract Button (Specific Override to stand out) */
div.extract-btn-container div.stButton > button {
    background: linear-gradient(135deg, var(--accent) 0%, #d97706 100%) !important;
    color: #070913 !important;
    border: none !important;
    font-weight: 700 !important;
    font-size: 1rem !important;
    letter-spacing: 0.03em;
    box-shadow: 0 6px 20px rgba(245, 158, 11, 0.35) !important;
    height: 50px !important;
}
div.extract-btn-container div.stButton > button:hover {
    background: linear-gradient(135deg, #fbbf24 0%, #f59e0b 100%) !important;
    color: #070913 !important;
    box-shadow: 0 8px 25px rgba(245, 158, 11, 0.5) !important;
    transform: translateY(-2px) !important;
}
</style>
''', unsafe_allow_html=True)

# --- SIDEBAR CONTENT ---
with st.sidebar:
    st.markdown('<p style="font-family:\'Space Grotesk\', sans-serif; font-size: 1.4rem; font-weight:700; margin-bottom: 2px; color: #fff;">🎞️ CinemaAI</p>', unsafe_allow_html=True)
    st.markdown('<p style="font-size:0.75rem; color: var(--text-muted); margin-bottom: 24px;">Intelligent Movie Metadata Extractor</p>', unsafe_allow_html=True)
    
    st.markdown('<p style="font-size: 0.72rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.12em; color: var(--text-dim); margin-bottom: 12px;">📊 Live Analytics</p>', unsafe_allow_html=True)
    
    # Calculate Stats
    total_extracted = len(st.session_state.history)
    avg_rating = 0.0
    top_genre = "None"
    
    if total_extracted > 0:
        ratings = [h.get("rating") for h in st.session_state.history if h.get("rating") is not None]
        avg_rating = sum(ratings) / len(ratings) if ratings else 0.0
        
        genres_list = []
        for h in st.session_state.history:
            genres_list.extend(h.get("genre", []))
        if genres_list:
            top_genre = max(set(genres_list), key=genres_list.count)
            
    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f'''
        <div class="stat-pill">
            <div class="num">{total_extracted}</div>
            <div class="lbl">Total Extracted</div>
        </div>
        ''', unsafe_allow_html=True)
    with col2:
        st.markdown(f'''
        <div class="stat-pill">
            <div class="num">{avg_rating:.1f}</div>
            <div class="lbl">Avg Rating</div>
        </div>
        ''', unsafe_allow_html=True)
        
    st.markdown(f'''
    <div class="stat-pill" style="margin-bottom: 24px;">
        <div class="num" style="font-size: 1.15rem; padding: 3px 0;">{top_genre}</div>
        <div class="lbl">Top Genre</div>
    </div>
    ''', unsafe_allow_html=True)
    
    st.markdown('<hr style="border:none; border-top:1px solid rgba(255,255,255,0.06); margin:18px 0;">', unsafe_allow_html=True)
    
    st.markdown('<p style="font-size: 0.72rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.12em; color: var(--text-dim); margin-bottom: 12px;">🕒 Extraction History</p>', unsafe_allow_html=True)
    
    if st.session_state.history:
        for idx, hist in enumerate(st.session_state.history):
            h_title = hist.get("title", "Unknown")
            h_year = hist.get("release_year", "N/A")
            
            if st.button(f"🎬 {h_title} ({h_year})", key=f"hist_btn_{idx}", use_container_width=True):
                st.session_state.extracted_movie = hist
                st.session_state.edited_movie = hist.copy()
                st.session_state.error_msg = None
                st.rerun()
                
        if st.button("🗑️ Clear History", use_container_width=True):
            st.session_state.history = []
            st.session_state.extracted_movie = None
            st.session_state.edited_movie = None
            st.session_state.error_msg = None
            st.rerun()
    else:
        st.markdown('<p style="font-size: 0.8rem; color: var(--text-dim); font-style: italic; text-align: center; margin-top: 10px;">No movies extracted yet.</p>', unsafe_allow_html=True)

# --- HERO HEADER ---
st.markdown(f'''
<div class="hero">
    <div class="hero-left">
        <div class="hero-icon">🎬</div>
        <div>
            <div class="hero-title">CinemaAI Movie Extractor</div>
            <p class="hero-sub">Transform natural language movie reviews or synopses into clean, structured digital tickets.</p>
        </div>
    </div>
    <div class="hero-stats">
        <div class="hero-stat"><div class="num">LLM</div><div class="lbl">Mistral AI</div></div>
        <div class="hero-stat"><div class="num">Pydantic</div><div class="lbl">Parser</div></div>
    </div>
</div>
''', unsafe_allow_html=True)

# --- CHECK MISTRAL API KEY WARNING ---
if not api_key:
    st.warning("⚠️ Mistral API Key (`MISTRAL_API_KEY`) not found in `.env` environment variables. Please check your setup.")

# --- PRESET QUICK-LINKS ---
st.markdown('<p class="preset-chip-title">💡 Quick Presets (Click to Load Demo Text)</p>', unsafe_allow_html=True)
preset_cols = st.columns(len(PRESETS))

for idx, (p_title, p_text) in enumerate(PRESETS.items()):
    with preset_cols[idx]:
        if st.button(p_title, key=f"preset_{idx}", use_container_width=True):
            # Sync key state and text state
            st.session_state.movie_paragraph_input = p_text
            st.session_state.input_text = p_text
            st.rerun()

# --- PARAGRAPH TEXT AREA INPUT ---
# Bound directly to key="movie_paragraph_input"
input_val = st.text_area(
    "Enter a movie paragraph, review, or synopsis:",
    placeholder="Paste a long description here... (e.g. 'The Godfather is a 1972 crime drama movie directed by Francis Ford Coppola. Starring Marlon Brando and Al Pacino... rating is 9.2')",
    height=140,
    key="movie_paragraph_input"
)
st.session_state.input_text = input_val

# --- EXTRACT BUTTON ---
st.markdown('<div class="extract-btn-container">', unsafe_allow_html=True)
extract_clicked = st.button("🚀 Extract Movie Metadata", key="extract_button")
st.markdown('</div>', unsafe_allow_html=True)

# --- EXTRACTION TRIGGER LOGIC ---
if extract_clicked:
    if not api_key:
        st.error("Cannot perform extraction: MISTRAL_API_KEY is not set.")
    elif not st.session_state.input_text.strip():
        st.error("Please provide a paragraph first.")
    else:
        with st.spinner("🔍 Reading paragraph and running structured LLM extraction..."):
            try:
                llm = ChatMistralAI(model="mistral-small-latest")
                
                final_prompt = template.invoke({
                    "paragraph": st.session_state.input_text,
                    "format_instructions": parser.get_format_instructions()
                })
                
                response = llm.invoke(final_prompt)
                parsed_movie = parser.parse(response.content)
                
                # Convert Pydantic object to dict for streamlit session state safety
                movie_dict = parsed_movie.model_dump()
                
                st.session_state.extracted_movie = movie_dict
                st.session_state.edited_movie = movie_dict.copy()
                st.session_state.error_msg = None
                
                # Add to history if unique
                if movie_dict not in st.session_state.history:
                    st.session_state.history.insert(0, movie_dict)
            except Exception as e:
                st.session_state.error_msg = f"Extraction failed: {str(e)}"
                st.session_state.extracted_movie = None
                st.session_state.edited_movie = None

# --- RENDER ERROR MESSAGE IF ANY ---
if st.session_state.error_msg:
    st.error(st.session_state.error_msg)

# --- RENDER TICKET STUB / MOVIE INFOCARD ---
if st.session_state.extracted_movie:
    # Use edited copy for live ticket rendering
    movie = st.session_state.edited_movie
    
    # Calculate stars formatting
    rating_val = movie.get("rating")
    stars_str = ""
    if rating_val is not None:
        try:
            num_stars = min(5, max(0, int(round(rating_val / 2.0))))
            stars_str = "★" * num_stars + "☆" * (5 - num_stars)
        except:
            stars_str = "★★★★★"
            
    rating_display = f"{rating_val:.1f}" if rating_val is not None else "N/A"
    
    # Render Genres
    genres_html = "".join([f'<span class="genre-badge">{g}</span>' for g in movie.get("genre", [])])
    
    # Render beautiful Movie Ticket
    st.markdown(f'''
    <div class="ticket-wrapper">
        <div class="movie-ticket">
            <div class="ticket-body">
                <div class="ticket-header">
                    <span class="ticket-tag">🎬 CINEMA TICKET</span>
                    <h2 class="ticket-title">{movie.get("title", "Unknown Title")}</h2>
                    <div class="ticket-meta">
                        <span>📅 <strong>Year:</strong> {movie.get("release_year", "N/A")}</span>
                        <span>🎬 <strong>Director:</strong> {movie.get("director", "Unknown")}</span>
                    </div>
                </div>
                <div class="ticket-divider"></div>
                <div class="ticket-section-title">Plot Synopsis</div>
                <p class="ticket-plot">{movie.get("summary", "No plot outline provided.")}</p>
                <div class="ticket-divider"></div>
                <div class="ticket-section-title">Genres</div>
                <div class="ticket-genres">
                    {genres_html if genres_html else '<span class="genre-badge">Uncategorized</span>'}
                </div>
                <div class="ticket-divider"></div>
                <div class="ticket-section-title">Principal Cast</div>
                <p class="ticket-cast">🌟 {movie.get("cast", "Not specified")}</p>
            </div>
            <div class="ticket-stub">
                <div style="text-align: center; margin-top: 10px;">
                    <div class="stub-rating-title">CRITIC RATING</div>
                    <div class="stub-rating-val">{rating_display}</div>
                    <div class="stub-stars">{stars_str}</div>
                </div>
                <div style="text-align: center; width: 100%;">
                    <div class="stub-code-label">TICKET NO.</div>
                    <div style="font-family:\'Space Grotesk\', sans-serif; font-size:0.75rem; font-weight:700; color: #fff; margin-bottom: 12px;">#EXT-{str(movie.get("release_year", 2026))[-2:]}{len(movie.get("title", "")):02d}</div>
                    <div class="stub-barcode"></div>
                </div>
            </div>
        </div>
    </div>
    ''', unsafe_allow_html=True)
    
    # --- EDIT & EXPORT CONTROLS CONTAINER ---
    st.markdown("### 🛠️ Interactive Editor & Exports")
    
    with st.expander("Modify Extracted Movie Info Form", expanded=False):
        col_ed1, col_ed2 = st.columns(2)
        with col_ed1:
            edited_title = st.text_input("Title", value=movie.get("title", ""))
            edited_year = st.number_input("Release Year", min_value=1800, max_value=2100, value=int(movie.get("release_year", 2026)))
            edited_director = st.text_input("Director", value=movie.get("director", ""))
            edited_rating = st.number_input("Rating (out of 10)", min_value=0.0, max_value=10.0, step=0.1, value=float(movie.get("rating", 0.0) or 0.0))
        with col_ed2:
            # Genres inputted as list text
            genres_raw = st.text_input("Genres (comma-separated)", value=", ".join(movie.get("genre", [])))
            edited_cast = st.text_area("Cast Members", value=movie.get("cast", ""))
            edited_summary = st.text_area("Summary", value=movie.get("summary", ""), height=100)
            
        # Update session state edited movie dynamically
        st.session_state.edited_movie = {
            "title": edited_title,
            "release_year": int(edited_year),
            "genre": [g.strip() for g in genres_raw.split(",") if g.strip()],
            "director": edited_director,
            "cast": edited_cast,
            "rating": edited_rating if edited_rating > 0 else None,
            "summary": edited_summary
        }
        
        # Apply button to sync the changes back to the actual ticket (so history and exports are updated too)
        if st.button("💾 Apply & Update Ticket"):
            st.session_state.extracted_movie = st.session_state.edited_movie.copy()
            # Update history entry if it exists in history
            for idx, hist in enumerate(st.session_state.history):
                if hist.get("title") == movie.get("title") and hist.get("release_year") == movie.get("release_year"):
                    st.session_state.history[idx] = st.session_state.edited_movie.copy()
            st.toast("✅ Movie details successfully updated!")
            st.rerun()

    # --- DOWNLOADS EXPORT PANEL ---
    export_col1, export_col2 = st.columns(2)
    
    with export_col1:
        # Download JSON
        json_str = json.dumps(st.session_state.edited_movie, indent=4)
        st.download_button(
            label="📥 Download Structured JSON Data",
            data=json_str,
            file_name=f"{st.session_state.edited_movie.get('title', 'movie')}_metadata.json",
            mime="application/json",
            use_container_width=True
        )
        
    with export_col2:
        # Download Markdown
        md_content = f"""# {st.session_state.edited_movie.get('title')} ({st.session_state.edited_movie.get('release_year')})
- **Director:** {st.session_state.edited_movie.get('director')}
- **Rating:** {st.session_state.edited_movie.get('rating')}/10
- **Genres:** {', '.join(st.session_state.edited_movie.get('genre', []))}
- **Principal Cast:** {st.session_state.edited_movie.get('cast')}

## Synopsis
{st.session_state.edited_movie.get('summary')}
"""
        st.download_button(
            label="📝 Export Markdown Poster Details",
            data=md_content,
            file_name=f"{st.session_state.edited_movie.get('title', 'movie')}_details.md",
            mime="text/markdown",
            use_container_width=True
        )
