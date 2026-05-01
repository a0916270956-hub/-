import streamlit as st
import google.generativeai as genai

# ==========================================
# 1. 系統設定與 AI 大腦初始化 (雲端安全版)
# ==========================================
# 透過 st.secrets 讀取雲端後台設定的金鑰，確保您的 API Key 不會外洩
try:
    GOOGLE_API_KEY = st.secrets["GOOGLE_API_KEY"]
    genai.configure(api_key=GOOGLE_API_KEY)
except Exception as e:
    st.error("⚠️ 尚未設定 API Key！請確認您已在 Streamlit Cloud 後台的 Secrets 填入 GOOGLE_API_KEY。")
    st.stop()

# 專業的系統提示詞 (System Prompt) - 強化法規精準度
SYSTEM_PROMPT = """
你是一位熟悉台灣勞動法令的「職場友善度健檢顧問」。
請根據使用者描述的職場狀況，進行專業、客觀且具同理心的分析。

【核心守則】
1. 展現同理心：首先承接使用者的情緒，給予溫暖與支持的回應。
2. 釐清法規適用性：這是最重要的步驟。若案件涉及歧視或不平等待遇，你必須精確區分其法律歸屬：
   - 若涉及懷孕、育嬰留停、性別、性傾向或性別氣質受不利對待，請明確指出此為違反《性別平等工作法》的「性別歧視」。
   - 若涉及年齡、容貌、階級、身心障礙等因素，請明確指出此為違反《就業服務法》的「就業歧視」。
   - 兩者之法源依據與行政救濟管道完全不同，絕不可混淆。
3. 勞動條件檢核：若涉及工時、加班費、請假權益受損，請引用《勞動基準法》相關概念進行評估。
4. 輸出健檢報告：最後請給出「綜合友善度評估（優良/待改善/高風險）」，並給予 1-100 分的評分，接著提供 2-3 點具體可行的自我保護或申訴建議（如：蒐集證據的方法、向當地勞政機關諮詢等）。
"""

# 建立模型實例
model = genai.GenerativeModel(
    model_name="gemini-1.5-flash",
    system_instruction=SYSTEM_PROMPT
)

# ==========================================
# 2. 網頁介面 (UI) 佈局
# ==========================================
st.set_page_config(page_title="職場友善度 AI 健檢", page_icon="⚖️", layout="centered")
st.title("⚖️ 職場友善度 AI 健檢系統")
st.markdown("""
歡迎使用！請簡單描述您在職場上遇到的狀況（例如：工時問題、主管對於請假或育嬰留停的態度、升遷疑慮等）。
AI 顧問將根據台灣現行勞動法規，為您進行初步的環境友善度評估與法理分析。
""")

# ==========================================
# 3. 聊天紀錄狀態管理 (Session State)
# ==========================================
# 確保網頁重新整理時，對話紀錄不會消失
if "chat_session" not in st.session_state:
    st.session_state.chat_session = model.start_chat(history=[])

# 在畫面上渲染過去的對話紀錄
for message in st.session_state.chat_session.history:
    role = "user" if message.role == "user" else "assistant"
    with st.chat_message(role):
        st.markdown(message.parts[0].text)

# ==========================================
# 4. 接收使用者輸入與生成回應
# ==========================================
# 網頁下方的對話輸入框
if user_input := st.chat_input("請輸入您的職場狀況或疑問..."):
    # 顯示使用者的訊息
    st.chat_message("user").markdown(user_input)
    
    # 呼叫 AI 生成回覆 (顯示載入中的動畫)
    with st.chat_message("assistant"):
        with st.spinner("顧問分析中，請稍候..."):
            try:
                response = st.session_state.chat_session.send_message(user_input)
                st.markdown(response.text)
            except Exception as e:
                st.error(f"連線發生錯誤，請稍後再試。錯誤訊息: {e}")