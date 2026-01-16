# -*- coding: utf-8 -*-
# =====================================================
# KSL + UCS_RULE 매칭 스크립트 (UCS 파일명 생성 포함)
# KSL의 설명/태그로 UCS CatID 찾기 + 파일명 생성
# =====================================================

import pandas as pd
import os
import re
import json
from sklearn.metrics.pairwise import cosine_similarity
from sentence_transformers import SentenceTransformer
from openai import OpenAI
from pathlib import Path
from dotenv import load_dotenv

# ✅ .env 파일 로드
load_dotenv()

# ✅ OpenAI 클라이언트 초기화
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# UCS 파일명 규칙 상수
CREATOR_ID = "KSound"

print("="*70)
print("🎵 KSL × UCS_RULE 데이터셋 생성 (UCS 파일명 포함)")
print("="*70)

# =====================
# 1️⃣ 파일 로드
# =====================
print("\n📂 파일 로드 중...")

data_dir = os.path.join(os.path.dirname(__file__), "data")

ksl_file = os.path.join(data_dir, "KSL_RAW_SOUND.csv")
ucs_file = os.path.join(data_dir, "UCS_RULE.csv")

if not os.path.exists(ksl_file):
    print(f"❌ 파일 없음: {ksl_file}")
    exit(1)

if not os.path.exists(ucs_file):
    print(f"❌ 파일 없음: {ucs_file}")
    exit(1)

# 1-1. KSL 로드
ksl_df = pd.read_csv(ksl_file, encoding='utf-8')
print(f"✅ KSL 로드: {len(ksl_df)}개 행")
print(f"   칼럼: {list(ksl_df.columns)[:5]}")

# 🔥 🔥 🔥 테스트용: 랜덤 3행만 사용
TEST_MODE = True
TEST_SAMPLE_SIZE = 3

if TEST_MODE:
    ksl_df = ksl_df.sample(n=TEST_SAMPLE_SIZE, random_state=42).reset_index(drop=True)
    print(f"🧪 TEST MODE 활성화: 랜덤 {TEST_SAMPLE_SIZE}개 행만 사용")


# 1-2. UCS_RULE 로드
ucs_rule = pd.read_csv(ucs_file, encoding='utf-8')
print(f"✅ UCS_RULE 로드: {len(ucs_rule)}개 행")
print(f"   칼럼: {list(ucs_rule.columns)[:5]}")

# =====================
# 2️⃣ 임베딩 모델 로드
# =====================
print("\n🤖 임베딩 모델 로드 중...")

try:
    model = SentenceTransformer("models/ucs-finetuned-model")
    print("✅ 모델 로드 완료: models/ucs-finetuned-model")
except Exception as e:
    print(f"⚠️  모델 로드 실패: {e}")
    print("   'all-MiniLM-L6-v2'로 폴백")
    model = SentenceTransformer("all-MiniLM-L6-v2")

# =====================
# 3️⃣ 텍스트 빌드
# =====================
print("\n📝 텍스트 생성 중...")

def build_ksl_text(row):
    """KSL 행에서 검색 텍스트 생성"""
    parts = []
    if pd.notna(row.get("filename")):
        parts.append(str(row["filename"]))
    if pd.notna(row.get("describe")):
        parts.append(str(row["describe"]))
    if pd.notna(row.get("tag")):
        parts.append(str(row["tag"]))
    return " ".join(parts)


def build_ucs_text(row):
    """UCS_RULE 행에서 검색 텍스트 생성"""
    parts = []
    if pd.notna(row.get("Category")):
        parts.append(str(row["Category"]))
    if pd.notna(row.get("SubCategory")):
        parts.append(str(row["SubCategory"]))
    if pd.notna(row.get("Explanations")):
        parts.append(str(row["Explanations"]))
    if pd.notna(row.get("Synonyms")):
        parts.append(str(row["Synonyms"]))
    return " ".join(parts)


ksl_df["text"] = ksl_df.apply(build_ksl_text, axis=1)
ucs_rule["text"] = ucs_rule.apply(build_ucs_text, axis=1)
print("✅ 텍스트 생성 완료")

# =====================
# 4️⃣ 임베딩 생성
# =====================
print("\n🔢 임베딩 생성 중 (KSL)...")
ksl_embeddings = model.encode(ksl_df["text"].tolist(), show_progress_bar=True)
print(f"   KSL 임베딩 완료: {ksl_embeddings.shape}")

print("🔢 임베딩 생성 중 (UCS)...")
ucs_embeddings = model.encode(ucs_rule["text"].tolist(), show_progress_bar=True)
print(f"   UCS 임베딩 완료: {ucs_embeddings.shape}")

# =====================
# 5️⃣ 유사도 계산 및 매칭
# =====================
print("\n📊 유사도 계산 중...")
import numpy as np
similarity_matrix = cosine_similarity(ksl_embeddings, ucs_embeddings)
print(f"✅ 유사도 행렬 완성: {similarity_matrix.shape}")

# KSL 각 행에서 최고 유사도 매칭
ksl_df["CatID"] = None
ksl_df["similarity_score"] = None
ksl_df["confidence"] = None

best_indices = np.argmax(similarity_matrix, axis=1)
best_scores = np.max(similarity_matrix, axis=1)

for idx, best_idx in enumerate(best_indices):
    ksl_df.at[idx, "CatID"] = ucs_rule.iloc[best_idx]["CatID"]
    ksl_df.at[idx, "similarity_score"] = best_scores[idx]
    ksl_df.at[idx, "confidence"] = "HIGH" if best_scores[idx] >= 0.5 else "LOW"

# =====================
# 6️⃣ 신뢰도 통계
# =====================
print("\n✅ 매칭 결과:")
high_conf_count = (ksl_df["confidence"] == "HIGH").sum()
low_conf_count = (ksl_df["confidence"] == "LOW").sum()
print(f"   높은 신뢰도 (≥50%): {high_conf_count}개 ({high_conf_count/len(ksl_df)*100:.1f}%)")
print(f"   낮은 신뢰도 (<50%): {low_conf_count}개 ({low_conf_count/len(ksl_df)*100:.1f}%)")

# 유사도 분포
bins = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]
print("\n📈 유사도 점수 분포:")
for i in range(len(bins)-1):
    count = ((ksl_df["similarity_score"] >= bins[i]) & (ksl_df["similarity_score"] < bins[i+1])).sum()
    print(f"   {bins[i]:.1f} ~ {bins[i+1]:.1f}: {count}")

uncertain = low_conf_count







# =====================
# 7️⃣ UCS 파일명 생성 함수들
# =====================

DICT_PATH = "token_dictionary.json"

if os.path.exists(DICT_PATH):
    with open(DICT_PATH, "r", encoding="utf-8") as f:
        TOKEN_DICT = json.load(f)
else:
    TOKEN_DICT = {}

def tokenize_korean_description(text: str):
    text = re.sub(r"[^\w\s]", "", str(text))
    return re.split(r"[_\s]+", text)

def resolve_token_with_gpt(token: str):
    prompt = f"""
다음 한국어 단어를 UCS 음향 파일명에 적합하게 변환하세요.

규칙:
- 고유명사(악기, 리듬, 전통용어): 로마자 표기
- 일반 사물: 영어 단어
- 동작: 영어 동사 원형
- 결과는 소문자 알파벳만

단어: {token}

결과:
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.1,
        max_tokens=20
    )

    return response.choices[0].message.content.strip().lower()


def resolve_token(token: str):
    if token in TOKEN_DICT:
        return TOKEN_DICT[token]["value"]

    value = resolve_token_with_gpt(token)

    TOKEN_DICT[token] = {
        "type": "auto",
        "value": value
    }

    with open(DICT_PATH, "w", encoding="utf-8") as f:
        json.dump(TOKEN_DICT, f, ensure_ascii=False, indent=2)

    return value




def infer_source_id(row):
    """ST(스튜디오) 또는 FLD(필드/야외) 판단"""
    text = " ".join([
        str(row.get("filename", "")),
        str(row.get("describe", "")),
        str(row.get("tag", "")),
    ]).lower()

    field_keywords = ["시장", "야외", "거리", "지하철", "박물관", "자갈치", "거리음", "시장음"]

    if any(k in text for k in field_keywords):
        return "FLD"

    return "ST"


def build_user_category_gpt(row):
    """GPT로 UserCategory 생성: (CountryContext) 형식"""
    text = " ".join([
        str(row.get("filename", "")),
        str(row.get("describe", "")),
        str(row.get("tag", "")),
    ])

    prompt = f"""당신은 UCS UserCategory를 생성합니다.

규칙:
- 형식: (CountryContext)
- Country는 ISO 형식 단축명 (KOR, KR, JP, US 등)
- Context는 하나의 영어 단어, PascalCase
- Context 예시: Trad (전통), Subway (지하철), Market (시장), Museum (박물관), Farm (농장), Sea (바다), Street (거리), Workshop (작업장)
- 특정 장소인 경우 고유명사 사용 (예: Icheon Pig Museum → IcheonMuseum)
- 공백 없음
- 괄호 포함한 결과만 반환

음향 설명:
{text}"""

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "당신은 UCS UserCategory를 생성합니다."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.2,
            max_tokens=50
        )

        result = response.choices[0].message.content.strip()
        result = re.sub(r'[^A-Za-z0-9()]', '', result)

        return result if result.startswith("(") else "(KORTrad)"

    except Exception as e:
        print(f"⚠️  UserCategory GPT 오류: {e}")
        return "(KORTrad)"


def extract_user_data_from_filename(row):
    """파일명/설명/태그에서 마이크, 테이크, 샘플레이트 추출"""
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
    """규칙 기반 FXName 생성 (GPT 백업용)"""
    text = str(description).lower()
    text = re.sub(r'[^a-z0-9\s]', '', text)
    words = text.split()[:3]
    return "_".join(words) if words else "sound_effect"


def build_fx_name_gpt(description):
    """GPT로 FXName 생성: Object_Action_State 형식"""
    prompt = f"""당신은 UCS 호환 음향효과명을 생성합니다.

규칙:
- 영어만 사용
- snake_case (단어는 언더스코어로 연결)
- Object_Action_State 순서
- 공백, 특수문자 제거
- 한국어 의성어나 용어가 있으면 로마자 표기 (예: 얼씨구 → eolsigu)
- FXName만 반환 (다른 설명 없음)

음향 설명:
"{description}"

결과 (FXName만):"""

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "당신은 UCS 호환 FXName을 생성합니다."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.2,
            max_tokens=50
        )

        fx_name = response.choices[0].message.content.strip().lower()
        fx_name = re.sub(r'[^a-z0-9_]', '', fx_name)

        return fx_name if fx_name else "unknown"

    except Exception as e:
        print(f"⚠️  FXName GPT 오류: {e}")
        return build_fx_name_rule_based(description)




def build_ucs_filename(row):
    """UCS 공식 파일명 생성
    형식: CatID-(UserCategory)-FXName_CreatorID_SourceID_UserData
    예: 00001-(KORTrad)-goose_call_group_KSound_ST_MKH8060
    """
    fx_name = build_fx_name_gpt(row.get("describe", "sound"))
    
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
# 🔍 TEST MODE: 터미널 출력 전용 (CSV 저장 없음)
# =====================
if TEST_MODE:
    pd.set_option("display.max_columns", None)
    pd.set_option("display.max_colwidth", None)
    pd.set_option("display.width", 2000)

    print("\n" + "="*100)
    print("🧪 TEST MODE 결과 (랜덤 3행)")
    print("="*100)

    # ⚠️ 이 시점에는 아직 UCS_Filename이 없으므로 여기서 생성
    test_df = ksl_df.copy()
    test_df["UCS_Filename"] = test_df.apply(build_ucs_filename, axis=1)

    print(
        test_df[
            ["filename", "describe", "tag", "CatID", "similarity_score", "UCS_Filename"]
        ]
    )

    print("\n📊 TEST MODE 신뢰도 요약")
    print("-"*80)
    low_conf = (test_df["similarity_score"] < 0.5).sum()
    print(f"검토 필요: {low_conf}/{len(test_df)} ({low_conf/len(test_df)*100:.1f}%)")

    print("\n✅ TEST MODE 종료 → 전체 배치/CSV 저장 단계 건너뜀")
    exit(0)


# =====================
# 8️⃣ 파일명 생성 (배치 처리)
# =====================
print("\n🎬 UCS 파일명 생성 중...")
print("   (GPT API 호출 중... 시간이 걸릴 수 있습니다)\n")

# 진행률 표시 함수
def show_progress(current, total, step=100):
    if current % step == 0 or current == total:
        print(f"   진행: {current}/{total} ({current/total*100:.1f}%)")

# 배치 처리: 100개씩 묶어서 처리
batch_size = 100
ucs_filenames = []

# 🔥 중간 저장 설정
SAVE_EVERY = 500  # 500개마다 중간 저장
partial_output = os.path.join(data_dir, "ksl_training_dataset_partial.csv")



# for i in range(0, len(ksl_df), batch_size):
#     batch = ksl_df.iloc[i:i+batch_size]
    
#     for idx, (_, row) in enumerate(batch.iterrows()):
#         try:
#             ucs_fn = build_ucs_filename(row)
#             ucs_filenames.append(ucs_fn)
#         except Exception as e:
#             print(f"   ⚠️  행 {i+idx} 오류: {e}")
#             ucs_filenames.append(f"{row['CatID']}-unknown-unknown_KSound_ST")
        
#         show_progress(i + idx + 1, len(ksl_df), step=50)

for i in range(0, len(ksl_df), batch_size):
    batch = ksl_df.iloc[i:i+batch_size]

    for idx, (_, row) in enumerate(batch.iterrows()):
        current = i + idx + 1

        try:
            ucs_fn = build_ucs_filename(row)
        except Exception as e:
            print(f"   ⚠️  행 {current} 오류: {e}")
            ucs_fn = f"{row['CatID']}-unknown-unknown_KSound_ST"

        ucs_filenames.append(ucs_fn)
        show_progress(current, len(ksl_df), step=50)

        # ✅ 중간 저장
        if current % SAVE_EVERY == 0:
            ksl_df.loc[:current-1, "UCS_Filename"] = ucs_filenames
            ksl_df.to_csv(
                partial_output,
                index=False,
                encoding="utf-8-sig"
            )
            print(f"💾 중간 저장 완료: {current}개")


ksl_df["UCS_Filename"] = ucs_filenames
print("✅ 파일명 생성 완료")

# =====================
# 9️⃣ 최종 칼럼 정리
# =====================
print("\n📋 최종 데이터셋 준비 중...")

# 최종 출력 칼럼 순서
output_cols = [
    "page", "id", "filename", "describe", "tag", "link",
    "text", "CatID", "similarity_score", "confidence", "UCS_Filename"
]

# 필요한 칼럼만 선택
training_df = ksl_df[[col for col in output_cols if col in ksl_df.columns]]

print(f"✅ 최종 칼럼 ({len(training_df.columns)}개):")
for i, col in enumerate(training_df.columns):
    print(f"   {i+1}. {col}")

print(f"✅ 최종 데이터셋 크기: {len(training_df)}행")

# =====================
# 🔟 파일 저장
# =====================
print("\n💾 파일 저장 중...")

output_file = os.path.join(data_dir, "ksl_training_dataset.csv")
training_df.to_csv(output_file, index=False, encoding='utf-8-sig')
print(f"✅ 저장 완료: {output_file}")

# =====================
# 1️⃣1️⃣ 샘플 출력
# =====================
print("\n" + "="*80)
print("📊 샘플 데이터 (신뢰도 높은 순, 상위 3개):")
print("="*80)

high_conf = training_df[training_df["confidence"] == "HIGH"].nlargest(3, 'similarity_score')
for idx, (_, row) in enumerate(high_conf.iterrows(), 1):
    print(f"\n【{idx}】 {row['filename']}")
    print(f"   📝 설명: {str(row.get('describe', 'N/A'))[:60]}...")
    print(f"   📂 CatID: {row['CatID']}")
    print(f"   📊 신뢰도: {row['similarity_score']:.1%}")
    print(f"   📛 UCS 파일명: {row['UCS_Filename']}")

print("\n" + "="*80)
print("⚠️  신뢰도 낮은 항목 (하위 3개):")
print("="*80)

low_conf = training_df[training_df["confidence"] == "LOW"].nsmallest(3, 'similarity_score')
if len(low_conf) > 0:
    for idx, (_, row) in enumerate(low_conf.iterrows(), 1):
        print(f"\n【{idx}】 {row['filename']}")
        print(f"   📝 설명: {str(row.get('describe', 'N/A'))[:60]}...")
        print(f"   📂 CatID: {row['CatID']}")
        print(f"   📊 신뢰도: {row['similarity_score']:.1%}")
        print(f"   📛 UCS 파일명: {row['UCS_Filename']}")
else:
    print("   모든 항목이 높은 신뢰도를 가지고 있습니다! ✨")

print("\n" + "="*80)
print("✨ 완료!")
print("="*80)
print(f"""
📊 요약:
   - 총 샘플: {len(training_df)}개
   - 높은 신뢰도: {high_conf_count}개 ({high_conf_count/len(training_df)*100:.1f}%)
   - 낮은 신뢰도: {low_conf_count}개 ({low_conf_count/len(training_df)*100:.1f}%)
   - UCS 파일명: 모든 행에 생성됨 ✅

다음 단계:

1️⃣ finetune.py 실행:
   python finetune.py

2️⃣ 파인튜닝된 모델로 분류:
   python ucs-classify.py

⚠️  주의사항:
   - 신뢰도 <50%인 데이터 {uncertain}개는 정확도 영향
   - 필요시 신뢰도 높은 데이터만 필터링 가능:
     training_df[training_df['confidence'] == 'HIGH']
""")
