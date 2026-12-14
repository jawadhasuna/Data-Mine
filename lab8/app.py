# ---------------------------------------------------------------
# Patient Data Explorer - Streamlit app
#
# HOW STREAMLIT WORKS (important for viva):
#   Streamlit runs this file top-to-bottom like a normal script.
#   Every time the user touches a widget (upload, dropdown, etc.)
#   the WHOLE script reruns with the new widget values.
#   Each widget function (st.selectbox, st.file_uploader ...) draws
#   a control on the page AND returns the value the user picked.
# ---------------------------------------------------------------

import pandas as pd              # for reading the CSV into a table (DataFrame)
import plotly.express as px      # for making interactive charts
import streamlit as st           # for building the web interface

# ---------- 1. Page setup ----------
# Sets the browser tab title and makes the page use the full width.
st.set_page_config(page_title="Patient Data Explorer", layout="wide")
st.title("Patient Data Explorer")                               # big heading
st.write("Upload a patient CSV, pick two variables and a plot type.")  # plain text

# ---------- 2. Upload button ----------
# Draws a drag-and-drop box. Only .csv files are accepted.
# Returns None until the user actually uploads something.
uploaded = st.file_uploader("Upload CSV file", type=["csv"])

if uploaded is None:
    # Nothing uploaded yet -> show a hint and stop the script here.
    st.info("Upload a CSV to get started (e.g. patients.csv).")
    st.stop()

# A file was uploaded -> read it into a pandas DataFrame called df.
df = pd.read_csv(uploaded)

# ---------- 3. Show a preview of the data ----------
st.subheader("Data preview")
st.dataframe(df.head(10), use_container_width=True)   # first 10 rows as a table
st.caption(f"{df.shape[0]} rows x {df.shape[1]} columns")  # shape = (rows, cols)

# ---------- 4. Find which columns are numeric ----------
# Only numeric columns (age, bmi, glucose ...) make sense on the Y axis.
numeric_cols = df.select_dtypes("number").columns.tolist()
all_cols = df.columns.tolist()          # every column, numeric or text

if len(numeric_cols) < 1:
    # Nothing we can plot -> show an error and stop.
    st.error("No numeric columns found in this file.")
    st.stop()

# ---------- 5. Dropdown menus ----------
st.subheader("Choose variables")

# st.columns(3) splits the page into 3 side-by-side boxes
# so the three dropdowns sit in one row.
c1, c2, c3 = st.columns(3)

with c1:
    # X variable: any column allowed (numeric or category like gender).
    # index=... just chooses which option is selected by default.
    x_var = st.selectbox("X variable", all_cols, index=all_cols.index(numeric_cols[0]))

with c2:
    # Y variable: numeric columns only.
    # Default to the 2nd numeric column so X and Y start different.
    y_default = numeric_cols[1] if len(numeric_cols) > 1 else numeric_cols[0]
    y_var = st.selectbox("Y variable", numeric_cols, index=numeric_cols.index(y_default))

with c3:
    # Plot type dropdown - the string chosen here drives the if/elif below.
    plot_type = st.selectbox(
        "Plot type",
        ["Scatter plot", "Line plot", "Bar plot", "Box plot", "Histogram (X only)"],
    )

# Optional 4th dropdown: colour the points by a category column
# (gender, smoker, diagnosis). "None" means no colouring.
cat_cols = [c for c in all_cols if c not in numeric_cols]   # non-numeric columns
color_by = st.selectbox("Colour by (optional)", ["None"] + cat_cols)
color = None if color_by == "None" else color_by            # Plotly wants None, not "None"

# ---------- 6. Build the chosen plot ----------
st.subheader(f"{plot_type}: {y_var} vs {x_var}")

if plot_type == "Scatter plot":
    # One dot per patient. opacity<1 so overlapping dots are visible.
    fig = px.scatter(df, x=x_var, y=y_var, color=color,
                     hover_data=all_cols[:3], opacity=0.75)

elif plot_type == "Line plot":
    # Sort by X first, otherwise the line zig-zags back and forth.
    d = df.sort_values(x_var)
    fig = px.line(d, x=x_var, y=y_var, color=color, markers=True)

elif plot_type == "Bar plot":
    # 300 individual bars would be unreadable, so we group by X
    # and plot the MEAN of Y for each X value.
    if x_var in numeric_cols:
        d = df.groupby(x_var, as_index=False)[y_var].mean()
        fig = px.bar(d, x=x_var, y=y_var)
    else:
        # If X is a category (e.g. gender) we can also split by colour.
        grp = [x_var] + ([color] if color else [])
        d = df.groupby(grp, as_index=False)[y_var].mean()
        fig = px.bar(d, x=x_var, y=y_var, color=color, barmode="group")
    fig.update_yaxes(title=f"mean {y_var}")

elif plot_type == "Box plot":
    # Shows median, quartiles and outliers of Y for each X group.
    fig = px.box(df, x=x_var, y=y_var, color=color, points="outliers")

else:
    # Histogram only needs X - shows how the values are distributed.
    fig = px.histogram(df, x=x_var, color=color, nbins=30)

# Common styling, then draw the figure on the page.
fig.update_layout(height=550, template="plotly_white")
st.plotly_chart(fig, use_container_width=True)   # interactive: zoom, hover, pan

# ---------- 7. Extra info ----------
# Pearson correlation (-1 to +1) only makes sense when both axes are numeric.
if x_var in numeric_cols and plot_type in ("Scatter plot", "Line plot"):
    r = df[x_var].corr(df[y_var])
    st.metric("Pearson correlation", f"{r:.3f}")   # shows as a big number card

# Collapsible section with mean / std / min / max of every numeric column.
with st.expander("Summary statistics"):
    st.dataframe(df[numeric_cols].describe().T, use_container_width=True)
