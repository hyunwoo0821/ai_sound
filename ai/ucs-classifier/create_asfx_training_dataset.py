# =====================================================
# ASFx + UCS_RULE 매칭 스크립트
# ASFx의 ucs_category, ucs_subcategory로 CatID 찾기
# =====================================================

import pandas as pd
import os

print("="*70)
print("🎵 ASFx × UCS_RULE 데이터셋 생성")
print("="*70)

# =====================
# 파일 로드
# =====================
print("\n📂 파일 로드 중...")

# 데이터 폴더 경로 설정
data_dir = os.path.join(os.path.dirname(__file__), "data")
asfx_file = os.path.join(data_dir, "asfx_eval_cards.csv")
ucs_file = os.path.join(data_dir, "UCS_RULE.csv")

print(f"   찾는 위치: {data_dir}")
print(f"   ASFx: asfx_eval_cards.csv")
print(f"   UCS_RULE: UCS_RULE.csv")

try:
    asfx_df = pd.read_csv(asfx_file)
    print(f"   ASFx 로드: {len(asfx_df)}개 행")
except FileNotFoundError:
    print(f"❌ asfx_eval_cards.csv를 찾을 수 없습니다")
    print(f"\n  다운로드 방법:")
    print("   1. https://zenodo.org/records/17237181 에 접속")
    print("   2. 'asfx_eval_cards.csv' 파일 다운로드")
    print(f"   3. 이 위치에 저장:\n      {asfx_file}")
    exit()

try:
    ucs_rule_df = pd.read_csv(ucs_file)
    print(f"✅ UCS_RULE 로드: {len(ucs_rule_df)}개 행")
except FileNotFoundError:
    print("❌ UCS_RULE.csv를 찾을 수 없습니다")
    exit()

# =====================
# 칼럼명 확인
# =====================
print("\n   칼럼 확인 중...")
print(f"ASFx 칼럼: {list(asfx_df.columns)}")
print(f"UCS_RULE 칼럼: {list(ucs_rule_df.columns)}")

# 칼럼명 정규화 (소문자로 통일)
asfx_df.columns = asfx_df.columns.str.lower()
ucs_rule_df.columns = ucs_rule_df.columns.str.lower()

# =====================
# UCS_RULE 매핑 생성
# =====================
print("\n🔗 UCS 매핑 테이블 생성...")

# Category + SubCategory → CatID 매핑
ucs_mapping = {}
for idx, row in ucs_rule_df.iterrows():
    cat = str(row.get('category', '')).strip()
    subcat = str(row.get('subcategory', '')).strip()
    catid = row.get('catid', '')
    
    # 매핑 키 생성 (대소문자 무시)
    key = (cat.upper(), subcat.upper())
    ucs_mapping[key] = catid

print(f"✅ 매핑 생성: {len(ucs_mapping)}개 항목")

# =====================
# CatID 찾기
# =====================
print("\n ASFx에 CatID 추가 중...")

def find_catid(row):
    """ASFx 행에서 ucs_category, ucs_subcategory로 CatID 찾기"""
    cat = str(row.get('ucs_category', '')).strip()
    subcat = str(row.get('ucs_subcategory', '')).strip()
    
    key = (cat.upper(), subcat.upper())
    
    # 정확한 매치 찾기
    if key in ucs_mapping:
        return ucs_mapping[key]
    
    # 대소문자 무시 매치 시도
    for map_key, catid in ucs_mapping.items():
        if map_key[0] == cat.upper() and map_key[1] == subcat.upper():
            return catid
    
    return "UNKNOWN"  # 매치 안 되면 UNKNOWN

asfx_df['catid'] = asfx_df.apply(find_catid, axis=1)

# 매칭 결과 확인
matched = (asfx_df['catid'] != 'UNKNOWN').sum()
not_matched = (asfx_df['catid'] == 'UNKNOWN').sum()

print(f"매칭 완료:")
print(f"   성공: {matched}개 ({matched/len(asfx_df)*100:.1f}%)")
print(f"   실패: {not_matched}개 ({not_matched/len(asfx_df)*100:.1f}%)")

# =====================
# 매칭 실패 분석
# =====================
if not_matched > 0:
    print(f"\n⚠️  매칭 실패 항목:")
    failed = asfx_df[asfx_df['catid'] == 'UNKNOWN']
    for idx, row in failed.head(5).iterrows():
        print(f"   - {row.get('ucs_category', 'N/A')} / {row.get('ucs_subcategory', 'N/A')}")

# =====================
# 모든 칼럼 선택 (파인튜닝에 필요한 모든 정보)
# =====================
print("\n📋 학습용 데이터셋 구성...")

# asfx_df에 이미 catid 칼럼이 있으므로 그대로 사용
training_df = asfx_df.copy()

# 모든 칼럼 유지 (이미 catid 포함됨)
required_cols = list(asfx_df.columns)

print(f"✅ 포함될 칼럼 ({len(required_cols)}개):")
for col in required_cols:
    print(f"   - {col}")

# 데이터셋 생성
training_df = training_df[required_cols].copy()

# CatID 컬럼명 통일 (finetune.py와 맞추기)
training_df = training_df.rename(columns={'catid': 'CatID'})

print(f"✅ 최종 칼럼: {list(training_df.columns)}")
print(f"✅ 데이터셋 크기: {len(training_df)}행")

# =====================
# 파일 저장
# =====================
print("\n파일 저장 중...")

output_file = os.path.join(data_dir, "asfx_training_dataset.csv")
training_df.to_csv(output_file, index=False, encoding='utf-8-sig')
print(f"저장 완료: {output_file}")

# =====================
# 샘플 출력
# =====================
print("\n" + "="*70)
print("샘플 데이터 (상위 5개):")
print("="*70)
print(training_df.head(10).to_string(index=False))

print("\n" + "="*70)
print("완료!")
print("="*70)
