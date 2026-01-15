# ucs로 분류

import pandas as pd
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import re
from openai import OpenAI

# Gpt api 사용시
from dotenv import load_dotenv
import os

load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

client = OpenAI()

# =====================
# 데이터 로드
# =====================
ucs_df = pd.read_csv("data/UCS_RULE.csv")
sound_df = pd.read_csv("data/KSL_RAW_SOUND.csv")


# =====================
# 텍스트 구성
# =====================
def build_sound_text(row):
    parts = [
        str(row["filename"]),
        str(row["describe"]),
        str(row["tag"])
    ]
    return " ".join([part for part in parts if part != "nan"])


# CatID 설명서
def build_ucs_text(row):
    parts = [
        str(row["Category"]),
        str(row["SubCategory"]),
        str(row["Explanations"]),
        str(row["Synonyms - Comma Separated"])
    ]
    return " ".join([part for part in parts if part != "nan"])


# =====================
# 임베딩
# =====================

# 임베딩용 텍스트 만들기
sound_texts = sound_df.apply(build_sound_text, axis=1).tolist()
ucs_texts = ucs_df.apply(build_ucs_text, axis=1).tolist()


# 임베딩 & 유사도 계산 (코사인)
# 모델 정의
model = SentenceTransformer("all-MiniLM-L6-v2")

sound_embeddings = model.encode(
    sound_texts, convert_to_tensor=True
)
ucs_embeddings = model.encode(
    ucs_texts, convert_to_tensor=True
)

similarity = cosine_similarity(
    sound_embeddings.cpu().numpy(),
    ucs_embeddings.cpu().numpy()
)

# =====================
# CatID 선택 (생성 ❌)
# =====================
best_idx = similarity.argmax(axis=1)

matched_ucs = ucs_df.iloc[best_idx].reset_index(drop=True)
sound_df = sound_df.reset_index(drop=True)

sound_df["CatID"] = matched_ucs["CatID"]
sound_df["similarity_score"] = similarity.max(axis=1)


# =====================
# Advanced UCS 파일명
# =====================
CREATOR_ID = "KSound"

def infer_source_id(row):
    text = " ".join([
        str(row.get("filename", "")),
        str(row.get("describe", "")),
        str(row.get("tag", "")),
    ]).lower()

    field_keywords = ["시장", "야외", "거리", "지하철", "박물관", "자갈치"]

    if any(k in text for k in field_keywords):
        return "FLD"

    return "ST"   # 애매하면 ST


# UserCategory 자동 생성 함수
def build_user_category_gpt(row):
    text = " ".join([
        str(row.get("filename", "")),
        str(row.get("describe", "")),
        str(row.get("tag", "")),
    ])

    prompt = f"""
You generate UCS UserCategory.

Rules:
- Format: (CountryContext)
- Country must be ISO-like short form (KOR, KR, JP, US)
- Context must be ONE word in PascalCase
- Context examples: Trad, Subway, Market, Museum, Farm, Sea, Street, Workshop
- If location is specific (e.g. Icheon Pig Museum), use proper noun (IcheonMuseum)
- No spaces
- Return ONLY the parentheses result

Sound description:
{text}
"""

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You generate UCS UserCategory."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.2
        )

        result = response.choices[0].message.content.strip()
        result = re.sub(r'[^A-Za-z()]', '', result)

        return result if result.startswith("(") else "(KORUnknown)"

    except Exception as e:
        print("UserCategory GPT error:", e)
        return "(KORUnknown)"


# UserData 자동 추출 함수 (마이크 / 샘플레이트 / Take)
def extract_user_data_from_filename(row):
    """
    파일명/설명/태그에서
    - 마이크 모델
    - 테이크 번호
    - 샘플레이트
    를 추출하여 UserData로 반환
    """
    text = " ".join([
        str(row.get("filename", "")),
        str(row.get("describe", "")),
        str(row.get("tag", "")),
    ]).lower()

    user_data_parts = []

    # 🎤 마이크 모델
    mic_patterns = [
        r"mkh\d{3,4}",
        r"vp\d{2,3}",
        r"sm\d{2,3}"
    ]
    for p in mic_patterns:
        m = re.search(p, text)
        if m:
            user_data_parts.append(m.group().upper())
            break

    # 🎚️ Take 번호
    take_match = re.search(r"(take[_\s]?\d+)", text)
    if take_match:
        user_data_parts.append(take_match.group(1).replace(" ", "").title())

    # 🎧 Sample Rate
    sr_match = re.search(r"(48k|96k|48khz|96khz)", text)
    if sr_match:
        sr = sr_match.group(1).replace("khz", "k").replace("hz", "")
        user_data_parts.append(sr)

    return "_".join(user_data_parts)


def build_fx_name_rule_based(description):
    text = description.lower()
    text = re.sub(r'[^a-z0-9\s]', '', text)
    words = text.split()
    return "_".join(words[:3]) if words else "sound_effect"



# GPT로 FXName 생성하는 함수
def build_fx_name_gpt(description):
    prompt = f"""
You generate UCS-compliant sound effect names.

Rules:
- English only
- snake_case
- Object_Action_State order
- No spaces, no special characters
- If Korean onomatopoeia or terms appear, romanize them (e.g. 얼씨구 → eolsigu)
- Return ONLY the FXName

Sound description:
"{description}"
"""

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You generate UCS-compliant UCS FXName."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.2
        )

        fx_name = response.choices[0].message.content.strip().lower()
        fx_name = re.sub(r'[^a-z0-9_]', '', fx_name)

        return fx_name if fx_name else "unknown"

    except Exception as e:
        print("GPT error:", e)
        return build_fx_name_rule_based(description)




# UCS 공식 파일명 생성 코드
def build_ucs_filename(row):
    fx_name = build_fx_name_gpt(row["describe"])
    source_id = infer_source_id(row)
    user_data = extract_user_data_from_filename(row)
    user_category = build_user_category_gpt(row)

    filename = (
        f"{row['CatID']}-{user_category}-"
        f"{fx_name}_{CREATOR_ID}_{source_id}"
    )

    if user_data:
        filename += f"_{user_data}"

    return filename


# =====================
# UCS 파일명 생성
# =====================
# sound_df["UCS_Filename"] = sound_df.apply(build_ucs_filename, axis=1)


# =====================
# 결과 저장 (원본 보호)
# =====================
# sound_df.to_csv(
#     "output/KSL_RAW_SOUND_with_UCS.csv",
#     index=False,
#     encoding="utf-8-sig"
# )

# =====================
# 🔍 랜덤 4행 테스트용
# =====================
pd.set_option("display.max_columns", None)   # 모든 컬럼 표시
pd.set_option("display.max_colwidth", None)  # 문자열 안 자르기
pd.set_option("display.width", 2000)         # 출력 폭 늘리기

test_df = sound_df.sample(4, random_state=42).copy()

test_df["UCS_Filename"] = test_df.apply(build_ucs_filename, axis=1)

print(
    test_df[
        ["filename", "describe", "tag", "CatID", "similarity_score", "UCS_Filename"]
    ]
)
