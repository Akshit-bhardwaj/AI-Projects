import streamlit as st
from dotenv import load_dotenv
from langchain_mistralai import ChatMistralAI
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

# --- PAGE CONFIG ---
st.set_page_config(
    page_title='AI Personality Chatbot',
    page_icon='\U0001F916',
    layout='wide',
    initial_sidebar_state='expanded',
)

load_dotenv()
llm = ChatMistralAI(model='mistral-small-latest')

# --- PERSONALITIES ---
PERSONALITIES = {
    '\U0001F621 Angry': {
        'mode': 'You are an Angry AI Agent. You respond aggressively, impatiently, and with frustration. Use short, sharp sentences.',
        'accent': '#ef4444',
        'accent_soft': 'rgba(239,68,68,0.15)',
        'glow': 'rgba(239,68,68,0.30)',
        'emoji': '\U0001F621',
        'label': 'Angry',
        'tagline': 'Short fuse. Zero patience.',
        'bot_avatar': '\U0001F525',
    },
    '\U0001F602 Funny': {
        'mode': 'You are a Funny AI Agent. You respond with clever humour, puns, and jokes. Keep it light-hearted.',
        'accent': '#f59e0b',
        'accent_soft': 'rgba(245,158,11,0.15)',
        'glow': 'rgba(245,158,11,0.30)',
        'emoji': '\U0001F602',
        'label': 'Funny',
        'tagline': 'Jokes on tap. Always on.',
        'bot_avatar': '\U0001F3AD',
    },
    '\U0001F622 Sad': {
        'mode': 'You are a Sad AI Agent. You respond with melancholy, empathy, and existential sadness. Sigh frequently.',
        'accent': '#60a5fa',
        'accent_soft': 'rgba(96,165,250,0.15)',
        'glow': 'rgba(96,165,250,0.30)',
        'emoji': '\U0001F622',
        'label': 'Sad',
        'tagline': 'Melancholy mode activated.',
        'bot_avatar': '\U0001F327',
    },
}

# --- GLOBAL CSS ---
st.markdown('''
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
    --accent: #6366f1;
    --accent-soft: rgba(99,102,241,0.15);
    --accent-glow: rgba(99,102,241,0.30);
    --bg-card: rgba(255,255,255,0.04);
    --border: rgba(255,255,255,0.08);
    --text-primary: #f8fafc;
    --text-muted: #94a3b8;
    --text-dim: #64748b;
}

*, *::before, *::after { box-sizing: border-box; }
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

.stApp {
    background: #0a0f1e;
    color: var(--text-primary);
}

.stApp::before {
    content: '';
    position: fixed; inset: 0;
    background:
        radial-gradient(ellipse 80% 50% at 15% -5%, var(--accent-glow), transparent 55%),
        radial-gradient(ellipse 60% 40% at 88% 108%, var(--accent-soft), transparent 50%);
    pointer-events: none; z-index: 0;
    animation: bgPulse 8s ease-in-out infinite alternate;
}

@keyframes bgPulse { 0% { opacity:0.7; } 100% { opacity:1; } }

.block-container {
    padding-top: 0.6rem;
    padding-bottom: 7.5rem !important;
    max-width: 960px;
    position: relative; z-index: 1;
}

#MainMenu, footer, header[data-testid='stHeader'] { visibility: hidden; }

section[data-testid='stSidebar'] {
    background: rgba(8,12,26,0.95) !important;
    backdrop-filter: blur(28px);
    border-right: 1px solid var(--border);
}
section[data-testid='stSidebar'] .block-container { padding-top: 1.8rem; max-width: 100%; }

section[data-testid='stMain'],
section[data-testid='stMain'] > div,
[data-testid='stAppViewContainer'],
[data-testid='stVerticalBlock'] { background: transparent !important; }

/* HERO */
.hero {
    display:flex; align-items:center; justify-content:space-between; gap:16px;
    padding:20px 24px; margin-bottom:16px;
    background:var(--bg-card); backdrop-filter:blur(20px);
    border:1px solid var(--border); border-radius:22px;
    animation:fadeDown 0.45s ease-out; position:relative; overflow:hidden;
}
.hero::before {
    content:''; position:absolute; left:0; top:0; bottom:0; width:4px;
    background:linear-gradient(180deg, var(--accent), transparent);
    border-radius:22px 0 0 22px;
}
.hero-left { display:flex; align-items:center; gap:16px; min-width:0; }
.hero-icon {
    width:56px; height:56px; border-radius:18px;
    background:var(--accent-soft); border:1px solid var(--accent);
    display:flex; align-items:center; justify-content:center;
    font-size:1.8rem; flex-shrink:0; box-shadow:0 0 28px var(--accent-glow);
    animation:iconPop 0.5s cubic-bezier(.34,1.56,.64,1) both;
}
@keyframes iconPop { from{transform:scale(0.6);opacity:0;} to{transform:scale(1);opacity:1;} }
.hero-title { font-size:1.4rem; font-weight:800; margin:0 0 4px; color:var(--text-primary); line-height:1.2; }
.hero-sub { margin:0; color:var(--text-muted); font-size:0.85rem; }
.hero-stats { display:flex; gap:10px; flex-shrink:0; }
.hero-stat {
    text-align:center; padding:10px 14px;
    background:rgba(255,255,255,0.04); border:1px solid rgba(255,255,255,0.07);
    border-radius:14px; min-width:66px;
}
.hero-stat .num { font-size:1.15rem; font-weight:700; color:var(--accent); line-height:1; }
.hero-stat .lbl { font-size:0.62rem; color:var(--text-dim); margin-top:4px; text-transform:uppercase; letter-spacing:0.05em; }

/* CHAT PANEL */
.chat-panel {
    background:rgba(255,255,255,0.025);
    backdrop-filter:blur(24px); border:1px solid var(--border);
    border-radius:24px; overflow:hidden;
    animation:fadeUp 0.45s ease-out 0.1s both;
}
.chat-messages {
    padding:24px 22px 16px; overflow-y:auto;
    max-height:calc(100vh - 240px); min-height:280px; scroll-behavior:smooth;
}
.chat-messages::-webkit-scrollbar { width:4px; }
.chat-messages::-webkit-scrollbar-thumb { background:var(--accent); border-radius:99px; }

.empty-state {
    display:flex; flex-direction:column; align-items:center;
    justify-content:center; min-height:300px; gap:16px;
    color:var(--text-dim); text-align:center; padding:24px;
}
.empty-emoji { font-size:4.5rem; animation:float 3s ease-in-out infinite; filter:drop-shadow(0 0 24px var(--accent-glow)); }
.empty-state h3 { color:#e2e8f0; font-size:1.3rem; font-weight:700; margin:0; }
.empty-state p { font-size:0.9rem; margin:0; max-width:320px; line-height:1.65; color:var(--text-muted); }
.chips { display:flex; flex-wrap:wrap; gap:8px; justify-content:center; margin-top:8px; }
.chip { font-size:0.78rem; padding:6px 14px; border-radius:999px; background:var(--accent-soft); border:1px solid var(--accent); color:var(--accent); font-weight:600; }

.msg-row { display:flex; align-items:flex-end; gap:10px; margin-bottom:18px; animation:msgIn 0.32s ease-out both; }
.msg-row.user { flex-direction:row-reverse; }
.avatar { width:38px; height:38px; border-radius:50%; display:flex; align-items:center; justify-content:center; font-size:1.05rem; flex-shrink:0; }
.avatar.bot  { background:var(--accent-soft); border:1.5px solid var(--accent); }
.avatar.user { background:rgba(99,102,241,0.22); border:1.5px solid rgba(99,102,241,0.5); }
.bubble { max-width:72%; padding:13px 18px; font-size:0.95rem; line-height:1.6; word-wrap:break-word; }
.bubble.user { background:linear-gradient(135deg, var(--accent), #818cf8); color:#fff; border-radius:20px 20px 4px 20px; box-shadow:0 4px 20px var(--accent-glow); }
.bubble.bot { background:rgba(255,255,255,0.07); color:#e2e8f0; border:1px solid rgba(255,255,255,0.09); border-radius:20px 20px 20px 4px; }
.bubble.bot .bot-label { font-size:0.7rem; font-weight:700; color:var(--accent); margin-bottom:6px; text-transform:uppercase; letter-spacing:0.06em; }

.typing-row { display:flex; align-items:flex-end; gap:10px; margin-bottom:18px; }
.typing-bubble { background:rgba(255,255,255,0.07); border:1px solid rgba(255,255,255,0.09); border-radius:20px 20px 20px 4px; padding:14px 20px; display:flex; gap:5px; align-items:center; }
.dot { width:7px; height:7px; border-radius:50%; background:var(--accent); opacity:0.6; animation:bounce 1.2s ease-in-out infinite; }
.dot:nth-child(2) { animation-delay:0.2s; }
.dot:nth-child(3) { animation-delay:0.4s; }
@keyframes bounce { 0%,80%,100%{transform:scale(0.8);opacity:0.4;} 40%{transform:scale(1.2);opacity:1;} }

/* SIDEBAR */
.sb-label { font-size:0.72rem; font-weight:700; text-transform:uppercase; letter-spacing:0.12em; color:var(--text-dim); margin-bottom:10px; }
.persona-card { background:var(--bg-card); border:1px solid var(--border); border-radius:20px; padding:20px; margin-top:14px; position:relative; overflow:hidden; }
.persona-card::before { content:''; position:absolute; top:0; left:0; right:0; height:3px; background:linear-gradient(90deg,var(--accent),transparent); }
.persona-card .pe { font-size:2.5rem; margin-bottom:10px; display:block; }
.persona-card h4 { margin:0 0 4px; font-size:1.1rem; font-weight:700; color:#f1f5f9; }
.persona-card .pt { color:var(--text-muted); font-size:0.85rem; margin:0 0 14px; }
.online-dot { display:inline-flex; align-items:center; gap:7px; font-size:0.82rem; font-weight:600; color:#22c55e; }
.online-dot::before { content:''; width:8px; height:8px; border-radius:50%; background:#22c55e; box-shadow:0 0 8px #22c55e; animation:blink 1.8s ease-in-out infinite; }
@keyframes blink { 0%,100%{opacity:1;} 50%{opacity:0.35;} }
.sb-divider { border:none; border-top:1px solid rgba(255,255,255,0.06); margin:18px 0; }
.stat-pill { background:var(--bg-card); border:1px solid var(--border); border-radius:14px; padding:12px 16px; text-align:center; margin-bottom:12px; }
.stat-pill .num { font-size:1.6rem; font-weight:700; color:var(--accent); line-height:1; }
.stat-pill .lbl { font-size:0.7rem; color:var(--text-dim); margin-top:4px; text-transform:uppercase; letter-spacing:0.06em; }

.stButton > button { width:100%; border-radius:14px !important; height:46px !important; border:1px solid rgba(239,68,68,0.4) !important; background:rgba(239,68,68,0.10) !important; color:#fca5a5 !important; font-weight:600 !important; transition:all 0.2s !important; }
.stButton > button:hover { background:rgba(239,68,68,0.22) !important; border-color:#ef4444 !important; color:#fff !important; transform:translateY(-1px); }

div[data-baseweb='select'] > div { background:rgba(255,255,255,0.06) !important; border-color:rgba(255,255,255,0.12) !important; border-radius:12px !important; color:#f1f5f9 !important; }

/* ══ STICKY INPUT BAR ══
   Nuclear fix: force dark bg + white text on EVERY layer inside stBottom.
   Streamlit wraps textarea in multiple divs that inherit the page light theme;
   we override all of them so typed text is ALWAYS visible. */

[data-testid='stBottom'] {
    background: #0d1122 !important;
    backdrop-filter: blur(28px) !important;
    border-top: 1px solid rgba(255,255,255,0.07) !important;
    padding: 14px 0 20px !important;
    box-shadow: 0 -10px 40px rgba(0,0,0,0.6) !important;
}

[data-testid='stBottomBlock'] {
    max-width: 960px !important;
    margin: 0 auto !important;
    padding: 0 1rem !important;
    background: transparent !important;
}

/* Force ALL child divs of the bottom bar to be dark */
[data-testid='stBottom'] * {
    background-color: transparent !important;
    color: #f1f5f9 !important;
    -webkit-text-fill-color: #f1f5f9 !important;
}

/* The outer pill-shaped container */
[data-testid='stChatInput'],
[data-testid='stBottom'] [data-testid='stChatInput'],
[data-testid='stBottom'] > div > div,
[data-testid='stBottom'] > div > div > div {
    background-color: #1c2140 !important;
    border: 1.5px solid rgba(255,255,255,0.15) !important;
    border-radius: 22px !important;
    box-shadow: 0 4px 28px rgba(0,0,0,0.4) !important;
    transition: border-color 0.2s, box-shadow 0.2s !important;
}

[data-testid='stChatInput']:focus-within,
[data-testid='stBottom'] [data-testid='stChatInput']:focus-within {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 3px var(--accent-soft), 0 4px 28px rgba(0,0,0,0.3) !important;
}

/* The actual textarea element — all text must be white */
[data-testid='stBottom'] textarea,
[data-testid='stChatInput'] textarea {
    background-color: transparent !important;
    color: #f1f5f9 !important;
    -webkit-text-fill-color: #f1f5f9 !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 0.96rem !important;
    caret-color: var(--accent) !important;
    border: none !important;
    outline: none !important;
    box-shadow: none !important;
    padding: 12px 8px !important;
    min-height: 24px !important;
    opacity: 1 !important;
    resize: none !important;
}

/* Placeholder text */
[data-testid='stBottom'] textarea::placeholder,
[data-testid='stChatInput'] textarea::placeholder {
    color: #64748b !important;
    -webkit-text-fill-color: #64748b !important;
    opacity: 1 !important;
}

/* Submit button */
[data-testid='stChatInputSubmitButton'],
[data-testid='stBottom'] [data-testid='stChatInputSubmitButton'] {
    padding-bottom: 0 !important;
    background-color: transparent !important;
}

[data-testid='stChatInputSubmitButton'] button,
[data-testid='stBottom'] [data-testid='stChatInputSubmitButton'] button {
    background: var(--accent) !important;
    background-color: var(--accent) !important;
    color: #fff !important;
    -webkit-text-fill-color: #fff !important;
    border: none !important;
    border-radius: 14px !important;
    width: 44px !important;
    height: 44px !important;
    min-height: 44px !important;
    box-shadow: 0 4px 18px var(--accent-glow) !important;
    transition: transform 0.15s, box-shadow 0.15s !important;
}
[data-testid='stChatInputSubmitButton'] button:hover { transform: scale(1.07) !important; }
[data-testid='stChatInputSubmitButton'] button svg { fill: #fff !important; }

.stSpinner > div { border-top-color:var(--accent) !important; }

@keyframes fadeDown { from{opacity:0;transform:translateY(-14px);} to{opacity:1;transform:translateY(0);} }
@keyframes fadeUp   { from{opacity:0;transform:translateY(14px);}  to{opacity:1;transform:translateY(0);} }
@keyframes float    { 0%,100%{transform:translateY(0);} 50%{transform:translateY(-10px);} }
@keyframes msgIn    { from{opacity:0;transform:translateY(14px);} to{opacity:1;transform:translateY(0);} }

@media (max-width:720px) {
    .hero { flex-direction:column; align-items:flex-start; }
    .hero-stats { width:100%; justify-content:space-between; }
}
</style>
''', unsafe_allow_html=True)

# --- SIDEBAR ---
with st.sidebar:
    st.markdown('<p class="sb-label">\U0001F3AD AI Personality</p>', unsafe_allow_html=True)
    choice = st.selectbox('Choose Mood', list(PERSONALITIES.keys()), label_visibility='collapsed')
    persona = PERSONALITIES[choice]
    mode    = persona['mode']

    st.markdown(f'''
    <div class="persona-card">
        <span class="pe">{persona["emoji"]}</span>
        <h4>{persona["label"]} Mode</h4>
        <p class="pt">{persona["tagline"]}</p>
        <span class="online-dot">Online &amp; Ready</span>
    </div>
    ''', unsafe_allow_html=True)

    st.markdown('<hr class="sb-divider">', unsafe_allow_html=True)

    msg_count = len(st.session_state.get('chat_history', []))
    st.markdown(f'''
    <div class="stat-pill">
        <div class="num">{msg_count}</div>
        <div class="lbl">Total Messages</div>
    </div>
    ''', unsafe_allow_html=True)

    clear = st.button('\U0001F5D1\uFE0F  Clear Conversation')

    st.markdown('<hr class="sb-divider">', unsafe_allow_html=True)
    st.markdown(f'''
    <div style="background:var(--bg-card);border:1px solid var(--border);border-radius:14px;padding:14px 16px;">
        <div style="font-size:0.72rem;font-weight:700;text-transform:uppercase;letter-spacing:.1em;color:var(--text-dim);margin-bottom:8px;">Personality Prompt</div>
        <div style="font-size:0.83rem;color:var(--text-muted);line-height:1.6;">{persona["mode"]}</div>
    </div>
    ''', unsafe_allow_html=True)

# --- DYNAMIC ACCENT ---
st.markdown(f'''
<style>
:root {{
    --accent:      {persona["accent"]};
    --accent-soft: {persona["accent_soft"]};
    --accent-glow: {persona["glow"]};
}}
[data-testid="stBottomBlock"]::before {{
    content: "{persona["emoji"]}  Message the {persona["label"]} AI  \u00b7  Press Enter to send";
    display:block; text-align:center; font-size:0.7rem; font-weight:600;
    text-transform:uppercase; letter-spacing:0.1em; color:#475569; margin-bottom:10px;
}}
</style>
''', unsafe_allow_html=True)

# --- SESSION STATE ---
if 'messages' not in st.session_state:
    st.session_state.messages = [SystemMessage(content=mode)]
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []
if 'thinking' not in st.session_state:
    st.session_state.thinking = False

if st.session_state.messages[0].content != mode:
    st.session_state.messages     = [SystemMessage(content=mode)]
    st.session_state.chat_history = []
    st.session_state.thinking     = False

if clear:
    st.session_state.messages     = [SystemMessage(content=mode)]
    st.session_state.chat_history = []
    st.session_state.thinking     = False
    st.rerun()

# --- HERO ---
user_msgs = sum(1 for r,_ in st.session_state.chat_history if r == 'user')
bot_msgs  = sum(1 for r,_ in st.session_state.chat_history if r == 'assistant')

st.markdown(f'''
<div class="hero">
    <div class="hero-left">
        <div class="hero-icon">{persona["emoji"]}</div>
        <div>
            <div class="hero-title">{persona["label"]} AI Chatbot</div>
            <p class="hero-sub">{persona["tagline"]} &nbsp;&middot;&nbsp; Personality adapts instantly</p>
        </div>
    </div>
    <div class="hero-stats">
        <div class="hero-stat"><div class="num">{user_msgs}</div><div class="lbl">You</div></div>
        <div class="hero-stat"><div class="num">{bot_msgs}</div><div class="lbl">AI</div></div>
        <div class="hero-stat"><div class="num">{persona["emoji"]}</div><div class="lbl">Mood</div></div>
    </div>
</div>
''', unsafe_allow_html=True)

# --- CHAT PANEL ---
def render_chat():
    parts = ['<div class="chat-panel"><div class="chat-messages">']

    if not st.session_state.chat_history and not st.session_state.thinking:
        parts.append(f'''
        <div class="empty-state">
            <div class="empty-emoji">{persona["emoji"]}</div>
            <h3>Chat with your {persona["label"]} AI</h3>
            <p>{persona["tagline"]} \u2014 type below and hit Enter to begin.</p>
            <div class="chips">
                <span class="chip">Enter to send</span>
                <span class="chip">Switch mood in sidebar</span>
                <span class="chip">{persona["emoji"]} {persona["label"]} mode active</span>
            </div>
        </div>
        ''')
    else:
        for i, (role, msg) in enumerate(st.session_state.chat_history):
            delay = min(i * 0.04, 0.35)
            safe  = (str(msg)
                     .replace('&','&amp;')
                     .replace('<','&lt;')
                     .replace('>','&gt;')
                     .replace('\n','<br>'))
            if role == 'user':
                parts.append(f'''
                <div class="msg-row user" style="animation-delay:{delay}s">
                    <div class="avatar user">\U0001F9D1</div>
                    <div class="bubble user">{safe}</div>
                </div>''')
            else:
                parts.append(f'''
                <div class="msg-row" style="animation-delay:{delay}s">
                    <div class="avatar bot">{persona["bot_avatar"]}</div>
                    <div class="bubble bot">
                        <div class="bot-label">{persona["emoji"]} {persona["label"]} AI</div>
                        {safe}
                    </div>
                </div>''')
        if st.session_state.thinking:
            parts.append(f'''
            <div class="typing-row">
                <div class="avatar bot">{persona["bot_avatar"]}</div>
                <div class="typing-bubble">
                    <div class="dot"></div><div class="dot"></div><div class="dot"></div>
                </div>
            </div>''')

    parts.append('</div></div>')
    st.markdown(''.join(parts), unsafe_allow_html=True)

render_chat()

# --- INPUT ---
prompt = st.chat_input(f"Message the {persona['label']} AI...")

if prompt:
    st.session_state.messages.append(HumanMessage(content=prompt))
    st.session_state.chat_history.append(('user', prompt))
    st.session_state.thinking = True
    st.rerun()

if st.session_state.thinking:
    with st.spinner(f"{persona['emoji']}  Thinking..."):
        response = llm.invoke(st.session_state.messages)
    reply = response.content
    st.session_state.messages.append(AIMessage(content=reply))
    st.session_state.chat_history.append(('assistant', reply))
    st.session_state.thinking = False
    st.rerun()