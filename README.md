# Campus Water Consumption Analytics Dashboard

## Project Overview

The Campus Water Consumption Analytics Dashboard is a data-driven application developed using Python and Streamlit to monitor and analyse water consumption across different blocks of CHRIST University.

The dashboard provides insights into daily water usage, consumption patterns, block-wise comparisons, sustainability and unusual water usage. It helps identify areas of high consumption and encourages efficient water management.

## Objectives

- Monitor water consumption across different campus blocks.
- Analyse daily, weekly and monthly water usage patterns.
- Compare water consumption between different blocks.
- Understand water usage across different purposes.
- Monitor recycled water usage and sustainability.
- Identify unusual consumption patterns and potential water leakages.

## Features

- **Overview Dashboard:** Displays total water usage, daily averages and recycled water statistics.
- **Consumption Trends:** Visualises daily, monthly and weekday-wise water consumption.
- **Block Comparison:** Compares water usage across different campus buildings.
- **Usage and Sustainability:** Analyses purpose-wise consumption, rainfall and recycled water usage.
- **Targets and Leak Alerts:** Monitors daily water targets and highlights unusual consumption.
- **Data Management:** Displays block summaries, raw data and provides CSV downloads.

## Campus Locations Covered

The dashboard analyses water consumption across the following locations:

- Central Block
- Block 1
- Block 2
- R&D Block
- Boys Hostel
- Girls Hostel

## Technologies Used

- Python
- Streamlit
- Pandas
- NumPy
- Vega-Lite Charts

## Project Structure

```text
Campus-Water-Analytics/
│
├── app.py
├── campus_water_data.csv
└── README.md
```

## Installation and Execution

1. Clone or download this repository.
2. Open the project folder in VS Code.
3. Install the required Python libraries:

```bash
pip install streamlit pandas numpy
```

4. Run the application:

```bash
streamlit run app.py
```

5. Open the local URL displayed in the terminal to access the dashboard.

## Dataset

The application uses `campus_water_data.csv` as its input dataset. It contains water consumption records, campus block details, usage purposes, daily targets, rainfall and recycled water information.

## Expected Outcome

The dashboard provides a clear understanding of campus water consumption through interactive visualisations and analytical summaries. It supports better monitoring, helps identify unusual usage patterns and promotes responsible water management.

## Conclusion

The Campus Water Consumption Analytics Dashboard demonstrates how data analytics and interactive visualisation can be used to monitor resource consumption in a university environment. It provides useful insights that can support informed decisions and encourage sustainable water management practices.

---

**Developed as an academic project for CHRIST University.**
