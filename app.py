import streamlit as st
import google.generativeai as genai
import re
from urllib.parse import quote
from google.generativeai.types import HarmCategory, HarmBlockThreshold

st.set_page_config(
    page_title="AIキャッチコピー制作の達人",
    page_icon="✨",
    layout="wide"
)

st.title("✨ AIキャッチコピー制作の達人")
st.markdown("世界的に有名な伝説のコピーライターが、あなたの商品・サービスに最適なキャッチコピーを制作します。")

# APIキーの設定
def get_api_key():
    try:
        api_key = st.secrets["GOOGLE_API_KEY"]
        if api_key:
            return api_key
    except:
        pass
    
    api_key = st.sidebar.text_input(
        "Google API Keyを入力してください",
        type="password",
        help="Google AI Studioで取得したAPIキーを入力してください"
    )
    
    if api_key:
        st.sidebar.success("APIキーが設定されました")
    else:
        st.sidebar.warning("APIキーを入力してください")
    
    return api_key

# APIキーの取得と設定
api_key = get_api_key()

if not api_key:
    st.error("❌ Google API Keyが必要です。サイドバーからAPIキーを入力してください。")
    st.stop()

genai.configure(api_key=api_key)

# 入力フォーム
with st.form("catchcopy_form"):
    st.subheader("📝 商品・サービス情報を入力")
    
    product_name = st.text_input(
        "売りたい商品・サービス名",
        placeholder="例：高級コーヒー豆、オンライン英会話、ヨガスタジオ"
    )
    
    target = st.text_input(
        "ターゲット層",
        placeholder="例：30代の働く女性、受験生、子育て中のママ"
    )
    
    features = st.text_area(
        "アピールしたい特徴",
        placeholder="例：とにかく安い、高級感がある、手軽に始められる、健康に良い",
        height=100
    )
    
    submitted = st.form_submit_button("🚀 キャッチコピーを生成", type="primary")

if submitted and product_name and target and features:
    with st.spinner("伝説のコピーライターがキャッチコピーを制作中..."):
        try:
            # 安全設定
            safety_settings = {
                HarmCategory.HARM_CATEGORY_HARASSMENT: HarmBlockThreshold.BLOCK_NONE,
                HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_NONE,
                HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: HarmBlockThreshold.BLOCK_NONE,
                HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: HarmBlockThreshold.BLOCK_NONE,
            }
            
            # モデルの設定
            model = genai.GenerativeModel(
                model_name='gemini-3-flash-preview',
                safety_settings=safety_settings,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.8,
                    top_p=0.9,
                    top_k=40,
                    max_output_tokens=2000,
                )
            )
            
            # システムプロンプト
            system_prompt = f"""
あなたは世界的に有名な伝説のコピーライターです。

以下の情報を元に、ターゲットの心に突き刺さるキャッチコピーを3案作成してください。

商品・サービス名：{product_name}
ターゲット層：{target}
アピールしたい特徴：{features}

各案に対して、「インパクト」「共感度」「信頼性」の3項目を5段階の★（星）で評価し、解説を加えてください。

出力形式：
---
【案1】
キャッチコピー：[キャッチコピーをここに]

評価：
・インパクト：★★★★★
・共感度：★★★★☆
・信頼性：★★★★★

解説：[解説をここに]

---

【案2】
キャッチコピー：[キャッチコピーをここに]

評価：
・インパクト：★★★★☆
・共感度：★★★★★
・信頼性：★★★★☆

解説：[解説をここに]

---

【案3】
キャッチコピー：[キャッチコピーをここに]

評価：
・インパクト：★★★★★
・共感度：★★★★☆
・信頼性：★★★★☆

解説：[解説をここに]
---
"""
            
            response = model.generate_content(system_prompt)
            
            # AI応答の確認
            if not response.candidates or not response.candidates[0].content.parts:
                st.warning("AIが適切な表現を見つけられませんでした。入力を少し変えてみてください。")
                st.stop()
            
            result_text = response.text
            
            # 結果の解析と表示
            st.success("✨ キャッチコピーが完成しました！")
            
            # 案ごとに分割
            sections = re.split(r'---+', result_text)
            
            catchcopies = []
            
            for i, section in enumerate(sections[1:4], 1):  # 最初の空要素を除き、最大3案まで
                if section.strip():
                    # キャッチコピーを抽出
                    copy_match = re.search(r'キャッチコピー：(.+?)(?=\n|$)', section)
                    if copy_match:
                        catchcopy = copy_match.group(1).strip()
                        
                        # 評価を抽出
                        impact_match = re.search(r'・インパクト：(★+☆*)', section)
                        empathy_match = re.search(r'・共感度：(★+☆*)', section)
                        trust_match = re.search(r'・信頼性：(★+☆*)', section)
                        
                        # 解説を抽出
                        explanation_match = re.search(r'解説：(.+?)(?=\n\n|$)', section, re.DOTALL)
                        
                        catchcopies.append({
                            'number': i,
                            'text': catchcopy,
                            'impact': impact_match.group(1) if impact_match else '★★☆☆☆',
                            'empathy': empathy_match.group(1) if empathy_match else '★★☆☆☆',
                            'trust': trust_match.group(1) if trust_match else '★★☆☆☆',
                            'explanation': explanation_match.group(1).strip() if explanation_match else ''
                        })
            
            # 結果の表示
            if catchcopies:
                for catchcopy in catchcopies:
                    with st.container():
                        st.markdown(f"### 📌 案{catchcopy['number']}")
                        st.markdown(f"**{catchcopy['text']}**")
                        
                        # 評価の表示
                        col1, col2, col3 = st.columns(3)
                        
                        with col1:
                            st.metric("インパクト", catchcopy['impact'])
                        
                        with col2:
                            st.metric("共感度", catchcopy['empathy'])
                        
                        with col3:
                            st.metric("信頼性", catchcopy['trust'])
                        
                        st.markdown(f"**解説：** {catchcopy['explanation']}")
                        st.divider()
                
                # 最優秀案の選択とGoogle画像検索リンク
                if len(catchcopies) > 0:
                    st.subheader("🏆 最優秀案のイメージ画像検索")
                    
                    # 最初の案を最優秀案として表示
                    best_copy = catchcopies[0]
                    st.markdown(f"**最優秀案：** {best_copy['text']}")
                    
                    # Google画像検索URLの生成
                    search_query = f"{product_name} {target} 広告 イメージ 画像"
                    encoded_query = quote(search_query)
                    google_url = f"https://www.google.com/search?q={encoded_query}&tbm=isch"
                    
                    st.markdown("### 🖼️ イメージ画像を検索")
                    st.markdown(f"このキャッチコピーに合うイメージ写真をGoogle画像検索で探します：")
                    
                    if st.button("🔍 Google画像検索でイメージ写真を探す", key="image_search"):
                        st.markdown(f"[🔎 画像検索ページを開く]({google_url})", unsafe_allow_html=True)
                        st.info("🔗 上のリンクをクリックすると、新しいタブでGoogle画像検索が開きます。")
            
            else:
                st.warning("キャッチコピーの解析に失敗しました。もう一度お試しください。")
                
        except Exception as e:
            st.error(f"❌ エラーが発生しました：{str(e)}")
            st.info("💡 解決策：APIキーが正しいか確認するか、少し時間を置いてから再試行してください。")

elif submitted:
    st.warning("⚠️ すべての項目を入力してください。")

# 使い方
with st.expander("📖 使い方"):
    st.markdown("""
    1. **APIキーの設定**：サイドバーにGoogle AI Studioで取得したAPIキーを入力します
    2. **情報入力**：商品名、ターゲット層、アピールしたい特徴を入力します
    3. **生成実行**：「キャッチコピーを生成」ボタンをクリックします
    4. **結果確認**：3つのキャッチコピー案と評価を確認します
    5. **画像検索**：最優秀案のイメージ画像をGoogle画像検索で探します
    """)

# APIキー取得方法
with st.expander("🔑 APIキーの取得方法"):
    st.markdown("""
    1. [Google AI Studio](https://makersuite.google.com/app/apikey) にアクセスします
    2. Googleアカウントでログインします
    3. 「Create API Key」をクリックします
    4. 新しいAPIキーが生成されるので、コピーしてサイドバーに入力します
    5. APIキーは無料で利用でき、一定の利用制限があります
    """)
