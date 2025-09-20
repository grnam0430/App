import streamlit as st
import requests
import random
import pandas as pd
import matplotlib.pyplot as plt

# -------------------------------
# USDA FoodData Central API 설정
API_KEY = "9guUpxRnVUlGywtInQHIoP8pgTIKVeKiBLOgMGui"  # 👉 여기에 USDA API 키 입력
SEARCH_URL = "https://api.nal.usda.gov/fdc/v1/foods/search"

# -------------------------------
# USDA API에서 음식 검색 함수
def search_food(query, max_results=15):
    params = {
        "api_key": API_KEY,
        "query": query,
        "pageSize": max_results,
        "dataType": ["Branded", "Foundation", "Survey (FNDDS)"]
    }
    response = requests.get(SEARCH_URL, params=params)
    if response.status_code == 200:
        foods = response.json().get("foods", [])
        results = []
        for food in foods:
            name = food.get("description", "Unknown Food")
            nutrients = {n["nutrientName"]: n["value"] for n in food.get("foodNutrients", [])}
            calories = nutrients.get("Energy", 0)
            protein = nutrients.get("Protein", 0)
            fat = nutrients.get("Total lipid (fat)", 0)
            carbs = nutrients.get("Carbohydrate, by difference", 0)
            results.append({
                "name": name,
                "calories": calories,
                "protein": protein,
                "fat": fat,
                "carbs": carbs
            })
        return results
    else:
        return []

# -------------------------------
# 추천 알고리즘
def recommend_snacks(snacks, mode="low_calorie", top_n=5):
    df = pd.DataFrame(snacks)
    if df.empty:
        return []

    if mode == "low_calorie":
        return df.sort_values("calories").head(top_n)
    elif mode == "high_protein":
        return df.sort_values("protein", ascending=False).head(top_n)
    elif mode == "balanced":
        # 단백질/지방/탄수화물 비율이 비슷한 음식 찾기
        df["balance_score"] = (df["protein"] + df["fat"] + df["carbs"]) - abs(df["protein"]-df["fat"]) - abs(df["protein"]-df["carbs"])
        return df.sort_values("balance_score", ascending=False).head(top_n)
    elif mode == "random":
        return df.sample(1)
    return []

# -------------------------------
# Streamlit UI
st.title("🥗 건강한 간식 추천 ☆")
st.write("실제 USDA 음식 데이터베이스를 활용해 시간대와 조건에 맞는 건강 간식을 추천해드려요!")

# 시간대 선택
time_choice = st.radio("🕒 지금은 어떤 시간대인가요?", ["아침", "점심", "저녁", "야식"])

# USDA에서 불러올 기본 검색 키워드 (시간대별 대표 간식)
time_based_queries = {
    "아침": ["yogurt", "banana", "oatmeal"],
    "점심": ["salad", "boiled egg", "sandwich"],
    "저녁": ["sweet potato", "grilled chicken", "tofu"],
    "야식": ["almond", "cucumber", "apple"]
}
query_list = time_based_queries[time_choice]

# USDA에서 음식 데이터 가져오기
all_snacks = []
for q in query_list:
    all_snacks.extend(search_food(q))

# 추천 결과 출력
if all_snacks:
    st.header(f"✅ {time_choice}에 먹기 좋은 간식 추천")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.subheader("저칼로리 TOP 5")
        low_cal = recommend_snacks(all_snacks, "low_calorie")
        st.dataframe(low_cal[["name", "calories", "protein"]])

    with col2:
        st.subheader("고단백 TOP 5")
        high_protein = recommend_snacks(all_snacks, "high_protein")
        st.dataframe(high_protein[["name", "calories", "protein"]])

    with col3:
        st.subheader("균형 잡힌 추천")
        balanced = recommend_snacks(all_snacks, "balanced")
        st.dataframe(balanced[["name", "calories", "protein", "fat", "carbs"]])

    # -------------------------------
    # 랜덤 추천 버튼
    st.header("🎲 랜덤 건강 간식 뽑기")
    if st.button("오늘의 랜덤 간식!"):
        rand_snack = recommend_snacks(all_snacks, "random")
        st.success(f"👉 {rand_snack.iloc[0]['name']} ({rand_snack.iloc[0]['calories']} kcal, 단백질 {rand_snack.iloc[0]['protein']} g)")

    # -------------------------------
    # 칼로리 시각화
    st.header("📊 추천 리스트 칼로리 비교")
    chart_df = pd.concat([low_cal, high_protein, balanced]).drop_duplicates("name")
    plt.figure(figsize=(8,5))
    plt.barh(chart_df["name"], chart_df["calories"])
    plt.xlabel("Calories (kcal)")
    plt.title("추천 간식 칼로리 비교")
    st.pyplot(plt)

else:
    st.warning("😢 USDA API에서 간식 데이터를 불러오지 못했어요.")
