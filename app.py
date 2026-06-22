import streamlit as st
import pandas as pd
import mysql.connector
import plotly.express as px
import plotly.graph_objects as go

conn = mysql.connector.connect(
    host="localhost",
    port=3306,
    user="root",
    password="Sage@3108",
    database="food_waistage_management",
    auth_plugin="mysql_native_password"
)
def run_query(query):
    cursor = conn.cursor()
    cursor.execute(query)

    data = cursor.fetchall()
    columns = [i[0] for i in cursor.description]

    return pd.DataFrame(data, columns=columns)









st.set_page_config(
    page_title="Food Wastage Management",
    page_icon="🍲",
    layout="wide"
)

st.markdown("""
<style>
.main {
    background-color: #F5F7FA;
}
div[data-testid="metric-container"] {
    background-color: #FFFFFF;
    border-radius: 10px;
    padding: 15px;
    box-shadow: 2px 2px 10px rgba(0,0,0,0.1);
}
h1 {
    color: #2E8B57;
}
</style>
""", unsafe_allow_html=True)



st.markdown("""
<style>
[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #1B4332 0%,
        #2D6A4F 50%,
        #40916C 100%
    );
}

[data-testid="stSidebar"] * {
    color: white;
}

div[data-testid="metric-container"] {
    background-color: rgba(255,255,255,0.15);
    border-radius: 10px;
    padding: 10px;
}

.stRadio > div {
    background-color: rgba(255,255,255,0.08);
    padding: 10px;
    border-radius: 10px;
}
</style>
""", unsafe_allow_html=True)



st.sidebar.markdown("""
<div style='text-align:center'>
    <h1 style='color:white;'>🍲 Food Rescue</h1>
    <h4 style='color:#D8F3DC;'>Management Dashboard</h4>
</div>
""", unsafe_allow_html=True)

st.sidebar.markdown("---")

st.sidebar.subheader("📊 Dashboard Navigation")

option = st.sidebar.radio(
    "",
    [
        "🏠 Dashboard Overview",
        "🏢 Providers by City",
        "🙋 Receivers by City",
        "🍱 Provider Contribution",
        "⭐ Most Active Receivers",
        "🥘 Total Food Available",
        "🏙️ City With Highest Listings",
        "🍔 Most Common Food Types",
        "📋 Claims Per Food Item",
        "✅ Successful Claims By Provider",
        "📈 Claim Status %",
        "📦 Average Quantity Claimed",
        "🍳 Most Claimed Meal Type",
        "🤝 Food Donated By Provider",
        "🎯 Claim Success Rate"
    ]
)

st.sidebar.markdown("---")

st.sidebar.subheader("📌 Quick Stats")

providers = run_query("SELECT COUNT(*) total FROM providers")
receivers = run_query("SELECT COUNT(*) total FROM receivers")
food = run_query("SELECT SUM(quantity) total FROM food_listings")

st.sidebar.metric("Providers", providers.iloc[0,0])
st.sidebar.metric("Receivers", receivers.iloc[0,0])
food_value = food.iloc[0, 0]

if food_value is None:
    food_value = 0

st.sidebar.metric("Food Available", f"{int(food_value):,}")
st.sidebar.markdown("---")

st.sidebar.info(
    """
    **Project:** Local Food Wastage Management System
    
    **Tools Used:**
    - Python
    - MySQL
    - Streamlit
    - Plotly
    
    **Created By:** Jay Behare
    """
)

st.sidebar.markdown("---")

st.sidebar.success("♻️ Reduce Waste • Feed People")



st.title("🍲 Local Food Wastage Management System")

st.markdown("""
### Helping Reduce Food Waste & Feed Communities

Analyze food donations, providers, receivers and claims in one place.
""")



if option == "🏠 Dashboard Overview":

    st.subheader("📌 Food Rescue Dashboard Overview")

    providers = run_query("SELECT COUNT(*) AS total FROM providers")
    receivers = run_query("SELECT COUNT(*) AS total FROM receivers")
    listings = run_query("SELECT COUNT(*) AS total FROM food_listings")
    claims = run_query("SELECT COUNT(*) AS total FROM claims")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("🏢 Total Providers", providers.iloc[0, 0])

    with col2:
        st.metric("🙋 Total Receivers", receivers.iloc[0, 0])

    with col3:
        st.metric("🍱 Food Listings", listings.iloc[0, 0])

    with col4:
        st.metric("📋 Total Claims", claims.iloc[0, 0])

    st.markdown("<br>", unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:

        query = """
        SELECT p.City,
               COUNT(*) AS Total_Listings
        FROM food_listings f
        JOIN providers p
        ON f.Provider_ID = p.Provider_ID
        GROUP BY p.City
        ORDER BY Total_Listings DESC
        """

        city_df = run_query(query)

        fig = px.bar(
            city_df,
            x="City",
            y="Total_Listings",
            color="Total_Listings",
            title="🏙️ Food Listings by City",
            color_continuous_scale="Greens"
        )

        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)"
        )

        st.plotly_chart(fig, use_container_width=True)

    with col2:

        query = """
        SELECT Status,
               COUNT(*) AS Total
        FROM claims
        GROUP BY Status
        """

        status_df = run_query(query)

        fig = px.pie(
            status_df,
            names="Status",
            values="Total",
            hole=0.5,
            title="📈 Claim Status Distribution",
            color_discrete_sequence=["#2D6A4F", "#52B788", "#F4A261", "#E76F51"]
        )

        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)"
        )

        st.plotly_chart(fig, use_container_width=True)



# -------------------- 1. PROVIDERS BY CITY -------------------- #
elif option == "🏢 Providers by City":

    st.subheader("🏢 Providers Distribution by City")

    query = """
    SELECT City, COUNT(*) AS Total_Providers
    FROM providers
    GROUP BY City
    ORDER BY Total_Providers DESC
    """
    df = run_query(query)

    col1, col2 = st.columns([1, 2])

    with col1:
        st.dataframe(df, use_container_width=True, hide_index=True)

    with col2:
        fig = px.bar(
            df,
            x="City",
            y="Total_Providers",
            color="Total_Providers",
            text="Total_Providers",
            color_continuous_scale="Greens",
            title="Number of Providers in Each City"
        )
        fig.update_traces(textposition="outside")
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            xaxis_title="City",
            yaxis_title="Providers"
        )
        st.plotly_chart(fig, use_container_width=True)


# -------------------- 2. RECEIVERS BY CITY -------------------- #
elif option == "🙋 Receivers by City":

    st.subheader("🙋 Receivers Distribution by City")

    query = """
    SELECT City, COUNT(*) AS Total_Receivers
    FROM receivers
    GROUP BY City
    ORDER BY Total_Receivers DESC
    """
    df = run_query(query)

    col1, col2 = st.columns([1, 2])

    with col1:
        st.dataframe(df, use_container_width=True, hide_index=True)

    with col2:
        fig = px.bar(
            df,
            x="City",
            y="Total_Receivers",
            color="Total_Receivers",
            text="Total_Receivers",
            color_continuous_scale="YlGn",
            title="Number of Receivers in Each City"
        )
        fig.update_traces(textposition="outside")
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            xaxis_title="City",
            yaxis_title="Receivers"
        )
        st.plotly_chart(fig, use_container_width=True)


# -------------------- 3. PROVIDER CONTRIBUTION -------------------- #
elif option == "🍱 Provider Contribution":

    st.subheader("🍱 Food Contribution by Provider Type")

    query = """
    SELECT p.Type, SUM(f.Quantity) AS Total_Quantity
    FROM providers p
    JOIN food_listings f
        ON p.Provider_ID = f.Provider_ID
    GROUP BY p.Type
    ORDER BY Total_Quantity DESC
    """
    df = run_query(query)

    col1, col2 = st.columns(2)

    with col1:
        fig = px.pie(
            df,
            names="Type",
            values="Total_Quantity",
            hole=0.45,
            title="Contribution Share by Provider Type",
            color_discrete_sequence=["#1B4332", "#2D6A4F", "#52B788", "#95D5B2", "#F4A261"]
        )
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig = px.bar(
            df,
            x="Type",
            y="Total_Quantity",
            color="Total_Quantity",
            text="Total_Quantity",
            color_continuous_scale="Greens",
            title="Total Food Quantity by Provider Type"
        )
        fig.update_traces(textposition="outside")
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)"
        )
        st.plotly_chart(fig, use_container_width=True)

    st.dataframe(df, use_container_width=True, hide_index=True)



# -------------------- 5. MOST ACTIVE RECEIVERS -------------------- #
elif option == "⭐ Most Active Receivers":

    st.subheader("⭐ Top 10 Most Active Receivers")

    query = """
    SELECT r.Name, r.City, COUNT(c.Claim_ID) AS Total_Claims
    FROM receivers r
    JOIN claims c
        ON r.Receiver_ID = c.Receiver_ID
    GROUP BY r.Receiver_ID, r.Name, r.City
    ORDER BY Total_Claims DESC
    LIMIT 10
    """
    df = run_query(query)

    fig = px.bar(
        df,
        x="Total_Claims",
        y="Name",
        color="City",
        text="Total_Claims",
        orientation="h",
        title="Top Receivers Based on Number of Claims"
    )
    fig.update_traces(textposition="outside")
    fig.update_layout(
        yaxis={"categoryorder": "total ascending"},
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)"
    )
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(df, use_container_width=True, hide_index=True)


# -------------------- 6. TOTAL FOOD AVAILABLE -------------------- #
elif option == "🥘 Total Food Available":

    st.subheader("🥘 Total Food Availability")

    total_df = run_query("""
        SELECT COALESCE(SUM(Quantity), 0) AS Total_Food_Available
        FROM food_listings
    """)

    type_df = run_query("""
        SELECT Food_Type, SUM(Quantity) AS Total_Quantity
        FROM food_listings
        GROUP BY Food_Type
        ORDER BY Total_Quantity DESC
    """)

    col1, col2 = st.columns([1, 2])

    with col1:
        st.metric(
            "🍲 Total Food Available",
            f"{int(total_df.iloc[0, 0]):,} Units"
        )

        st.info("This represents the total quantity currently listed by food providers.")

    with col2:
        fig = px.bar(
            type_df,
            x="Food_Type",
            y="Total_Quantity",
            color="Total_Quantity",
            text="Total_Quantity",
            color_continuous_scale="Greens",
            title="Available Food Quantity by Food Type"
        )
        fig.update_traces(textposition="outside")
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)"
        )
        st.plotly_chart(fig, use_container_width=True)

    st.dataframe(type_df, use_container_width=True, hide_index=True)


# -------------------- 7. CITY WITH HIGHEST LISTINGS -------------------- #
elif option == "🏙️ City With Highest Listings":

    st.subheader("🏙️ Food Listings by City")

    query = """
    SELECT p.City, COUNT(f.Food_ID) AS Total_Listings
    FROM food_listings f
    JOIN providers p
        ON f.Provider_ID = p.Provider_ID
    GROUP BY p.City
    ORDER BY Total_Listings DESC
    """
    df = run_query(query)

    top_city = df.iloc[0]["City"]
    top_count = df.iloc[0]["Total_Listings"]

    col1, col2 = st.columns([1, 2])

    with col1:
        st.metric("🏆 City With Highest Listings", top_city, f"{top_count} Listings")
        st.dataframe(df, use_container_width=True, hide_index=True)

    with col2:
        fig = px.bar(
            df,
            x="City",
            y="Total_Listings",
            color="Total_Listings",
            text="Total_Listings",
            color_continuous_scale="YlGn",
            title="Food Listings Distribution Across Cities"
        )
        fig.update_traces(textposition="outside")
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)"
        )
        st.plotly_chart(fig, use_container_width=True)


# -------------------- 8. MOST COMMON FOOD TYPES -------------------- #
elif option == "🍔 Most Common Food Types":

    st.subheader("🍔 Most Common Food Types")

    query = """
    SELECT Food_Type, COUNT(*) AS Total_Listings, SUM(Quantity) AS Total_Quantity
    FROM food_listings
    GROUP BY Food_Type
    ORDER BY Total_Listings DESC
    """
    df = run_query(query)

    col1, col2 = st.columns(2)

    with col1:
        fig = px.pie(
            df,
            names="Food_Type",
            values="Total_Listings",
            hole=0.45,
            title="Food Type Distribution by Listings"
        )
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig = px.bar(
            df,
            x="Food_Type",
            y="Total_Quantity",
            color="Total_Quantity",
            text="Total_Quantity",
            color_continuous_scale="Greens",
            title="Food Quantity Available by Type"
        )
        fig.update_traces(textposition="outside")
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)"
        )
        st.plotly_chart(fig, use_container_width=True)

    st.dataframe(df, use_container_width=True, hide_index=True)


# -------------------- 9. CLAIMS PER FOOD ITEM -------------------- #
elif option == "📋 Claims Per Food Item":

    st.subheader("📋 Top 10 Most Claimed Food Items")

    query = """
    SELECT f.Food_Name, COUNT(c.Claim_ID) AS Total_Claims
    FROM food_listings f
    LEFT JOIN claims c
        ON f.Food_ID = c.Food_ID
    GROUP BY f.Food_ID, f.Food_Name
    ORDER BY Total_Claims DESC
    LIMIT 10
    """
    df = run_query(query)

    fig = px.bar(
        df,
        x="Total_Claims",
        y="Food_Name",
        orientation="h",
        color="Total_Claims",
        text="Total_Claims",
        color_continuous_scale="Greens",
        title="Most Claimed Food Items"
    )
    fig.update_traces(textposition="outside")
    fig.update_layout(
        yaxis={"categoryorder": "total ascending"},
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)"
    )
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(df, use_container_width=True, hide_index=True)


# -------------------- 10. SUCCESSFUL CLAIMS BY PROVIDER -------------------- #
elif option == "✅ Successful Claims By Provider":

    st.subheader("✅ Successful Claims by Provider")

    query = """
    SELECT p.Name, COUNT(c.Claim_ID) AS Successful_Claims
    FROM claims c
    JOIN food_listings f
        ON c.Food_ID = f.Food_ID
    JOIN providers p
        ON f.Provider_ID = p.Provider_ID
    WHERE LOWER(c.Status) IN ('completed', 'successful', 'approved')
    GROUP BY p.Provider_ID, p.Name
    ORDER BY Successful_Claims DESC
    LIMIT 10
    """
    df = run_query(query)

    fig = px.bar(
        df,
        x="Name",
        y="Successful_Claims",
        color="Successful_Claims",
        text="Successful_Claims",
        color_continuous_scale="Greens",
        title="Top Providers With Successful Claims"
    )
    fig.update_traces(textposition="outside")
    fig.update_layout(
        xaxis_tickangle=-35,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)"
    )
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(df, use_container_width=True, hide_index=True)


# -------------------- 11. CLAIM STATUS % -------------------- #
elif option == "📈 Claim Status %":

    st.subheader("📈 Claim Status Percentage")

    query = """
    SELECT Status, COUNT(*) AS Total_Claims
    FROM claims
    GROUP BY Status
    ORDER BY Total_Claims DESC
    """
    df = run_query(query)

    df["Percentage"] = (df["Total_Claims"] / df["Total_Claims"].sum() * 100).round(2)

    col1, col2 = st.columns(2)

    with col1:
        fig = px.pie(
            df,
            names="Status",
            values="Total_Claims",
            hole=0.5,
            title="Claim Status Distribution",
            color_discrete_sequence=["#2D6A4F", "#52B788", "#F4A261", "#E76F51"]
        )
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig = px.bar(
            df,
            x="Status",
            y="Percentage",
            color="Percentage",
            text="Percentage",
            color_continuous_scale="YlGn",
            title="Claim Status Percentage"
        )
        fig.update_traces(texttemplate="%{text:.2f}%", textposition="outside")
        fig.update_layout(
            yaxis_title="Percentage (%)",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)"
        )
        st.plotly_chart(fig, use_container_width=True)

    st.dataframe(df, use_container_width=True, hide_index=True)


# -------------------- 12. AVERAGE QUANTITY CLAIMED -------------------- #
elif option == "📦 Average Quantity Claimed":

    st.subheader("📦 Average Quantity Claimed")

    # Assumes each claim refers to one food listing.
    query = """
    SELECT ROUND(AVG(f.Quantity), 2) AS Average_Quantity_Claimed
    FROM claims c
    JOIN food_listings f
        ON c.Food_ID = f.Food_ID
    """
    avg_df = run_query(query)

    meal_df = run_query("""
        SELECT f.Meal_Type, ROUND(AVG(f.Quantity), 2) AS Average_Quantity
        FROM claims c
        JOIN food_listings f
            ON c.Food_ID = f.Food_ID
        GROUP BY f.Meal_Type
        ORDER BY Average_Quantity DESC
    """)

    col1, col2 = st.columns([1, 2])

    with col1:
        average_qty = avg_df.iloc[0, 0]
        st.metric("Average Quantity Per Claim", f"{average_qty} Units")
        st.info("Average quantity is calculated using food listings that received claims.")

    with col2:
        fig = px.bar(
            meal_df,
            x="Meal_Type",
            y="Average_Quantity",
            color="Average_Quantity",
            text="Average_Quantity",
            color_continuous_scale="Greens",
            title="Average Claimed Quantity by Meal Type"
        )
        fig.update_traces(textposition="outside")
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)"
        )
        st.plotly_chart(fig, use_container_width=True)

    st.dataframe(meal_df, use_container_width=True, hide_index=True)


# -------------------- 13. MOST CLAIMED MEAL TYPE -------------------- #
elif option == "🍳 Most Claimed Meal Type":

    st.subheader("🍳 Most Claimed Meal Type")

    query = """
    SELECT f.Meal_Type, COUNT(c.Claim_ID) AS Total_Claims
    FROM claims c
    JOIN food_listings f
        ON c.Food_ID = f.Food_ID
    GROUP BY f.Meal_Type
    ORDER BY Total_Claims DESC
    """
    df = run_query(query)

    top_meal = df.iloc[0]["Meal_Type"]
    top_claims = df.iloc[0]["Total_Claims"]

    col1, col2 = st.columns([1, 2])

    with col1:
        st.metric("🏆 Most Claimed Meal Type", top_meal, f"{top_claims} Claims")
        st.dataframe(df, use_container_width=True, hide_index=True)

    with col2:
        fig = px.bar(
            df,
            x="Meal_Type",
            y="Total_Claims",
            color="Total_Claims",
            text="Total_Claims",
            color_continuous_scale="Greens",
            title="Claims by Meal Type"
        )
        fig.update_traces(textposition="outside")
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)"
        )
        st.plotly_chart(fig, use_container_width=True)


# -------------------- 14. FOOD DONATED BY PROVIDER -------------------- #
elif option == "🤝 Food Donated By Provider":

    st.subheader("🤝 Top 10 Food Donors")

    query = """
    SELECT p.Name, p.Type, SUM(f.Quantity) AS Total_Donated
    FROM providers p
    JOIN food_listings f
        ON p.Provider_ID = f.Provider_ID
    GROUP BY p.Provider_ID, p.Name, p.Type
    ORDER BY Total_Donated DESC
    LIMIT 10
    """
    df = run_query(query)

    fig = px.bar(
        df,
        x="Total_Donated",
        y="Name",
        color="Type",
        text="Total_Donated",
        orientation="h",
        title="Top Providers by Total Food Donated"
    )
    fig.update_traces(textposition="outside")
    fig.update_layout(
        yaxis={"categoryorder": "total ascending"},
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)"
    )
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(df, use_container_width=True, hide_index=True)


# -------------------- 15. CLAIM SUCCESS RATE -------------------- #
elif option == "🎯 Claim Success Rate":

    st.subheader("🎯 Claim Success Rate")

    query = """
    SELECT
        COUNT(*) AS Total_Claims,
        SUM(
            CASE
                WHEN LOWER(Status) IN ('completed', 'successful', 'approved')
                THEN 1
                ELSE 0
            END
        ) AS Successful_Claims
    FROM claims
    """
    df = run_query(query)

    total_claims = int(df.iloc[0]["Total_Claims"])
    successful_claims = int(df.iloc[0]["Successful_Claims"])

    success_rate = round((successful_claims / total_claims) * 100, 2) if total_claims > 0 else 0
    unsuccessful_claims = total_claims - successful_claims

    col1, col2 = st.columns([1, 2])

    with col1:
        st.metric("Claim Success Rate", f"{success_rate}%")
        st.metric("Successful Claims", successful_claims)
        st.metric("Unsuccessful / Pending Claims", unsuccessful_claims)

    with col2:
        chart_df = pd.DataFrame({
            "Status": ["Successful", "Unsuccessful / Pending"],
            "Claims": [successful_claims, unsuccessful_claims]
        })

        fig = px.pie(
            chart_df,
            names="Status",
            values="Claims",
            hole=0.6,
            title="Claim Success Rate",
            color="Status",
            color_discrete_map={
                "Successful": "#2D6A4F",
                "Unsuccessful / Pending": "#F4A261"
            }
        )

        fig.add_annotation(
            text=f"{success_rate}%",
            x=0.5,
            y=0.5,
            font_size=28,
            showarrow=False
        )

        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig, use_container_width=True)


