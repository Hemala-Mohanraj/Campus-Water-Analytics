import streamlit as st
import numpy as np
import pandas as pd

st.set_page_config(page_title="Campus Water Dashboard", page_icon="💧", layout="wide")

weekdays = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
purposes = ["Drinking", "Washroom", "Cleaning", "Gardening"]
bright = ["#4C78A8", "#F58518", "#54A24B", "#E45756", "#72B7B2", "#B279A2"]
soft = ["#2A9D8F", "#8AB17D", "#E9C46A", "#F4A261", "#E76F51", "#264653"]

df = pd.read_csv("campus_water_data.csv", parse_dates=["Date"])
df["Normal"] = df.groupby(["Block", "Day_Type"])["Litres"].transform("median")
df["Ratio"] = (df["Litres"] / df["Normal"] * 100).round(0)


def col(name, kind="nominal", **extra):
    return {"field": name, "type": kind, **extra}


def vega(place, table, mark, encoding):
    place.vega_lite_chart(table, {"mark": mark, "encoding": encoding, "width": "container", "height": 300})


def donut(place, table, name, value, scheme):
    vega(place, table, {"type": "arc", "innerRadius": 55}, {
        "theta": col(value, "quantitative"),
        "color": col(name, scale={"scheme": scheme}),
        "tooltip": [col(name), col(value, "quantitative")]
    })


def scatter(place, table, x, y, x_title, y_title, color):
    place.vega_lite_chart(table, {
        "layer": [
            {"mark": {"type": "point", "filled": True, "size": 70, "opacity": 0.8, "color": color}},
            {"mark": {"type": "line", "color": "#264653", "strokeWidth": 3},
             "transform": [{"regression": y, "on": x}]}
        ],
        "encoding": {
            "x": col(x, "quantitative", title=x_title, scale={"zero": False}),
            "y": col(y, "quantitative", title=y_title, scale={"zero": False})
        },
        "width": "container", "height": 300
    })


st.sidebar.title("💧 Water Analytics")
page = st.sidebar.radio("Go to", ["🏠 Overview", "📈 Trends", "🏢 Block Comparison", "🚿 Usage & Sustainability", "🚨 Targets & Leaks", "📋 Data"])
all_blocks = list(df["Block"].unique())
blocks = st.sidebar.multiselect("Select blocks", all_blocks, default=all_blocks)
days = st.sidebar.slider("Last how many days?", 7, 88, 30)

if not blocks:
    st.warning("Please select at least one block.")
    st.stop()

chosen = df[df["Block"].isin(blocks)]
data = chosen[chosen["Date"] > df["Date"].max() - pd.Timedelta(days=days)]
all_daily = chosen.groupby("Date")["Litres"].sum()
daily = data.groupby("Date").agg(Litres=("Litres", "sum"), Gardening=("Gardening", "sum"), Rainfall=("Rainfall_mm", "first"))
by_block = data.groupby("Block")["Litres"].sum()
g = data.groupby("Block")
average = g["Litres"].mean()
target = g["Daily_Target"].first()

st.title("💧 Campus Water Consumption Dashboard")
st.caption("CHRIST University | Central Block, Block 1, Block 2, R&D Block, Boys Hostel, Girls Hostel")
st.divider()

if page == "🏠 Overview":
    last7 = all_daily.tail(7).mean()
    change = (last7 / all_daily.iloc[-14:-7].mean() - 1) * 100
    a, b, c, d, e = st.columns(5)
    a.metric("Total Usage (kL)", f"{data['Litres'].sum() / 1000:,.0f}")
    b.metric("Daily Average (kL)", f"{daily['Litres'].mean() / 1000:,.1f}")
    c.metric("Last 7 Days Avg (kL)", f"{last7 / 1000:,.1f}", f"{change:+.1f}% vs previous 7 days", delta_color="inverse")
    d.metric("Highest Usage Block", by_block.idxmax())
    e.metric("Recycled Water", f"{data['Recycled_Litres'].sum() / data['Litres'].sum() * 100:.1f} %")

    st.subheader("Daily Water Usage")
    trend = pd.DataFrame({"Daily Usage": all_daily, "7-Day Average": all_daily.rolling(7).mean()})
    st.line_chart(trend.tail(days), color=["#4C78A8", "#F58518"])

    left, right = st.columns(2)
    left.subheader("Share of Each Block")
    donut(left, by_block.reset_index(), "Block", "Litres", "set2")
    right.subheader("Usage by Block")
    right.bar_chart(by_block, color="#54A24B")

elif page == "📈 Trends":
    pivot = data.pivot_table(index="Date", columns="Block", values="Litres")
    n = len(pivot.columns)
    st.subheader("Daily Usage of Each Block")
    st.line_chart(pivot, color=bright[:n])
    st.subheader("Contribution of Each Block to the Campus Total")
    st.area_chart(pivot, color=soft[:n])

    left, right = st.columns(2)
    left.subheader("Monthly Usage")
    left.bar_chart(data.groupby(data["Date"].dt.strftime("%Y-%m"))["Litres"].sum(), color="#B279A2")
    right.subheader("Average Usage by Weekday")
    by_day = daily.assign(Weekday=daily.index.day_name()).groupby("Weekday")["Litres"].mean().reset_index()
    vega(right, by_day, {"type": "bar", "color": "#F58518"}, {"x": col("Weekday", "ordinal", sort=weekdays), "y": col("Litres", "quantitative", title="Average Litres")})

    left, right = st.columns(2)
    weather = data[data["Ratio"] < 130].groupby("Date").agg(Usage=("Ratio", "mean"), Temperature=("Max_Temp_C", "first"))
    slope = np.polyfit(weather["Temperature"], weather["Usage"], 1)[0]
    left.subheader("Temperature vs Water Usage")
    scatter(left, weather, "Temperature", "Usage", "Max Temperature (°C)", "Water Usage Compared to Normal (%)", "#F58518")
    left.caption(f"Hotter days use more water: about {slope:.1f}% more for every 1 °C rise.")
    right.subheader("Daily Max Temperature (°C)")
    right.line_chart(data.groupby("Date")["Max_Temp_C"].first(), color="#E45756")

elif page == "🏢 Block Comparison":
    left, right = st.columns(2)
    left.subheader("Average Daily Usage")
    left.bar_chart(average, color="#4C78A8")
    right.subheader("Spread of Daily Usage")
    vega(right, data[["Block", "Litres"]], {"type": "boxplot", "color": "#72B7B2"}, {"x": col("Block"), "y": col("Litres", "quantitative")})

    heat = data.assign(Weekday=data["Date"].dt.day_name(), Index=data["Litres"] / g["Litres"].transform("mean") * 100)
    heat = heat.groupby(["Block", "Weekday"])["Index"].mean().round(0).reset_index()
    left, right = st.columns(2)
    left.subheader("Weekly Pattern of Each Block")
    vega(left, heat, "rect", {
        "x": col("Weekday", "ordinal", sort=weekdays),
        "y": col("Block"),
        "color": col("Index", "quantitative", title="% of average", scale={"scheme": "oranges"})
    })
    right.subheader("Weekday vs Weekend vs Holiday")
    vega(right, data[["Block", "Day_Type", "Litres"]], "bar", {
        "x": col("Block", axis={"labelAngle": 0}),
        "xOffset": col("Day_Type"),
        "y": col("Litres", "quantitative", aggregate="mean", title="Average Litres"),
        "color": col("Day_Type", scale={"range": ["#E45756", "#4C78A8", "#54A24B"]})
    })

elif page == "🚿 Usage & Sustainability":
    left, right = st.columns(2)
    left.subheader("Where Is Water Used?")
    donut(left, data[purposes].sum().rename_axis("Purpose").reset_index(name="Litres"), "Purpose", "Litres", "tableau10")
    right.subheader("Purpose-wise Usage in Each Block")
    right.bar_chart(data.groupby("Block")[purposes].sum(), color=["#4C78A8", "#72B7B2", "#54A24B", "#EECA3B"])

    water = data.groupby("Date")[["Litres", "Recycled_Litres"]].sum().rename(columns={"Recycled_Litres": "Recycled Water"})
    water["Fresh Water"] = water["Litres"] - water["Recycled Water"]
    left, right = st.columns(2)
    left.subheader("Fresh Water vs Recycled Water")
    left.area_chart(water[["Fresh Water", "Recycled Water"]], color=["#4C78A8", "#54A24B"])
    right.subheader("Rainfall vs Gardening Water")
    scatter(right, daily, "Rainfall", "Gardening", "Rainfall (mm)", "Gardening Water (L)", "#B279A2")

    left, right = st.columns(2)
    left.subheader("Recycled Water vs Total Water Used")
    vega(left, data[["Date", "Block", "Litres", "Recycled_Litres"]], {"type": "point", "filled": True, "size": 60, "opacity": 0.8}, {
        "x": col("Litres", "quantitative", title="Total water used per day"),
        "y": col("Recycled_Litres", "quantitative", title="Recycled water per day"),
        "color": col("Block", scale={"scheme": "set2"}),
        "tooltip": [col("Date", "temporal"), col("Block"), col("Litres", "quantitative"), col("Recycled_Litres", "quantitative")]
    })
    right.subheader("Recycled Water Share in Each Block (%)")
    right.bar_chart(data.groupby("Block")["Recycled_Litres"].sum() / data.groupby("Block")["Litres"].sum() * 100, color="#72B7B2")

elif page == "🚨 Targets & Leaks":
    st.subheader("Average Daily Usage vs Daily Target")
    for name in (average / target).sort_values(ascending=False).index:
        ratio = average[name] / target[name]
        icon = "⚠️" if ratio > 1 else "✅"
        st.progress(min(ratio, 1.0), text=f"{icon} {name}: {average[name]:,.0f} L per day ({ratio * 100:.0f}% of {target[name]:,.0f} L target)")

    st.subheader("Daily Usage Compared to Normal (%)")
    vega(st, data[["Date", "Block", "Ratio"]], "rect", {
        "x": col("Date", "temporal", timeUnit="yearmonthdate"),
        "y": col("Block"),
        "color": col("Ratio", "quantitative", title="% of normal", scale={"scheme": "reds"})
    })

    block = st.selectbox("Check one block", blocks)
    left, right = st.columns(2)
    left.subheader(f"{block}: Actual vs Normal")
    left.line_chart(data[data["Block"] == block].set_index("Date")[["Litres", "Normal"]], color=["#4C78A8", "#E45756"])
    right.subheader("Night Usage Share by Block (%)")
    right.bar_chart(g["Night_Litres"].sum() / g["Litres"].sum() * 100, color="#F58518")

    leaks = data[data["Ratio"] > 130].copy()
    st.subheader("Leak Alerts")
    if leaks.empty:
        st.success("No unusual usage found.")
    else:
        leaks["Extra Litres"] = (leaks["Litres"] - leaks["Normal"]).round(0)
        leaks["Night %"] = (leaks["Night_Litres"] / leaks["Litres"] * 100).round(1)
        leaks["Date"] = leaks["Date"].dt.date
        st.error(f"{len(leaks)} day(s) with unusually high usage ({leaks['Extra Litres'].sum() / 1000:,.0f} kL extra water).")
        left, right = st.columns(2)
        left.dataframe(leaks[["Date", "Block", "Litres", "Normal", "Extra Litres", "Night %"]], hide_index=True)
        right.bar_chart(leaks.groupby("Block").size(), color="#E45756")

elif page == "📋 Data":
    st.subheader("Block Summary")
    summary = pd.DataFrame({
        "Avg Daily Usage (L)": average,
        "Daily Target (L)": target,
        "Used vs Target %": average / target * 100,
        "Peak Day (L)": g["Litres"].max(),
        "Night Usage %": g["Night_Litres"].sum() / g["Litres"].sum() * 100,
        "Recycled %": g["Recycled_Litres"].sum() / g["Litres"].sum() * 100,
    }).round(1)
    summary["Status"] = np.where(average <= target, "✅ Within target", "⚠️ Above target")
    st.dataframe(summary)
    with st.expander("View raw data"):
        st.dataframe(data.drop(columns="Normal"), hide_index=True)
    st.download_button("⬇️ Download CSV", data.drop(columns="Normal").to_csv(index=False), "water_data.csv", "text/csv")