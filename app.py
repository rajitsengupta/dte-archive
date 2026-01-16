import streamlit as st
import pandas as pd

# --- PAGE CONFIGURATION ---
st.set_page_config(page_title="DTE Archive", layout="wide")

# --- LOAD DATA ---
@st.cache_data
def load_data():
    # Load the CSV
    df = pd.read_csv("data.csv")
    
    # --- DATA CLEANING ---
    # Convert 'Year' to numeric, handling errors, and fill NaNs with 0
    df['Year'] = pd.to_numeric(df['Year'], errors='coerce').fillna(0).astype(int)
    
    # Fill missing text fields so the search doesn't break
    df['Category'] = df['Category'].fillna('Uncategorized')
    df['Headline'] = df['Headline'].fillna('No Headline')
    df['Strap'] = df['Strap'].fillna('') 
    
    return df

try:
    df = load_data()
except FileNotFoundError:
    st.error("⚠️ Could not find 'data.csv'. Please make sure the file is in the same folder.")
    st.stop()

# --- SIDEBAR FILTERS ---
st.sidebar.title("🗂️ Archive Filters")

# 1. Year Filter
all_years = sorted(df[df['Year'] > 0]['Year'].unique(), reverse=True)
selected_years = st.sidebar.multiselect("Select Year(s)", all_years)

# 2. Category Filter
all_categories = sorted(df['Category'].unique())
selected_categories = st.sidebar.multiselect("Select Category", all_categories)

# --- MAIN PAGE ---
st.title("🌍 Down To Earth: Article Archive")
st.markdown(f"**Total Articles Indexed:** {len(df)}")

# Search Bar
search_query = st.text_input("🔍 Search keywords (Headline or Strap)...", placeholder="Type 'Climate Change' or 'Agriculture'...")

# --- FILTERING LOGIC ---
filtered_df = df.copy()

# Filter by Year
if selected_years:
    filtered_df = filtered_df[filtered_df['Year'].isin(selected_years)]

# Filter by Category
if selected_categories:
    filtered_df = filtered_df[filtered_df['Category'].isin(selected_categories)]

# Filter by Search Text (Case insensitive)
if search_query:
    filtered_df = filtered_df[
        filtered_df['Headline'].str.contains(search_query, case=False) | 
        filtered_df['Strap'].str.contains(search_query, case=False)
    ]
    
# --- DISPLAY RESULTS ---
st.divider()

if len(filtered_df) == 0:
    st.warning("No articles found matching your criteria.")
else:
    # --- NEW LOGIC START: Group duplicates ---
    # We group by the columns that make an article unique (Year, Headline, Strap, File Name)
    # Then we combine the 'Category' column into a single string separated by " | "
    display_df = filtered_df.groupby(
        ['Year', 'Headline', 'Strap', 'File Name']
    )['Category'].apply(lambda x: ' | '.join(sorted(set(x)))).reset_index()
    # --- NEW LOGIC END ---

    st.success(f"Showing {len(display_df)} unique articles")
    
    # Display the new grouped dataframe
    st.dataframe(
        display_df[['Year', 'Category', 'Headline', 'Strap', 'File Name']],
        use_container_width=True,
        hide_index=True,
        height=600
    )