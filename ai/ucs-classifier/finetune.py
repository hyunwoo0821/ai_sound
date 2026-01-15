# =====================================================
# UCS 분류 모델 파인튜닝 (ASFx 데이터셋 사용)
# =====================================================

import pandas as pd
import numpy as np
from sentence_transformers import SentenceTransformer, InputExample, losses
from torch.utils.data import DataLoader
from sklearn.model_selection import train_test_split
import torch

print("🎵 ASFx 데이터셋 로드 중...")

# =====================
# 1️⃣ 데이터 로드
# =====================
import os
data_dir = os.path.join(os.path.dirname(__file__), "data")
asfx_file = os.path.join(data_dir, "asfx_training_dataset.csv")

try:
    # ASFx 학습 데이터셋 로드
    asfx_df = pd.read_csv(asfx_file)
    print(f"✅ ASFx 데이터셋 로드: {len(asfx_df)}개 샘플")
    print(f"   칼럼: {list(asfx_df.columns)}")
    
except FileNotFoundError:
    print("❌ 오류: ASFx 데이터셋을 찾을 수 없습니다.")
    print("   다운로드 위치: https://zenodo.org/records/17237181")
    exit()


# =====================
# 2️⃣ 텍스트 준비
# =====================
# 텍스트 = 오디오 설명 (파일명, noun, verb, context)
def build_text(row):
    """텍스트 생성: 파일명 + 설명 단어들"""
    parts = []
    
    # 필요한 칼럼만 사용
    if 'filename' in row and pd.notna(row['filename']):
        parts.append(str(row['filename']).split('.')[0])  # 확장자 제거
    
    # 있으면 추가
    for col in ['noun', 'verb', 'context']:
        if col in row and pd.notna(row[col]):
            parts.append(str(row[col]))
    
    return " ".join(parts) if parts else "unknown"


# UCS 카테고리를 레이블로 변환 (예: "METLImpt" → 0, "DOORWood" → 1)
def create_labels(df):
    """CatID를 숫자 레이블로 변환"""
    ucs_col = 'CatID'  # 수정된 CSV의 칼럼명
    
    if ucs_col not in df.columns:
        print(f"❌ 오류: {ucs_col} 칼럼을 찾을 수 없습니다.")
        print(f"   가능한 칼럼: {list(df.columns)}")
        exit()
    
    # 고유한 CatID 리스트
    unique_categories = df[ucs_col].unique()
    category_to_id = {cat: idx for idx, cat in enumerate(unique_categories)}
    
    # 숫자 레이블로 변환
    labels = df[ucs_col].map(category_to_id)
    
    return labels, category_to_id, unique_categories


print("\n🔄 텍스트 생성 중...")
asfx_df['text'] = asfx_df.apply(build_text, axis=1)
labels, cat_to_id, all_categories = create_labels(asfx_df)

print(f"✅ 텍스트 생성 완료")
print(f"   총 카테고리: {len(all_categories)}")
print(f"   샘플 텍스트: {asfx_df['text'].iloc[0]}")
print(f"   샘플 라벨: {labels.iloc[0]} ({all_categories[labels.iloc[0]]})")


# =====================
# 3️⃣ 학습/테스트 데이터 분할
# =====================
print("\n📊 데이터 분할 중...")

# stratify를 None으로 설정 (샘플이 적은 카테고리 때문)
X_train, X_test, y_train, y_test = train_test_split(
    asfx_df['text'].values,
    labels.values,
    test_size=0.2,  # 80% 학습, 20% 테스트
    random_state=42,
    stratify=None  # 클래스 균형 유지 불가 (샘플 부족 카테고리 때문)
)

print(f"✅ 분할 완료:")
print(f"   학습 데이터: {len(X_train)}개")
print(f"   테스트 데이터: {len(X_test)}개")


# =====================
# 4️⃣ 파인튜닝 데이터 준비
# =====================
print("\n🎓 파인튜닝 데이터 준비 중...")

# Sentence Transformer는 (텍스트1, 텍스트2, 유사도) 형태의 학습 데이터 필요
# 같은 카테고리 = 유사도 1.0, 다른 카테고리 = 유사도 0.0

train_examples = []

for i in range(len(X_train)):
    # 같은 카테고리 샘플 찾기
    same_category_idx = np.where(y_train == y_train[i])[0]
    if len(same_category_idx) > 1:
        # 자신을 제외한 같은 카테고리 샘플
        other_idx = np.random.choice(same_category_idx[same_category_idx != i])
        train_examples.append(InputExample(
            texts=[X_train[i], X_train[other_idx]],
            label=1.0  # 같은 카테고리 = 유사도 높음
        ))
    
    # 다른 카테고리 샘플 찾기
    different_category_idx = np.where(y_train != y_train[i])[0]
    if len(different_category_idx) > 0:
        other_idx = np.random.choice(different_category_idx)
        train_examples.append(InputExample(
            texts=[X_train[i], X_train[other_idx]],
            label=0.0  # 다른 카테고리 = 유사도 낮음
        ))

print(f"✅ 학습 쌍 생성: {len(train_examples)}개")


# =====================
# 5️⃣ 모델 로드 및 파인튜닝
# =====================
print("\n🤖 모델 로드 중...")

# 기존 모델 로드 (또는 새로 다운로드)
model = SentenceTransformer("all-MiniLM-L6-v2")

# 학습 데이터로더
train_dataloader = DataLoader(
    train_examples,
    shuffle=True,
    batch_size=16
)

# 손실 함수: 코사인 유사도 기반
train_loss = losses.CosineSimilarityLoss(model)

print("🎯 파인튜닝 시작...")
print("   (GPU 있으면 빠름, CPU면 느림 - 10~30분)")

# 파인튜닝 실행 (epochs = 반복 횟수)
model.fit(
    train_objectives=[(train_dataloader, train_loss)],
    epochs=10,
    warmup_steps=100,
    show_progress_bar=True
)

print("✅ 파인튜닝 완료!")


# =====================
# 6️⃣ 모델 저장 및 평가
# =====================
print("\n💾 모델 저장 중...")

model.save("models/ucs-finetuned-model")
print("✅ 모델 저장됨: models/ucs-finetuned-model")

# 테스트 데이터로 간단한 평가
print("\n📈 모델 평가 중...")

# 테스트 임베딩 생성
test_embeddings = model.encode(X_test, convert_to_tensor=True)

# 각 테스트 샘플에서 가장 유사한 학습 샘플 찾기
from sklearn.metrics.pairwise import cosine_similarity

train_embeddings = model.encode(X_train, convert_to_tensor=True)
similarity_matrix = cosine_similarity(
    test_embeddings.cpu().numpy(),
    train_embeddings.cpu().numpy()
)

# 정확도 계산
correct = 0
for i in range(len(X_test)):
    predicted_idx = similarity_matrix[i].argmax()
    predicted_label = y_train[predicted_idx]
    
    if predicted_label == y_test[i]:
        correct += 1

accuracy = correct / len(X_test) * 100
print(f"📊 테스트 정확도: {accuracy:.1f}%")
print(f"   ({correct}/{len(X_test)} 정답)")
print("\n🎉 파인튜닝 완료!")