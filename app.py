import streamlit as st
import random
import time
import json
import os
import base64
from datetime import datetime
from streamlit_autorefresh import st_autorefresh

# --- 1. LOCAL PERSISTENT STORAGE POOL PATH ---
DB_FILE = "vault_db.json"

def load_local_db():
    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, "r") as f:
                data = json.load(f)
                # Convert the base64 strings back into raw bytes for Streamlit
                for file_obj in data.get("files", []):
                    if "data_b64" in file_obj:
                        file_obj["data"] = base64.b64decode(file_obj["data_b64"])
                if "active_users_list" not in data:
                    data["active_users_list"] = {}
                return data
        except:
            return {"files": [], "active_users_list": {}}
    return {"files": [], "active_users_list": {}}

def save_local_db(db_data):
    try:
        save_copy = {"files": [], "active_users_list": db_data.get("active_users_list", {})}
        for file_obj in db_data.get("files", []):
            copy_obj = {
                "uid": file_obj["uid"],
                "filename": file_obj["filename"],
                "uploader": file_obj["uploader"],
                "timestamp": file_obj["timestamp"],
                "icon": file_obj["icon"],
                "data_b64": base64.b64encode(file_obj["data"]).decode("utf-8")
            }
            save_copy["files"].append(copy_obj)
        
        with open(DB_FILE, "w") as f:
            json.dump(save_copy, f)
    except:
        pass

# --- 2. CONFIGURATION & FLAT DESIGN SKINNERS ---
st.set_page_config(page_title="Cloud Vault - Permanent Share", layout="wide")

st.markdown("""
    <style>
    .stApp { background-color: #0b0c0e; color: #dbdee1; font-family: 'Inter', sans-serif; }
    [data-testid="stSidebar"] { background-color: #000000 !important; border-right: 1px solid #1a1c1e; }
    .block-container { padding-top: 2rem !important; max-width: 95% !important; }
    .sb-title { font-size: 1.8rem; font-weight: bold; color: #ffffff; margin-bottom: 20px; }
    .sb-status { color: #22c55e; font-size: 0.9rem; margin-bottom: 2px; }
    .sb-username { color: #ffffff; font-size: 1.1rem; font-weight: 600; margin-bottom: 25px; }
    .sb-section-header { color: #8e9297; font-size: 0.9rem; font-weight: 500; margin-bottom: 15px; margin-top: 15px; }
    .sb-online-user { color: #ffffff; font-size: 0.95rem; display: flex; align-items: center; gap: 8px; margin-bottom: 10px; padding-left: 5px; }
    .status-dot { width: 8px; height: 8px; background-color: #23a55a; border-radius: 50%; display: inline-block; }
    .pinned-header-yellow { background-color: #0b0c0e; padding: 5px 10px 15px 5px; font-size: 1.4rem; font-weight: bold; color: #ffffff; border-bottom: 1px solid #1a1c1e; margin-bottom: 25px; }
    
    div[data-testid="stForm"] { background-color: #16181c !important; border: 1px solid #282a30 !important; border-radius: 12px !important; padding: 40px !important; width: 420px !important; margin: 60px auto !important; box-shadow: 0 10px 30px rgba(0,0,0,0.5) !important; }
    .login-box-title { color: #ffffff; font-size: 1.6rem; font-weight: bold; text-align: center; margin-bottom: 20px; }
    
    .file-attachment-card { background-color: #16181c; border: 1px solid #282a30; border-radius: 8px; padding: 16px; margin-bottom: 12px; display: block; width: 100%; }
    .file-meta { font-size: 0.85rem; color: #8e9297; margin-top: 4px; margin-bottom: 10px; }
    
    div[data-testid="stForm"] button { background-color: #5865F2 !important; color: #ffffff !important; border: none !important; border-radius: 8px !important; padding: 12px !important; font-weight: 600 !important; margin-top: 10px !important; }
    div[data-testid="stForm"] button:hover { background-color: #4752c4 !important; }
    </style>
""", unsafe_allow_html=True)

# --- 3. PERSISTENT SYSTEM STATE ARRAYS ---
if "username_token" not in st.session_state:
    st.session_state.username_token = None

db = load_local_db()

# --- 4. NO SIGNUP SINGLE-STEP NAME LOGIN ---
if st.session_state.username_token is None:
    st.markdown("<br><br>", unsafe_allow_html=True)
    st.markdown('<div class="login-box-title" style="font-size:2.2rem; text-align:center;">📁 Cloud Vault</div>', unsafe_allow_html=True)
    
    with st.form("simple_login_block"):
        st.markdown('<div class="login-box-title">Enter Your Name to Access</div>', unsafe_allow_html=True)
        input_name = st.text_input("Your Name", placeholder="e.g., Jayanth", label_visibility="collapsed").strip()
        submit_name = st.form_submit_button("Access Vault Room", use_container_width=True)
        
        if submit_name:
            if input_name:
                st.session_state.username_token = input_name
                st.rerun()
            else:
                st.error("Please enter a name to log in.")

# --- 5. RUNTIME SYSTEM PANELS ---
else:
    active_user = st.session_state.username_token
    st_autorefresh(interval=4000, limit=None, key="vault_refresh_loop")

    if "active_users_list" not in db:
        db["active_users_list"] = {}
    db["active_users_list"][active_user] = time.time()
    save_local_db(db)

    with st.sidebar:
        st.markdown('<div class="sb-title">📁 Cloud Vault</div>', unsafe_allow_html=True)
        st.markdown('<div class="sb-status">Active User</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="sb-username">👤 {active_user}</div>', unsafe_allow_html=True)
        
        st.markdown('<div class="sb-section-header">👥 Online Active Feed</div>', unsafe_allow_html=True)
        current_time_marker = time.time()
        for user_name, last_active_time in db.get("active_users_list", {}).items():
            if current_time_marker - last_active_time < 15:
                st.markdown(f'<div class="sb-online-user"><span class="status-dot"></span> {user_name}</div>', unsafe_allow_html=True)
        
        st.write("---")
        if st.button("🚪 Disconnect Session", use_container_width=True):
            if active_user in db.get("active_users_list", {}):
                del db["active_users_list"][active_user]
                save_local_db(db)
            st.session_state.username_token = None
            st.rerun()

    # --- 6. CENTRAL FILE DEPLOYMENT ENGINE (ALL FORMATS + .EXE) ---
    st.markdown('<div class="pinned-header-yellow">📦 Shared Repository Storage</div>', unsafe_allow_html=True)
    
    with st.expander("➕ Deploy New Files (Images, Videos, Zip, PDF, EXE up to 200MB)", expanded=True):
        uploaded_blobs = st.file_uploader("Choose files", type=None, accept_multiple_files=True, label_visibility="collapsed")
        
        if uploaded_blobs:
            if st.button("🚀 Deploy Files to Storage Pool", type="primary"):
                for uploaded_blob in uploaded_blobs:
                    file_bytes = uploaded_blob.read()
                    mime_ext = uploaded_blob.name.split(".")[-1].lower()
                    
                    icon = "⚙️" if mime_ext == "exe" else "🎬" if mime_ext in ["mp4", "mov", "mkv"] else "🖼️" if mime_ext in ["png", "jpg", "jpeg", "jfif"] else "📦" if mime_ext == "zip" else "📄"
                    timestamp_str = datetime.now().strftime("%Y-%m-%d %I:%M %p")
                    
                    db["files"].append({
                        "uid": str(random.randint(100000, 999999)),
                        "filename": uploaded_blob.name,
                        "data": file_bytes,
                        "uploader": active_user,
                        "timestamp": timestamp_str,
                        "icon": icon
                    })
                save_local_db(db)
                st.toast("Files successfully saved to permanent local database!")
                st.rerun()

    st.write("### 🗄️ Shared Files Archive")
    
    archive_pool = db.get("files", [])
    
    if not archive_pool:
        st.info("The repository storage is currently empty. Drop a file above to share it.")
    else:
        for idx, file_obj in enumerate(reversed(archive_pool)):
            actual_index = len(archive_pool) - 1 - idx
            
            filename = file_obj["filename"]
            uploader = file_obj["uploader"]
            uploaded_at = file_obj["timestamp"]
            icon = file_obj["icon"]
            file_data = file_obj["data"]
            file_uid = file_obj["uid"]
            
            st.markdown(f"""
                <div class="file-attachment-card">
                    <span style="font-size: 1.2rem; margin-right: 8px;">{icon}</span>
                    <b style="color: #ffffff; font-size: 1.05rem;">{filename}</b>
                    <div class="file-meta">Uploaded by <b>@{uploader}</b> on {uploaded_at}</div>
                </div>
            """, unsafe_allow_html=True)
            
            # Show download button to everyone, but separate column widths depending on ownership
            is_owner = (uploader == active_user)
            cols_layout = [0.15, 0.85] if is_owner else [1.0]
            action_cols = st.columns(cols_layout)
            
            with action_cols[0]:
                st.download_button(
                    label="📥 Download",
                    data=file_data,
                    file_name=filename,
                    mime="application/octet-stream",
                    key=f"dl_{file_uid}_{actual_index}"
                )
                
            if is_owner:
                with action_cols[1]:
                    if st.button("🗑️ Delete File", key=f"del_{file_uid}_{actual_index}"):
                        del db["files"][actual_index]
                        save_local_db(db)
                        st.toast(f"Permanently removed {filename}!")
                        st.rerun()
            
            mime_ext = filename.split(".")[-1].lower()
            if mime_ext in ["png", "jpg", "jpeg", "jfif"]:
                st.image(file_data, width=300)
            elif mime_ext in ["mp4", "mov"]:
                st.video(file_data)
            st.markdown("<div style='margin-bottom: 20px;'></div>", unsafe_allow_html=True)