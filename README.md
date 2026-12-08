# Behind the Bite

### Discover. Compare. Innovate.

A data-driven competitive intelligence platform that transforms food ingredient lists and nutritional labels into meaningful product development insights.

**[Explore the Live Application](https://behindthebite.streamlit.app/)**

## The Problem

Competitive benchmarking in the food and beverage industry often involves manually reviewing hundreds of product labels, ingredient lists, and nutritional profiles. This process is time-consuming and difficult to scale.

Drawing from my professional experience in food product development, I built Behind the Bite to explore how computational methods can simplify this workflow and support data-driven product decisions.

## The Solution

Behind the Bite enables users to:

- **Discover:** Explore products using ingredient and nutritional filters.
- **Compare:** Identify similar competing products using cosine similarity.
- **Benchmark:** Compare nutritional profiles against relevant competitors.
- **Visualize:** Explore ingredient trends and competitive product positioning.
- **Innovate:** Identify potential opportunities for product differentiation.

## Project at a Glance

| Metric | Protein Shakes | Plant-Based Burgers |
|---|---:|---:|
| Product records | 95 | 50 |
| Ingredient features | 30 | 26 |
| Similarity matrix | 95 × 95 | 50 × 50 |
| Similarity entries | 9,025 | 2,500 |

## Computational Methodology

The platform integrates four foundational computational concepts:

1. **Dictionaries:** Mapping nutrient identifiers and organizing structured product information.
2. **Regular Expressions:** Transforming unstructured ingredient lists into binary features.
3. **Linear Algebra:** Constructing, scaling, and normalizing multidimensional feature matrices.
4. **Vector Search:** Calculating cosine similarity to retrieve and rank comparable products.

## Technical Architecture

USDA FoodData Central API → Data Cleaning → Feature Engineering → Matrix Representation → Cosine Similarity → Interactive Streamlit Application

## Technology Stack

- Python
- Pandas
- NumPy
- Regular Expressions
- Matplotlib
- Altair
- Streamlit
- REST API
- GitHub

## Run Locally

Clone this repository, navigate to the project directory, and execute:

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Data Source and Limitations

Product data was obtained from [USDA FoodData Central](https://fdc.nal.usda.gov/).

The datasets represent limited samples rather than the entire food and beverage market. Similarity scores reflect selected nutritional and ingredient features, not consumer preferences or commercial performance. Identified innovation opportunities should be treated as hypotheses requiring further validation.

## About the Developer

**Shayanti Minj**

Master of Information Management and Systems (MIMS)  
UC Berkeley School of Information

My background in food science and product development inspires me to build digital products that simplify complex problems and enable evidence-based decision-making.

Developed as part of **INFO 206B — Fall 2026**, UC Berkeley School of Information.
