
import streamlit as st
import pandas as pd
from pathlib import Path

# PAGE CONFIGURATION
st.set_page_config(
    page_title="FoodIntel AI",
    page_icon="🌱",
    layout="wide"
)

st.markdown("""
<style>
.block-container {
    padding-top: 2rem;
    max-width: 1400px;
}
[data-testid="stMetric"] {
    background-color: rgba(46, 125, 50, 0.08);
    padding: 18px;
    border-radius: 12px;
    border: 1px solid rgba(46, 125, 50, 0.2);
}
</style>
""", unsafe_allow_html=True)

# LOAD DATA
@st.cache_data
def load_data():
    folder = Path(__file__).parent

    products = pd.read_csv(
        folder / "foodintel_processed_products.csv"
    )

    ingredients = pd.read_csv(
        folder / "foodintel_ingredient_summary.csv",
        index_col=0
    )

    similarity = pd.read_csv(
        folder / "foodintel_similarity_matrix.csv",
        index_col=0
    )

    products["fdcId"] = products["fdcId"].astype(str)
    similarity.index = similarity.index.astype(str)
    similarity.columns = similarity.columns.astype(str)

    return products, ingredients, similarity

df, ingredient_summary, similarity = load_data()

# NUTRITIONAL ATTRIBUTES
nutrition = {
    "protein_g": "Protein (g)",
    "fat_g": "Total fat (g)",
    "carbs_g": "Carbohydrates (g)",
    "calories_kcal": "Energy (kcal)",
    "fiber_g": "Dietary fiber (g)",
    "sodium_mg": "Sodium (mg)",
    "saturated_fat_g": "Saturated fat (g)"
}

# SIDEBAR
st.sidebar.title("🌱 FoodIntel AI")
st.sidebar.caption("Competitive intelligence for food innovation")

page = st.sidebar.radio(
    "Navigation",
    [
        "Overview",
        "Product Explorer",
        "Competitive Benchmarking",
        "Innovation Insights"
    ]
)

st.sidebar.divider()
st.sidebar.markdown("**Data source:** USDA FoodData Central")
st.sidebar.caption("Category: Plant-based burgers")
st.sidebar.caption("Developed by Shayanti Minj")
st.sidebar.caption("UC Berkeley | School of Information")

# OVERVIEW
if page == "Overview":

    st.title("🌱 FoodIntel AI")
    st.subheader("Smarter competitive research. Better product decisions.")

    st.write("""
    An interactive competitive intelligence platform designed
    to help food scientists, product developers and innovation
    teams discover competitors, benchmark nutritional profiles,
    and identify potential formulation opportunities.
    """)

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Product records", len(df))
    c2.metric("Brand owners", df["brandOwner"].nunique())
    c3.metric("Ingredient features", len(ingredient_summary))
    c4.metric("Similarity scores", similarity.size)

    st.divider()

    st.subheader("Ingredient landscape")

    st.bar_chart(
        ingredient_summary["Prevalence (%)"].head(10),
        horizontal=True,
        color="#2E7D32"
    )

    st.subheader("Explore the platform")

    a, b, c = st.columns(3)

    with a:
        st.markdown("### 🔍 Product Explorer")
        st.write("Search products, brands and ingredient lists.")

    with b:
        st.markdown("### 📊 Competitive Benchmarking")
        st.write("Discover similar products and compare nutrition.")

    with c:
        st.markdown("### 💡 Innovation Insights")
        st.write("Explore ingredient trends and formulation opportunities.")

# PRODUCT EXPLORER
elif page == "Product Explorer":

    st.title("🔍 Product Explorer")

    query = st.text_input(
        "Search products, brands or ingredients",
        placeholder="Try Beyond Meat, pea protein or methylcellulose"
    )

    brands = st.multiselect(
        "Filter by brand owner",
        sorted(df["brandOwner"].dropna().unique())
    )

    filtered = df.copy()

    if query:
        mask = (
            filtered["description"].str.contains(
                query, case=False, na=False, regex=False
            )
            | filtered["brandOwner"].str.contains(
                query, case=False, na=False, regex=False
            )
            | filtered["ingredients"].str.contains(
                query, case=False, na=False, regex=False
            )
        )
        filtered = filtered[mask]

    if brands:
        filtered = filtered[
            filtered["brandOwner"].isin(brands)
        ]

    st.metric("Matching products", len(filtered))

    columns = [
        "description",
        "brandOwner",
        "protein_g",
        "fat_g",
        "calories_kcal",
        "fiber_g",
        "sodium_mg"
    ]

    st.dataframe(
        filtered[columns].rename(columns={
            "description": "Product",
            "brandOwner": "Brand owner",
            **nutrition
        }),
        use_container_width=True,
        hide_index=True
    )

    if not filtered.empty:

        st.subheader("Product details")

        selected = st.selectbox(
            "Select a product",
            filtered["fdcId"].tolist(),
            format_func=lambda x: (
                filtered.loc[
                    filtered["fdcId"] == x,
                    "description"
                ].iloc[0] + " | " + x
            )
        )

        product = filtered[
            filtered["fdcId"] == selected
        ].iloc[0]

        st.write("**Brand owner:**", product["brandOwner"])
        st.write("**Ingredients:**", product["ingredients"])

        st.caption("Nutritional values are reported per 100 g.")

    st.download_button(
        "Download search results",
        filtered.to_csv(index=False),
        "foodintel_search_results.csv",
        "text/csv"
    )

# COMPETITIVE BENCHMARKING
elif page == "Competitive Benchmarking":

    st.title("📊 Competitive Benchmarking")

    st.write("""
    Select a reference product to discover its closest
    matches based on nutritional and ingredient similarity.
    """)

    labels = {
        row["fdcId"]:
        f'{row["brandOwner"]} | {row["description"]} | {row["fdcId"]}'
        for _, row in df.iterrows()
    }

    selected = st.selectbox(
        "Reference product",
        list(labels.keys()),
        format_func=lambda x: labels[x]
    )

    c1, c2 = st.columns(2)

    with c1:
        top_n = st.slider("Number of matches", 3, 10, 5)

    with c2:
        external_only = st.checkbox(
            "Exclude same brand owner",
            value=True
        )

    reference = df[df["fdcId"] == selected].iloc[0]

    scores = similarity.loc[selected].drop(
        selected, errors="ignore"
    ).sort_values(ascending=False)

    matches = df.copy()

    matches["Similarity"] = matches["fdcId"].map(scores)

    matches = matches.dropna(subset=["Similarity"])

    if external_only:
        matches = matches[
            matches["brandOwner"] != reference["brandOwner"]
        ]

    matches = matches.sort_values(
        "Similarity", ascending=False
    ).head(top_n)

    st.subheader("Reference product")

    st.markdown(f'**{reference["description"]}**')
    st.caption(reference["brandOwner"])

    a, b, c, d = st.columns(4)

    a.metric("Protein", f'{reference["protein_g"]:.1f} g')
    b.metric("Energy", f'{reference["calories_kcal"]:.0f} kcal')
    c.metric("Fiber", f'{reference["fiber_g"]:.1f} g')
    d.metric("Sodium", f'{reference["sodium_mg"]:.0f} mg')

    st.caption("All nutritional values per 100 g.")

    if matches.empty:
        st.warning("No matching products found.")
        st.stop()

    st.subheader("Closest product matches")

    st.dataframe(
        matches[
            [
                "brandOwner",
                "description",
                "Similarity",
                "protein_g",
                "calories_kcal",
                "sodium_mg"
            ]
        ].rename(columns={
            "brandOwner": "Brand owner",
            "description": "Product",
            **nutrition
        }),
        use_container_width=True,
        hide_index=True
    )

    chart_data = matches.copy()

    chart_data["Product"] = (
        chart_data["brandOwner"] + " | "
        + chart_data["description"] + " | "
        + chart_data["fdcId"]
    )

    st.bar_chart(
        chart_data.set_index("Product")["Similarity"],
        horizontal=True,
        color="#2E7D32"
    )

    st.caption(
        "Cosine similarity measures feature similarity, "
        "not the probability of a competitive relationship."
    )

    st.divider()
    st.subheader("Nutritional benchmarking")

    benchmark = pd.DataFrame({
        "Reference product":
            reference[list(nutrition)].astype(float),
        "Selected matches median":
            matches[list(nutrition)].median(),
        "Dataset median":
            df[list(nutrition)].median()
    })

    st.dataframe(
        benchmark.rename(index=nutrition).round(2),
        use_container_width=True
    )

    metric = st.selectbox(
        "Select nutritional attribute",
        list(nutrition.keys()),
        format_func=lambda x: nutrition[x]
    )

    st.bar_chart(
        benchmark.loc[metric],
        color="#2E7D32"
    )

    st.divider()
    st.subheader("💡 Potential formulation opportunities")

    goals = {
        "protein_g": ("Increase protein", "increase"),
        "fiber_g": ("Increase dietary fiber", "increase"),
        "sodium_mg": ("Reduce sodium", "decrease"),
        "saturated_fat_g": ("Reduce saturated fat", "decrease"),
        "calories_kcal": ("Reduce energy", "decrease")
    }

    opportunities = []

    for key, (action, direction) in goals.items():

        current = benchmark.loc[key, "Reference product"]
        target = benchmark.loc[key, "Selected matches median"]

        if pd.isna(current) or pd.isna(target):
            continue

        difference = target - current

        if (
            direction == "increase" and difference > 0
        ) or (
            direction == "decrease" and difference < 0
        ):
            opportunities.append({
                "Potential action": action,
                "Current value": round(current, 2),
                "Benchmark": round(target, 2),
                "Difference": round(difference, 2)
            })

    if opportunities:
        st.dataframe(
            pd.DataFrame(opportunities),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info(
            "No opportunities identified under the "
            "selected benchmarking rules."
        )

    st.caption(
        "These are exploratory, rule-based insights, "
        "not validated formulation recommendations."
    )

    st.download_button(
        "Download competitor report",
        matches.to_csv(index=False),
        "foodintel_competitor_report.csv",
        "text/csv"
    )

# INNOVATION INSIGHTS
elif page == "Innovation Insights":

    st.title("💡 Innovation Insights")

    st.write("""
    Explore ingredient prevalence and identify less common
    formulation approaches within the current dataset.
    """)

    st.subheader("Ingredient prevalence")

    st.bar_chart(
        ingredient_summary["Prevalence (%)"],
        horizontal=True,
        color="#2E7D32"
    )

    st.dataframe(
        ingredient_summary,
        use_container_width=True
    )

    threshold = st.slider(
        "Low-prevalence threshold (%)",
        0, 50, 10
    )

    emerging = ingredient_summary[
        ingredient_summary["Prevalence (%)"] <= threshold
    ]

    st.subheader("Ingredients for further exploration")

    st.dataframe(
        emerging,
        use_container_width=True
    )

    st.info("""
    Low ingredient prevalence may motivate further research.
    It does not establish unmet consumer demand or a
    confirmed market opportunity.
    """)

# FOOTER
st.divider()

st.caption(
    "FoodIntel AI | Research prototype | "
    "Python · Regular Expressions · Dictionaries · "
    "Linear Algebra · Cosine Similarity"
)

st.caption(
    "Dataset limitations: 50 USDA product records; "
    "possible formulation duplicates, missing values "
    "and incomplete market coverage."
)
