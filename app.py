import streamlit as st
import pandas as pd

# Load data
all_df = pd.read_csv("data/gpi_all_years.csv")

# Calculate GPI
all_df["GPI"] = (all_df["sec_girls"] / all_df["sec_boys"]).round(4)

# Dashboard title
st.title("Gender Parity Index Dashboard")
year = st.selectbox("Select Academic Year", sorted(all_df["year"].unique(), reverse=True))
df = all_df[all_df["year"] == year].copy()

# State selector
state = st.selectbox("Select State", df["state"])
data = df[df["state"] == state].iloc[0]

tab1, tab2, tab3, tab4, tab5 = st.tabs(["📌 Overview", "📈 Trend", "🔍 Compare", "🏆 Rankings", "🗂️ Data"])
with tab1:

    # Display metrics
    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Boys", int(data["sec_boys"]))
    col2.metric("Girls", int(data["sec_girls"]))
    col3.metric("Total Students", int(data["sec_boys"] + data["sec_girls"]))
    col4.metric("GPI", data["GPI"])

    if data["GPI"] > 1:
        st.success("Girls' enrolment is higher than boys' enrolment.")
    elif data["GPI"] < 1:
        st.info("Boys' enrolment is higher than girls' enrolment.")
    else:  
        st.success("Girls' and boys' enrolment are equal.")

    # Bar chart
    st.subheader("Boys vs Girls Enrolment")

    chart = pd.DataFrame({
        "Gender": ["Boys", "Girls"],
        "Students": [data["sec_boys"], data["sec_girls"]]
    })

    st.bar_chart(chart, x="Gender", y="Students", color="Gender")

# Display data
with tab5:
    st.subheader(f"State Data: {year}")
    st.dataframe(df.drop(columns=["year", "gpi_secondary"]).reset_index(drop=True))

with tab4:
    st.subheader("States with the Widest Gender Gap")
    states = df[df["state"] != "India"].copy()
    states["gap"] = (states["GPI"] - 1).abs().round(4)
    ranked = states.sort_values("gap", ascending=False)
    st.dataframe(ranked[["state", "GPI", "gap"]].head(10), hide_index=True)

with tab2:
    st.subheader(f"GPI Trend: {state}")
    trend = all_df[all_df["state"] == state].sort_values("year")
    st.line_chart(trend.set_index("year")["GPI"])

with tab3:
    st.subheader("Compare States")
    picked = st.multiselect("Choose states to compare", sorted(all_df["state"].unique()), default=["India"])
    compare = all_df[all_df["state"].isin(picked)]
    st.line_chart(compare.pivot(index="year", columns="state", values="GPI"))

with tab4:
    st.subheader("Change in Gender Gap: 2022-23 to 2025-26")
    wide = all_df[all_df["state"] != "India"].pivot(index="state", columns="year", values="GPI")
    change = wide[["2022-23", "2025-26"]].copy()
    change["improvement"] = ((change["2022-23"] - 1).abs() - (change["2025-26"] - 1).abs()).round(4)
    st.write("Most Improved")
    st.dataframe(change[change["improvement"] > 0].sort_values("improvement", ascending=False).head(5))
    st.write("Most Declined")
    st.dataframe(change[change["improvement"] < 0].sort_values("improvement").head(5))