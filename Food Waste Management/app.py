import streamlit as st
import sqlite3
import pandas as pd
import plotly.express as px


# -------------------------------
# Database connection
# -------------------------------
@st.cache_resource
def get_connection():
    # Allow cross-thread usage for Streamlit
    return sqlite3.connect('local_food_wastage.db', check_same_thread=False)


# Function to run SQL queries
def run_query(query, params=None):
    conn = get_connection()
    if params:
        return pd.read_sql_query(query, conn, params=params)
    else:
        return pd.read_sql_query(query, conn)


# -------------------------------
# Streamlit UI
# -------------------------------
st.set_page_config(page_title="Local Food Wastage Management System", layout="wide")
st.title("🍲 Local Food Wastage Management System")
st.markdown("Explore analytics, trends, and provider/receiver details with interactive charts and top 10 filtered data tables.")


# Sidebar navigation menu without numeric emojis
menu = st.sidebar.selectbox(
    "📌 Select a Query or Feature",
    (
        "Providers per City",
        "Receivers per City",
        "Provider Type Contributing Most Food",
        "Top Receivers by Claimed Quantity",
        "Total Quantity of Food Available",
        "City with Most Food Listings",
        "Most Common Food Types",
        "Claims per Food Item",
        "Provider with Most Successful Claims",
        "Claims Percentage by Status",
        "Avg Quantity Claimed per Receiver",
        "Most Claimed Meal Type",
        "Total Food Donated by Provider",
        "Expiring Food Listings (3 days)",
        "Daily Number of Claims",
        "Provider Contacts by City (Interactive)"
    )
)


# Queries with Top 10 limits applied where sensible, keys updated without numbers
queries = {
    "Providers per City": (
        """SELECT City, COUNT(*) AS Provider_Count 
           FROM Providers 
           GROUP BY City 
           ORDER BY Provider_Count DESC 
           LIMIT 10;""",
        "bar", "City", "Provider_Count",
        "Top 10 Number of Providers per City", "City", "Count"
    ),
    "Receivers per City": (
        """SELECT City, COUNT(*) AS Receiver_Count 
           FROM Receivers 
           GROUP BY City 
           ORDER BY Receiver_Count DESC 
           LIMIT 10;""",
        "bar", "City", "Receiver_Count",
        "Top 10 Number of Receivers per City", "City", "Count"
    ),
    "Provider Type Contributing Most Food": (
        """SELECT Provider_Type, SUM(Quantity) AS Total_Quantity 
           FROM Food_Listings 
           GROUP BY Provider_Type 
           ORDER BY Total_Quantity DESC 
           LIMIT 10;""",
        "bar", "Provider_Type", "Total_Quantity",
        "Top 3 Food Quantity by Provider Type", "Provider Type", "Quantity"
    ),
    "Top Receivers by Claimed Quantity": (
        """SELECT r.Name, SUM(f.Quantity) AS Total_Claimed
           FROM Claims c
           JOIN Receivers r ON c.Receiver_ID = r.Receiver_ID
           JOIN Food_Listings f ON c.Food_ID = f.Food_ID
           GROUP BY r.Name
           ORDER BY Total_Claimed DESC
           LIMIT 10;""",
        "bar", "Name", "Total_Claimed",
        "Top 10 Receivers by Claimed Quantity", "Receiver", "Quantity"
    ),
    "Total Quantity of Food Available": (
        "SELECT SUM(Quantity) AS Total_Food_Available FROM Food_Listings;",
        None, None, None,
        "Total Quantity of Food Available", None, None
    ),
    "City with Most Food Listings": (
        """SELECT Location, COUNT(*) AS Listings_Count
           FROM Food_Listings 
           GROUP BY Location
           ORDER BY Listings_Count DESC 
           LIMIT 10;""",
        "bar", "Location", "Listings_Count",
        "Top 10 Cities with Most Food Listings", "City", "Listings Count"
    ),
    "Most Common Food Types": (
        """SELECT Food_Type, COUNT(*) AS Count
           FROM Food_Listings 
           GROUP BY Food_Type 
           ORDER BY Count DESC
           LIMIT 10;""",
        "bar", "Food_Type", "Count",
        "Most Common Food Types", "Food Type", "Count"
    ),
    "Claims per Food Item": (
        """SELECT f.Food_Name, COUNT(c.Claim_ID) AS Claims_Count
           FROM Claims c
           JOIN Food_Listings f ON c.Food_ID = f.Food_ID
           GROUP BY f.Food_Name 
           ORDER BY Claims_Count DESC
           LIMIT 10;""",
        "bar", "Food_Name", "Claims_Count",
        "Top 10 Claims per Food Item", "Food", "Claim Count"
    ),
    "Provider with Most Successful Claims": (
        """SELECT p.Name, COUNT(c.Claim_ID) AS Completed_Claims
           FROM Claims c
           JOIN Food_Listings f ON c.Food_ID = f.Food_ID
           JOIN Providers p ON f.Provider_ID = p.Provider_ID
           WHERE c.Status = 'Completed'
           GROUP BY p.Name
           ORDER BY Completed_Claims DESC
           LIMIT 10;""",
        "bar", "Name", "Completed_Claims",
        "Top 10 Providers with Completed Claims", "Provider", "Completed Claims"
    ),
    "Claims Percentage by Status": (
        """SELECT Status, ROUND((COUNT(*) * 100.0) / (SELECT COUNT(*) FROM Claims), 2) AS Percentage
           FROM Claims 
           GROUP BY Status;""",
        "pie", "Status", "Percentage",
        "Claims Percentage by Status", None, None
    ),
    "Avg Quantity Claimed per Receiver": (
        """SELECT r.Name, ROUND(AVG(f.Quantity), 2) AS Avg_Quantity_Claimed
           FROM Claims c
           JOIN Receivers r ON c.Receiver_ID = r.Receiver_ID
           JOIN Food_Listings f ON c.Food_ID = f.Food_ID
           GROUP BY r.Name
           ORDER BY Avg_Quantity_Claimed DESC
           LIMIT 10;""",
        "bar", "Name", "Avg_Quantity_Claimed",
        "Top 10 Average Quantity Claimed per Receiver", "Receiver", "Avg Quantity"
    ),
    "Most Claimed Meal Type": (
        """SELECT f.Meal_Type, COUNT(*) AS Claims_Count
           FROM Claims c
           JOIN Food_Listings f ON c.Food_ID = f.Food_ID
           GROUP BY f.Meal_Type
           ORDER BY Claims_Count DESC
           LIMIT 10;""",
        "bar", "Meal_Type", "Claims_Count",
        "Most Claimed Meal Types", "Meal Type", "Claim Count"
    ),
    "Total Food Donated by Provider": (
        """SELECT p.Name, SUM(f.Quantity) AS Total_Donated
           FROM Food_Listings f
           JOIN Providers p ON f.Provider_ID = p.Provider_ID
           GROUP BY p.Name
           ORDER BY Total_Donated DESC
           LIMIT 10;""",
        "bar", "Name", "Total_Donated",
        "Top 10 Total Food Donated by Provider", "Provider", "Quantity"
    ),
    "Expiring Food Listings (3 days)": (
        """SELECT Food_Name, Quantity, Expiry_Date
           FROM Food_Listings
           WHERE julianday(Expiry_Date) - julianday('now') <= 3
           ORDER BY Expiry_Date
           LIMIT 10;""",
        None, None, None,
        "Food Listings Expiring in Next 3 Days (Top 10)", None, None
    ),
    "Daily Number of Claims": (
        """SELECT DATE(Timestamp) AS Claim_Date, COUNT(*) AS Total_Claims
           FROM Claims
           GROUP BY DATE(Timestamp)
           ORDER BY Claim_Date DESC
           LIMIT 10;""",
        "line", "Claim_Date", "Total_Claims",
        "Daily Number of Claims (Latest 10 days)", "Date", "Count"
    )
}


# Function to plot charts using Plotly
def plot_chart(df, chart_type, x_col, y_col, title):
    if chart_type == "bar":
        fig = px.bar(df, x=x_col, y=y_col, title=title)
        st.plotly_chart(fig, use_container_width=True)
    elif chart_type == "pie":
        fig = px.pie(df, names=x_col, values=y_col, title=title)
        st.plotly_chart(fig, use_container_width=True)
    elif chart_type == "line":
        fig = px.line(df, x=x_col, y=y_col, title=title)
        st.plotly_chart(fig, use_container_width=True)


# Run the selected query and show result + chart if applicable
if menu in queries:
    st.subheader(menu)
    query, chart_type, x_col, y_col, title, xlabel, ylabel = queries[menu]
    df = run_query(query)
    st.dataframe(df)
    if chart_type:
        plot_chart(df, chart_type, x_col, y_col, title)


# Interactive provider contacts by city
elif menu == "Provider Contacts by City (Interactive)":
    st.subheader("Provider Contacts by City")
    city_list = run_query("SELECT DISTINCT City FROM Providers ORDER BY City;")['City'].tolist()
    selected_city = st.selectbox("Select a City", city_list)
    if selected_city:
        df_contacts = run_query(
            "SELECT Name, Contact, Address FROM Providers WHERE City = ? ORDER BY Name;",
            params=(selected_city,)
        )
        if not df_contacts.empty:
            st.dataframe(df_contacts)
        else:
            st.info("No providers found for this city.")


# Animated footer
st.markdown(
    """
    <style>
    footer {visibility: hidden;}
    .footer {
        position: fixed;
        left: 0;
        bottom: 0;
        width: 100%;
        background-color: transparent;
        color: grey;
        text-align: center;
        padding: 10px;
        font-size: 14px;
        font-family: Arial, sans-serif;
        user-select: none;
        z-index: 9999;
    }
    .heart {
        color: red;
        display: inline-block;
        animation: pulse 1.5s infinite;
        font-weight: bold;
    }
    @keyframes pulse {
        0% { transform: scale(1); }
        50% { transform: scale(1.3); }
        100% { transform: scale(1); }
    }
    </style>
    <div class="footer">
        Made with <span class="heart">❤️</span> by <strong>Abhinav Viswanathula</strong>
    </div>
    """,
    unsafe_allow_html=True
)

