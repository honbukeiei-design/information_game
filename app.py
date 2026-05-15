import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import random
from datetime import datetime

st.set_page_config(page_title="医療事務トリアージ判断ゲーム", layout="wide")

DESTINATIONS = {
    "通常受付": {"label": "通常受付", "x": 78, "y": 74, "color": "#3b82f6", "description": "通常の受付・保険確認・診察受付へ案内"},
    "発熱外来": {"label": "発熱外来", "x": 78, "y": 24, "color": "#ef4444", "description": "感染対策を行い、発熱外来・隔離導線へ案内"},
    "救急・優先対応": {"label": "救急・優先対応", "x": 50, "y": 14, "color": "#f97316", "description": "重症疑いとして速やかに看護師・医師へ連絡"},
    "保険確認・医事相談": {"label": "保険確認・医事相談", "x": 22, "y": 74, "color": "#8b5cf6", "description": "保険証・資格・自費・後日精算の説明へ案内"},
    "地域連携・紹介窓口": {"label": "地域連携・紹介窓口", "x": 22, "y": 24, "color": "#10b981", "description": "紹介状・予約・他院連携の確認へ案内"},
}

CASES = [
    {"id": "P001", "title": "発熱＋海外渡航歴あり", "age": "34歳", "symptoms": "38.7℃の発熱、咳、倦怠感。3日前に海外から帰国。", "insurance": "保険証あり", "appointment": "予約なし", "urgency": "中等度", "department": "内科希望", "correct": "発熱外来", "explanation": "発熱と海外渡航歴があり、感染症対応の導線を優先します。通常受付に滞留させず、マスク着用・距離確保・発熱外来へ案内します。", "risk": "通常受付に案内すると、院内感染リスクや待合混雑の原因になります。"},
    {"id": "P002", "title": "保険証なし・軽症", "age": "28歳", "symptoms": "軽い腹痛。歩行可能で会話も問題なし。", "insurance": "保険証なし", "appointment": "予約なし", "urgency": "低", "department": "内科希望", "correct": "保険確認・医事相談", "explanation": "緊急性は低く、まず資格確認・自費扱い・後日精算の説明が必要です。診療を拒むのではなく、医事相談へつなぎます。", "risk": "保険確認をせず通常受付に流すと、会計時トラブルや未収リスクが高まります。"},
    {"id": "P003", "title": "胸痛・冷汗あり", "age": "67歳", "symptoms": "突然の胸痛、冷汗、息苦しさ。顔色不良。", "insurance": "保険証あり", "appointment": "予約なし", "urgency": "高", "department": "循環器内科希望", "correct": "救急・優先対応", "explanation": "胸痛・冷汗・息苦しさは重症疾患の可能性があります。受付手続きよりも先に、救急・看護師・医師へ速やかに連絡します。", "risk": "通常の順番待ちにすると、心筋梗塞などの対応遅れにつながる可能性があります。"},
    {"id": "P004", "title": "紹介状あり・予約確認", "age": "72歳", "symptoms": "他院からの紹介状あり。検査予約があると言っているが時間が不明。", "insurance": "保険証あり", "appointment": "紹介予約あり", "urgency": "低", "department": "消化器内科", "correct": "地域連携・紹介窓口", "explanation": "紹介状・予約・検査枠の確認が必要です。通常受付だけで完結させず、地域連携・紹介窓口へつなぐとスムーズです。", "risk": "予約情報を確認しないと、検査枠・診療科・紹介元対応に混乱が生じます。"},
    {"id": "P005", "title": "予約あり・通常再診", "age": "55歳", "symptoms": "高血圧の定期受診。体調変化なし。", "insurance": "保険証あり", "appointment": "予約あり", "urgency": "低", "department": "内科", "correct": "通常受付", "explanation": "予約あり、緊急性低、保険証ありのため通常受付で問題ありません。必要に応じて月初の資格確認を行います。", "risk": "過度に特別導線へ回すと、かえって受付導線が混乱します。"},
    {"id": "P006", "title": "高熱の小児・ぐったり", "age": "4歳", "symptoms": "39.5℃の発熱。ぐったりして水分が取れていない。", "insurance": "保険証あり", "appointment": "予約なし", "urgency": "高", "department": "小児科希望", "correct": "救急・優先対応", "explanation": "小児の高熱に加え、ぐったり・水分摂取不可は重症化リスクがあります。発熱外来導線も意識しつつ、まず優先対応が必要です。", "risk": "単なる発熱として待機させると、脱水や重症感染症への対応が遅れる可能性があります。"},
    {"id": "P007", "title": "発熱のみ・自立歩行可能", "age": "45歳", "symptoms": "37.9℃の発熱、咽頭痛。呼吸苦なし。自立歩行可能。", "insurance": "保険証あり", "appointment": "予約なし", "urgency": "中", "department": "内科希望", "correct": "発熱外来", "explanation": "発熱症状があるため、通常待合ではなく発熱外来・感染対策導線へ案内します。緊急性は高くないため救急対応までは不要です。", "risk": "通常待合に案内すると感染対策上のリスクがあります。"},
    {"id": "P008", "title": "労災かもしれない外傷", "age": "39歳", "symptoms": "勤務中に転倒し手首を痛めた。出血は少量、意識清明。", "insurance": "保険証あり。ただし労災の可能性あり", "appointment": "予約なし", "urgency": "低〜中", "department": "整形外科希望", "correct": "保険確認・医事相談", "explanation": "医学的な緊急性は高くない一方、労災・保険扱いの確認が必要です。診療導線と並行して医事相談につなぎます。", "risk": "保険種別を誤ると、後日の請求修正や患者・事業所との調整が発生します。"},
    {"id": "P009", "title": "意識がぼんやり・付き添いが慌てている", "age": "81歳", "symptoms": "呼びかけへの反応が鈍い。付き添い家族が『いつもと違う』と訴えている。", "insurance": "保険証あり", "appointment": "予約なし", "urgency": "高", "department": "診療科不明", "correct": "救急・優先対応", "explanation": "意識障害の可能性があり、診療科の判断より先に優先対応が必要です。受付で止めず、看護師・救急へつなぎます。", "risk": "診療科確認に時間をかけると、脳卒中や重症感染症などの対応が遅れる可能性があります。"},
    {"id": "P010", "title": "紹介状なしで専門外来希望", "age": "62歳", "symptoms": "慢性的な膝の痛み。専門医に診てほしいと言って来院。", "insurance": "保険証あり", "appointment": "予約なし・紹介状なし", "urgency": "低", "department": "整形外科専門外来希望", "correct": "通常受付", "explanation": "緊急性は低く、まず通常受付で診療可否・予約外対応・選定療養費等の案内を確認します。病院ルールに応じて説明します。", "risk": "専門外来の運用ルールを確認せず案内すると、患者説明や診療枠でトラブルになります。"},
]

def init_game():
    if "case_order" not in st.session_state:
        st.session_state.case_order = random.sample(range(len(CASES)), len(CASES))
    if "case_pos" not in st.session_state:
        st.session_state.case_pos = 0
    if "score" not in st.session_state:
        st.session_state.score = 0
    if "last_destination" not in st.session_state:
        st.session_state.last_destination = "通常受付"
    if "last_result" not in st.session_state:
        st.session_state.last_result = None
    if "history" not in st.session_state:
        st.session_state.history = []
    if "round_done" not in st.session_state:
        st.session_state.round_done = False

def reset_game():
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    init_game()

init_game()

def render_hospital_animation(destination_key, patient_title, is_correct=None):
    dest = DESTINATIONS[destination_key]
    if is_correct is True:
        status_text = "正しい案内です"
        status_color = "#16a34a"
    elif is_correct is False:
        status_text = "案内先を再確認しましょう"
        status_color = "#dc2626"
    else:
        status_text = "案内先を選択してください"
        status_color = "#334155"

    html = f"""
    <div class="game-wrap">
      <div class="hospital-map">
        <div class="titlebar">
          <div class="mini-title">病院受付フロア</div>
          <div class="status" style="background:{status_color};">{status_text}</div>
        </div>
        <div class="desk reception">総合受付</div>
        <div class="desk triage">職員<br>トリアージ</div>
        <div class="dept fever">発熱外来<br><span>感染対策導線</span></div>
        <div class="dept emergency">救急・優先対応<br><span>看護師・医師へ連絡</span></div>
        <div class="dept normal">通常受付<br><span>診察受付</span></div>
        <div class="dept insurance">保険確認<br><span>医事相談</span></div>
        <div class="dept referral">地域連携<br><span>紹介窓口</span></div>
        <div class="patient-card">患者<br><span>{patient_title}</span></div>
        <div class="staff">👩‍💼</div>
        <div class="patient" style="--end-x:{dest['x']}%; --end-y:{dest['y']}%; --dest-color:{dest['color']};">🧑</div>
        <div class="route-label" style="left:calc({dest['x']}% - 80px); top:calc({dest['y']}% + 34px); border-color:{dest['color']}; color:{dest['color']};">{dest['label']}</div>
      </div>
    </div>
    <style>
    .game-wrap {{width:100%; background:linear-gradient(135deg,#f8fafc,#eef2ff); border-radius:18px; padding:14px; border:1px solid #e2e8f0; box-sizing:border-box;}}
    .hospital-map {{position:relative; width:100%; height:520px; background:linear-gradient(90deg,rgba(148,163,184,.20) 1px,transparent 1px),linear-gradient(0deg,rgba(148,163,184,.20) 1px,transparent 1px); background-size:32px 32px; border-radius:14px; overflow:hidden; border:2px solid #cbd5e1; box-shadow:inset 0 0 0 4px rgba(255,255,255,.75);}}
    .titlebar {{position:absolute; top:14px; left:18px; right:18px; display:flex; justify-content:space-between; align-items:center; z-index:5;}}
    .mini-title {{font-weight:800; font-size:20px; color:#1e293b; background:rgba(255,255,255,.85); border:1px solid #cbd5e1; padding:8px 12px; border-radius:999px;}}
    .status {{color:white; font-weight:800; padding:8px 14px; border-radius:999px; box-shadow:0 8px 18px rgba(15,23,42,.12);}}
    .desk {{position:absolute; background:#fff; border:2px solid #334155; border-radius:14px; padding:12px 16px; text-align:center; font-weight:800; color:#0f172a; box-shadow:0 8px 18px rgba(15,23,42,.14); z-index:2;}}
    .reception {{left:43%; top:75%; width:150px;}}
    .triage {{left:43%; top:48%; width:150px; background:#fff7ed; border-color:#f97316;}}
    .dept {{position:absolute; width:185px; min-height:70px; background:rgba(255,255,255,.94); border:3px solid; border-radius:16px; font-weight:900; text-align:center; padding:12px 8px; color:#0f172a; box-shadow:0 10px 24px rgba(15,23,42,.10); z-index:2;}}
    .dept span {{display:block; font-size:12px; font-weight:600; color:#64748b; margin-top:4px;}}
    .fever {{right:4%; top:18%; border-color:#ef4444;}}
    .emergency {{left:calc(50% - 92px); top:9%; border-color:#f97316;}}
    .normal {{right:4%; bottom:11%; border-color:#3b82f6;}}
    .insurance {{left:4%; bottom:11%; border-color:#8b5cf6;}}
    .referral {{left:4%; top:18%; border-color:#10b981;}}
    .patient-card {{position:absolute; left:44%; bottom:5%; width:130px; background:#dbeafe; color:#1e3a8a; border:2px solid #60a5fa; border-radius:16px; text-align:center; font-weight:900; padding:8px; z-index:3;}}
    .patient-card span {{display:block; font-size:11px; margin-top:3px; color:#1d4ed8;}}
    .staff {{position:absolute; left:48%; top:41%; font-size:38px; z-index:7; animation:staffNod 1.2s ease-in-out infinite alternate; filter:drop-shadow(0 6px 8px rgba(15,23,42,.25));}}
    .patient {{position:absolute; left:49%; top:82%; font-size:40px; z-index:6; transform:translate(-50%,-50%); animation:movePatient 2.3s ease-in-out forwards; filter:drop-shadow(0 8px 10px rgba(15,23,42,.22));}}
    .patient:after {{content:""; position:absolute; left:12px; top:45px; width:14px; height:14px; background:var(--dest-color); border-radius:50%;}}
    .route-label {{position:absolute; background:white; border:2px solid; padding:5px 9px; border-radius:999px; font-size:13px; font-weight:900; z-index:4; animation:popLabel .8s ease forwards; animation-delay:1.8s; opacity:0;}}
    @keyframes movePatient {{0%{{left:49%;top:82%;transform:translate(-50%,-50%) scale(1);}}35%{{left:49%;top:58%;transform:translate(-50%,-50%) scale(1.05);}}62%{{left:49%;top:48%;transform:translate(-50%,-50%) scale(.98);}}100%{{left:var(--end-x);top:var(--end-y);transform:translate(-50%,-50%) scale(1.08);}}}}
    @keyframes staffNod {{from{{transform:translateY(0px) rotate(-2deg);}} to{{transform:translateY(-5px) rotate(3deg);}}}}
    @keyframes popLabel {{from{{opacity:0; transform:translateY(8px) scale(.95);}} to{{opacity:1; transform:translateY(0) scale(1);}}}}
    </style>
    """
    components.html(html, height=560, scrolling=False)

st.title("医療事務トリアージ判断ゲーム")
st.caption("受付対応・患者導線・優先順位を体験するインターン向けゲーム")

with st.sidebar:
    st.header("ゲーム設定")
    st.write("患者情報を読み、適切な案内先を選択してください。")
    st.write("正解すると10点です。")
    st.divider()
    if st.button("ゲームを最初からやり直す"):
        reset_game()
        st.rerun()

if st.session_state.case_pos >= len(st.session_state.case_order):
    st.session_state.round_done = True

if st.session_state.round_done:
    st.success("全問終了です。")
    st.metric("最終スコア", f"{st.session_state.score} / {len(CASES) * 10}")
    if st.session_state.score >= 80:
        st.balloons()
        st.write("かなり良い判断です。受付導線と優先対応の視点ができています。")
    elif st.session_state.score >= 50:
        st.write("基本はできています。発熱・救急・保険確認の分岐を復習しましょう。")
    else:
        st.write("受付で止めず、どの職種・窓口へつなぐべきかを意識して復習しましょう。")
    if st.session_state.history:
        df = pd.DataFrame(st.session_state.history)
        st.subheader("回答履歴")
        st.dataframe(df, hide_index=True, use_container_width=True)
        csv = df.to_csv(index=False).encode("utf-8-sig")
        st.download_button("回答履歴CSVをダウンロード", csv, "triage_game_history.csv", "text/csv")
    st.stop()

case_index = st.session_state.case_order[st.session_state.case_pos]
case = CASES[case_index]

left, right = st.columns([1, 1.25])

with left:
    st.subheader(f"患者カード {st.session_state.case_pos + 1} / {len(CASES)}")
    st.write(f"### {case['title']}")
    info_df = pd.DataFrame([
        {"項目": "患者ID", "情報": case["id"]},
        {"項目": "年齢", "情報": case["age"]},
        {"項目": "症状・訴え", "情報": case["symptoms"]},
        {"項目": "保険・資格", "情報": case["insurance"]},
        {"項目": "予約", "情報": case["appointment"]},
        {"項目": "緊急度", "情報": case["urgency"]},
        {"項目": "希望診療科", "情報": case["department"]},
    ])
    st.dataframe(info_df, hide_index=True, use_container_width=True)

    st.write("### 案内先を選択")
    selected = st.radio("どこへ案内しますか？", list(DESTINATIONS.keys()), key=f"choice_{st.session_state.case_pos}")
    st.info(DESTINATIONS[selected]["description"])

    note = st.text_area("判断理由メモ", placeholder="例：発熱と渡航歴があるため、通常待合ではなく発熱外来へ案内する。", height=100, key=f"note_{st.session_state.case_pos}")

    col_a, col_b = st.columns(2)
    with col_a:
        submit = st.button("案内する", type="primary")
    with col_b:
        skip = st.button("次の患者へ")

    if submit:
        is_correct = selected == case["correct"]
        if is_correct:
            st.session_state.score += 10
        st.session_state.last_destination = selected
        st.session_state.last_result = is_correct
        st.session_state.history.append({
            "日時": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "患者ID": case["id"],
            "症例": case["title"],
            "選択": selected,
            "正解": case["correct"],
            "判定": "正解" if is_correct else "要確認",
            "判断理由メモ": note,
        })
        st.rerun()

    if skip:
        st.session_state.case_pos += 1
        st.session_state.last_destination = "通常受付"
        st.session_state.last_result = None
        st.rerun()

    st.divider()
    st.metric("現在スコア", f"{st.session_state.score} 点")
    st.progress(st.session_state.case_pos / len(CASES))

with right:
    render_hospital_animation(st.session_state.last_destination, case["title"], st.session_state.last_result)

    if st.session_state.last_result is not None:
        st.subheader("フィードバック")
        if st.session_state.last_result:
            st.success("正解です。")
        else:
            st.error("案内先を再確認しましょう。")

        st.write(f"**正しい案内先：** {case['correct']}")
        st.write(f"**解説：** {case['explanation']}")
        st.warning(f"**注意点：** {case['risk']}")

        if st.button("次の患者へ進む", type="primary"):
            st.session_state.case_pos += 1
            st.session_state.last_destination = "通常受付"
            st.session_state.last_result = None
            st.rerun()

st.divider()

if st.session_state.history:
    st.subheader("回答履歴")
    hist_df = pd.DataFrame(st.session_state.history)
    st.dataframe(hist_df, hide_index=True, use_container_width=True)
