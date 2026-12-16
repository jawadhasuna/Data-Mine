import datetime


import streamlit as st


st.title("Basic Streamlit widgets")


# Buttons and switches
st.header("Buttons and switches")


if st.button("Click me"):
   st.success("Button clicked!")


if st.checkbox("Show message"):
   st.write("The checkbox is ticked.")


dark = st.toggle("Dark mode")
st.write("Toggle is on:", dark)


# Choices
st.header("Choices")


gender = st.radio("Gender", ["Male", "Female", "Other"])
city = st.selectbox("City", ["Islamabad", "Lahore", "Karachi"])
skills = st.multiselect("Skills", ["Python", "SQL", "Java", "C++"])
level = st.select_slider("Level", options=["Beginner", "Intermediate", "Expert"])
st.write("You chose:", gender, city, skills, level)


# Text and numbers
st.header("Text and numbers")


name = st.text_input("Name")
password = st.text_input("Password", type="password")  # input is hidden
bio = st.text_area("About you")
quantity = st.number_input("Quantity", min_value=1, max_value=100, value=1)
age = st.slider("Age", 1, 100, 25)
st.write("Name:", name, "| Age:", age, "| Quantity:", quantity)


# Date, time and color
st.header("Date, time and color")


date = st.date_input("Date", datetime.date.today())
time = st.time_input("Time", datetime.time(9, 0))
color = st.color_picker("Favourite color", "#3366FF")
st.write("Selected:", date, time, color)


# Files
st.header("Files")


uploaded = st.file_uploader("Upload a text or CSV file", type=["txt", "csv"])
if uploaded is not None:
   st.write("File name:", uploaded.name)


st.download_button("Download sample", "Hello from Streamlit", file_name="sample.txt")


# Form: values are sent together when you press the button
st.header("Form")


with st.form("signup"):
   email = st.text_input("Email")
   agree = st.checkbox("I agree to the terms")
   submitted = st.form_submit_button("Sign up")


if submitted:
   if email and agree:
       st.success(f"Signed up: {email}")
   else:
       st.error("Enter your email and tick the box.")
