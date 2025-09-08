import streamlit as st
import pandas as pd
from datetime import timedelta

st.set_page_config(page_title="سیستم زمانبندی کالیبراسیون", layout="wide")

st.title("📅 سیستم مدیریت زمانبندی کالیبراسیون تجهیزات")

uploaded_file = st.file_uploader("فایل اکسل تجهیزات رو بارگذاری کن", type=["xlsx"])

if uploaded_file:
    df = pd.read_excel(uploaded_file, sheet_name=0)

    # حذف ردیف‌های اضافی (ردیف‌های اول مربوط به عنوان‌ها بودن)
    df = df.dropna(how="all")  
    df = df[df.columns[:13]]  

    # تغییر نام ستون‌ها
    df.columns = [
        "ردیف","نام تجهیز","ناشناخته","کد تجهیز","واحد",
        "محل استفاده","دارنده","دوره کالیبراسیون",
        "کالیبراسیون داخلی","کالیبراسیون خارجی","آزمایشگاه",
        "تاریخ انجام","تاریخ پایان"
    ]

    # تبدیل تاریخ‌ها
    df["تاریخ انجام"] = pd.to_datetime(df["تاریخ انجام"], errors="coerce")
    df["تاریخ پایان"] = pd.to_datetime(df["تاریخ پایان"], errors="coerce")

    today = pd.Timestamp.today()
    df["وضعیت"] = df["تاریخ پایان"].apply(
        lambda x: "نیازمند کالیبراسیون" if pd.notnull(x) and x <= today + timedelta(days=30) 
        else ("منقضی شده" if pd.notnull(x) and x < today else "اوکی")
    )

    st.subheader("📋 جدول تجهیزات")
    st.dataframe(df, use_container_width=True)

    # فیلتر تجهیزات نیازمند کالیبراسیون
    due_df = df[df["وضعیت"].isin(["نیازمند کالیبراسیون", "منقضی شده"])]

    st.subheader("⚠️ تجهیزات نیازمند کالیبراسیون")
    st.dataframe(due_df, use_container_width=True)

    # دانلود خروجی
    @st.cache_data
    def convert_df(df):
        return df.to_excel("output.xlsx", index=False)

    st.download_button(
        label="⬇️ دانلود لیست کامل",
        data=df.to_csv(index=False).encode("utf-8-sig"),
        file_name="calibration_schedule.csv",
        mime="text/csv"
    )
