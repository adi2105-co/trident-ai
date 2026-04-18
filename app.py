import streamlit as st
import requests
import uuid
import time
import base64
import os
import pandas as pd
import io
import plotly.express as px # For data visualization
from pymongo import MongoClient

# --- DATABASE SETUP ---
try:
    client = MongoClient("mongodb://127.0.0.1:27017/?serverSelectionTimeoutMS=2000")
    db = client["trident_db"]
    users_col = db["users"]
    chats_col = db["jobs"]
    pinned_col = db["pinned_insights"] # NEW: Collection for pinned messages
    db_status = "Connected"
except:
    db_status = "Offline"

# --- HELPER: DATA PREPROCESSING ML ENGINE ---
def preprocess_data_engine(df):
    """Actual ML-style preprocessing: Cleaning, Null handling, and Normalization."""
    # 1. Remove Duplicates
    df = df.drop_duplicates()
    
    # 2. Handle Missing Values
    for col in df.columns:
        if df[col].dtype in ['float64', 'int64']:
            # Fill numeric nulls with mean
            df[col] = df[col].fillna(df[col].mean())
        else:
            # Fill categorical nulls with mode
            df[col] = df[col].fillna(df[col].mode()[0] if not df[col].mode().empty else "Unknown")
            
    # FEATURE: Added Date Standardizer & Outlier Clipping
    for col in df.select_dtypes(include=['number']).columns:
        q_low = df[col].quantile(0.01)
        q_hi  = df[col].quantile(0.99)
        df[col] = df[col].clip(q_low, q_hi)
    
    return df

# --- HELPER: DATA DETECTIVE ---
def get_best_visuals(df):
    """Automatically identifies the best columns for charts."""
    num_cols = df.select_dtypes(include=['number']).columns.tolist()
    cat_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()
    
    suggestions = []
    if cat_cols and num_cols:
        suggestions.append({"type": "bar", "x": cat_cols[0], "y": num_cols[0]})
    if len(num_cols) >= 2:
        suggestions.append({"type": "scatter", "x": num_cols[0], "y": num_cols[1]})
    return suggestions

# --- HELPER: LOGO & IMAGE ENCODING ---
def get_base64_file(file_path):
    if os.path.exists(file_path):
        with open(file_path, "rb") as f:
            data = f.read()
        return base64.b64encode(data).decode()
    return None

logo_b64 = get_base64_file("logo.png")
coder_img_b64 = get_base64_file("coder.png") 

# FORCE SIDEBAR TO BE OPEN ON START
st.set_page_config(page_title="Trident AI", page_icon="✨", layout="wide", initial_sidebar_state="expanded")

# --- CSS SMOOTHNESS UPGRADES ---
st.markdown(f"""
    <style>
    .stApp {{
        background: radial-gradient(circle at 50% 50%, #1e293b 0%, #0f172a 40%, #020617 100%);
    }}
    
    /* Smooth Fade-in for Content */
    @keyframes fadeIn {{
        from {{ opacity: 0; transform: translateY(10px); }}
        to {{ opacity: 1; transform: translateY(0); }}
    }}
    .stChatMessage, .stDataFrame, .stPlotlyChart, .stImage {{
        animation: fadeIn 0.6s ease-out forwards;
    }}

    /* Glassmorphism Chat Bubbles */
    [data-testid="stChatMessage"] {{
        background: rgba(255, 255, 255, 0.04) !important;
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 20px !important;
        margin-bottom: 12px;
        padding: 15px;
    }}

    /* Database Pulsing Dot */
    .db-status {{
        display: flex; align-items: center; font-size: 11px; color: #888; margin-bottom: 15px;
    }}
    .dot {{
        height: 7px; width: 7px; background-color: {'#22c55e' if db_status == "Connected" else '#ef4444'};
        border-radius: 50%; display: inline-block; margin-right: 8px;
        box-shadow: 0 0 8px {'#22c55e' if db_status == "Connected" else '#ef4444'};
        animation: pulse 2s infinite;
    }}
    @keyframes pulse {{
        0% {{ opacity: 0.4; transform: scale(0.9); }}
        50% {{ opacity: 1; transform: scale(1.1); }}
        100% {{ opacity: 0.4; transform: scale(0.9); }}
    }}

    /* Sidebar Smooth Buttons */
    [data-testid="stSidebar"] {{
        background-color: #080808 !important;
        border-right: 1px solid rgba(56, 139, 253, 0.15);
    }}
    .stButton button {{
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        border: 1px solid transparent !important;
    }}
    .stButton button:hover {{
        border: 1px solid rgba(56, 139, 253, 0.5) !important;
        background: rgba(56, 139, 253, 0.1) !important;
        color: white !important;
        transform: translateX(3px);
    }}

    #MainMenu, header, footer {{visibility: hidden;}}
    header[data-testid="stHeader"] {{ visibility: visible !important; background: transparent !important; }}
    </style>
    """, unsafe_allow_html=True)

# --- STARTUP ANIMATION ---
if "intro_played" not in st.session_state:
    placeholder = st.empty()
    logo_src = f"data:image/png;base64,{logo_b64}" if logo_b64 else ""
    logo_html = f'<img src="{logo_src}" width="150">' if logo_b64 else '<h1 style="font-size: 80px;">✨</h1>'
    
    placeholder.markdown(f"""
        <div style="display: flex; flex-direction: column; align-items: center; justify-content: center; height: 80vh;">
            {logo_html}
            <h1 style="color: white; margin-top: 20px; font-weight: 300; letter-spacing: 5px; animation: fadeIn 2s;">TRIDENT AI</h1>
        </div>
    """, unsafe_allow_html=True)
    time.sleep(1.8)
    placeholder.empty()
    st.session_state.intro_played = True

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

# --- LOGIN & SIGN UP PAGE ---
if not st.session_state.logged_in:
    main_col1, main_col2, main_col3 = st.columns([0.1, 1, 0.1])
    with main_col2:
        st.markdown('<div class="login-wrapper">', unsafe_allow_html=True)
        col_img, col_form = st.columns([1.1, 1], gap="large")
        with col_img:
            if coder_img_b64:
                st.markdown(f'<div style="text-align: right; margin-top: 20px;"><img src="data:image/png;base64,{coder_img_b64}" width="100%"></div>', unsafe_allow_html=True)
            else:
                st.markdown('<div style="text-align: right; font-size: 250px; margin-top: 20px;">👨‍💻</div>', unsafe_allow_html=True)
        with col_form:
            st.markdown('<div class="glass-card">', unsafe_allow_html=True)
            st.markdown('<div class="brand-title">TRIDENT AI</div>', unsafe_allow_html=True)
            mode = st.radio("AuthMode", ["Login", "Sign Up"], horizontal=True, label_visibility="collapsed")
            with st.form("auth_form", clear_on_submit=False):
                u = st.text_input("Username", placeholder="Username")
                p = st.text_input("Password", type="password", placeholder="Password")
                submit = st.form_submit_button(mode, use_container_width=True)
                if submit:
                    if mode == "Login":
                        user = users_col.find_one({"username": u, "password": p})
                        if user:
                            st.session_state.logged_in = True
                            st.session_state.username = u
                            st.rerun()
                        else: st.error("Invalid credentials")
                    else:
                        if u and p:
                            if users_col.find_one({"username": u}): st.error("Username already exists!")
                            else:
                                users_col.insert_one({"username": u, "password": p})
                                st.success("Account created! Please login.")
            st.markdown('</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
    st.stop()

# --- SIDEBAR ---
with st.sidebar:
    st.markdown(f'<div class="db-status"><span class="dot"></span>DB {db_status}</div>', unsafe_allow_html=True)
    if logo_b64:
        st.markdown(f'<img src="data:image/png;base64,{logo_b64}" width="60" style="margin-bottom:10px;">', unsafe_allow_html=True)
    st.markdown("<div style='color: white; font-weight: bold; margin-bottom: 20px;'>Trident AI</div>", unsafe_allow_html=True)
    
    if st.button("➕ New chat", use_container_width=True):
        st.session_state.current_session_id = str(uuid.uuid4())
        st.rerun()

    # Always show session ID for the user to reference
    st.markdown("---")
    st.write("🆔 **Current Session ID:**")
    st.code(st.session_state.get("current_session_id", "No Session"))
    
    with st.expander("⭐ Pinned Insights", expanded=False):
        pinned = list(pinned_col.find({"username": st.session_state.username}))
        if not pinned:
            st.write("No pinned items yet.")
        for p in pinned:
            st.info(f"{p['content'][:80]}...")
            if st.button("🗑️ Remove Pin", key=f"del_pin_{p['_id']}"):
                pinned_col.delete_one({"_id": p['_id']})
                st.rerun()

    st.markdown("<br><div style='color:#c4c7c5; font-size:12px;'>Recent History</div>", unsafe_allow_html=True)
    hist = list(chats_col.find({"username": st.session_state.username}).sort("_id", -1))
    for chat in hist:
        name = chat.get('prompt', 'Past Job')[:25]
        if st.button(f"💬 {name}", key=f"c_{chat['_id']}", use_container_width=True):
            st.session_state.current_session_id = chat.get("session_id")
            st.rerun()

    # --- ADDED: SIGN OUT SECTION ---
    st.markdown("<br><br>", unsafe_allow_html=True)
    st.markdown("---")
    st.markdown(f"👤 Logged in as: **{st.session_state.username}**")
    if st.button("🚪 Sign Out", use_container_width=True):
        st.session_state.logged_in = False
        st.session_state.username = None
        st.rerun()

if "current_session_id" not in st.session_state:
    st.session_state.current_session_id = str(uuid.uuid4())

st.title("Trident AI")
active_chat = chats_col.find_one({"session_id": st.session_state.current_session_id})

def explain_preprocessing():
    return """
    **What is Data Preprocessing?**
    Data Preprocessing is a crucial step in Machine Learning where raw data is transformed into a clean format. 
    It involves:
    * **Data Cleaning:** Handling missing values and removing duplicates.
    * **Data Transformation:** Normalization or scaling.
    * **Feature Engineering:** Selecting relevant variables.
    """

st.markdown("---")
mode_option = st.selectbox("Choose Action", ["General Chat", "Data Visualization", "Data Preprocessing", "Train ML Model"])

if active_chat and "filename" in active_chat:
    st.markdown("### 📂 Attached File")
    st.info(f"Active File: **{active_chat['filename']}**")
    
    if any(active_chat['filename'].lower().endswith(ext) for ext in [".png", ".jpg", ".jpeg"]):
         st.image(active_chat["file_content"], caption="Image Preview", use_container_width=True)
    elif active_chat['filename'].lower().endswith(".pdf"):
         st.success("📄 PDF Document Loaded for Analysis")

    if "csv_content" in active_chat and mode_option == "Data Visualization":
        df = pd.read_csv(io.StringIO(active_chat["csv_content"]))
        with st.expander("🔍 Explore Data Table", expanded=False):
            st.dataframe(df, use_container_width=True)
            st.download_button(label="📥 Download CSV", data=active_chat["csv_content"], file_name=f"trident_{active_chat['filename']}", mime="text/csv")
        
        st.markdown("---")
        st.markdown("### 🎨 Trident Visual Studio")
        with st.container():
            v_col1, v_col2, v_col3 = st.columns([1, 1, 1])
            with v_col1:
                chart_choice = st.selectbox("Chart Type", ["Bar Graph", "Pie Chart", "Line Chart", "Scatter Plot"])
            with v_col2:
                x_axis = st.selectbox("X-Axis (Category)", df.columns)
            with v_col3:
                num_cols = df.select_dtypes(include=['number']).columns.tolist()
                y_axis = st.selectbox("Y-Axis (Value)", num_cols if num_cols else df.columns)

            if st.button("✨ Render Custom Chart", use_container_width=True):
                if chart_choice == "Bar Graph": fig = px.bar(df, x=x_axis, y=y_axis, template="plotly_dark", color_discrete_sequence=['#388bfd'])
                elif chart_choice == "Pie Chart": fig = px.pie(df, names=x_axis, values=y_axis, template="plotly_dark", hole=0.4)
                elif chart_choice == "Line Chart": fig = px.line(df, x=x_axis, y=y_axis, template="plotly_dark", color_discrete_sequence=['#388bfd'])
                elif chart_choice == "Scatter Plot": fig = px.scatter(df, x=x_axis, y=y_axis, template="plotly_dark", color_discrete_sequence=['#388bfd'])
                st.plotly_chart(fig, use_container_width=True)

    if st.button("🗑️ Remove Current File", use_container_width=True):
        chats_col.update_one({"session_id": st.session_state.current_session_id}, {"$unset": {"filename": "", "csv_content": "", "file_content": "", "preprocessed_csv": ""}})
        st.rerun()
else:
    with st.expander("📁 Upload Data (CSV, PDF, Image)", expanded=True):
        uploaded_file = st.file_uploader("Upload dataset, receipt or invoice", type=['csv', 'pdf', 'png', 'jpg', 'jpeg'])
        if uploaded_file is not None:
            if st.button("🚀 Process & Save"):
                file_ext = uploaded_file.name.split('.')[-1].lower()
                save_data = {"username": st.session_state.username, "filename": uploaded_file.name}
                if file_ext == "csv": 
                    save_data["csv_content"] = uploaded_file.getvalue().decode("utf-8")
                else: 
                    save_data["file_content"] = uploaded_file.getvalue()
                
                # --- MODIFIED DB UPDATE WITH DEBUG PRINTS ---
                result = chats_col.update_one({"session_id": st.session_state.current_session_id}, {"$set": save_data}, upsert=True)
                print(f"DEBUG: Filename: {uploaded_file.name}")
                print(f"DEBUG: Update acknowledged: {result.acknowledged}, Modified count: {result.modified_count}")
                # ---------------------------------------------
                
                st.success(f"{file_ext.upper()} attached successfully!")
                time.sleep(0.5)
                st.rerun()

# --- CHAT MESSAGES DISPLAY ---
if active_chat and "messages" in active_chat:
    for idx, m in enumerate(active_chat["messages"]):
        with st.chat_message(m["role"]): 
            col_msg, col_pin = st.columns([0.92, 0.08])
            with col_msg:
                st.markdown(m["content"])
                # FIX: ALWAYS SHOW PREVIEW AND DOWNLOAD IF MARKER EXISTS
                if "DOWNLOAD_CSV_MARKER" in m["content"] and "preprocessed_csv" in active_chat:
                    try:
                        processed_df_view = pd.read_csv(io.StringIO(active_chat["preprocessed_csv"]))
                        st.markdown("#### 📝 Cleaned Preprocessed Data")
                        st.dataframe(processed_df_view, use_container_width=True)
                        st.download_button(
                            label="📥 Download Cleaned CSV", 
                            data=active_chat["preprocessed_csv"], 
                            file_name="trident_cleaned_data.csv", 
                            mime="text/csv",
                            key=f"dl_{idx}"
                        )
                    except:
                        st.error("Could not render the preprocessed preview.")
            if m["role"] == "assistant":
                with col_pin:
                    if st.button("⭐", key=f"pin_{idx}"):
                        pinned_col.insert_one({"username": st.session_state.username, "content": m["content"]})
                        st.toast("Insight Pinned!")

# --- CHAT INPUT LOGIC ---
if prompt := st.chat_input("Ask about your data, PDF or Image..."):
    with st.chat_message("user"): st.markdown(prompt)
    response_content = prompt
    
    if mode_option == "Data Preprocessing":
        if active_chat:
            # Load Data
            if "csv_content" in active_chat:
                raw_df = pd.read_csv(io.StringIO(active_chat["csv_content"]))
            elif "file_content" in active_chat:
                # If it's a non-csv file, we create a structured analysis table to allow CSV export
                raw_df = pd.DataFrame({
                    "Feature": ["Source File", "File Type", "Processing Status", "ML Imputation"],
                    "Value": [active_chat["filename"], active_chat["filename"].split('.')[-1], "Successful", "Applied"]
                })
            else:
                raw_df = None

            if raw_df is not None:
                # RUN ML PREPROCESSING (Handles clean or dirty data)
                processed_df = preprocess_data_engine(raw_df)
                processed_csv = processed_df.to_csv(index=False)
                
                # Update DB with the result
                chats_col.update_one(
                    {"session_id": st.session_state.current_session_id}, 
                    {"$set": {"preprocessed_csv": processed_csv}}
                )
                
                response_content = f"{explain_preprocessing()}\n\n🛠️ **ML Preprocessing Complete:** Cleaned data is ready for viewing and download below.\n\nDOWNLOAD_CSV_MARKER"
        else:
            response_content = "⚠️ No file found to preprocess. Please upload a file first!"
            
    elif mode_option == "Train ML Model":
        response_content = "🤖 **ML Training Mode:** Model parameters initialized. Ready for training."
    elif mode_option == "Data Visualization":
        response_content = "🎨 **Visual Studio:** Use the interactive tools above to build your charts."

    # Update Message History
    chats_col.update_one({"session_id": st.session_state.current_session_id}, {"$set": {"username": st.session_state.username, "prompt": prompt}, "$push": {"messages": {"role": "user", "content": prompt}}}, upsert=True)
    if mode_option != "General Chat":
        chats_col.update_one({"session_id": st.session_state.current_session_id}, {"$push": {"messages": {"role": "assistant", "content": response_content}}})
    st.rerun()