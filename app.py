import streamlit as st
import os

st.set_page_config(
    page_title="Ride Sharing Dashboard",
    layout="wide"
)

st.title("🚕 Ride Sharing Dashboard")

st.markdown("""
This dashboard presents insights generated from ride sharing data analysis.

⚠ Raw datasets are not included in this repository due to size and privacy constraints.
""")

st.header("📊 Analysis Visualizations")

charts_dir = "charts"

if os.path.exists(charts_dir):
    chart_files = sorted(os.listdir(charts_dir))

    if len(chart_files) == 0:
        st.warning("No charts found in the charts folder.")
    else:
        cols = st.columns(2)
        for i, chart in enumerate(chart_files):
            with cols[i % 2]:
                st.image(
                    os.path.join(charts_dir, chart),
                    caption=chart,
                    use_container_width=True
                )
else:
    st.error("Charts folder not found.")
