import os

import httpx
import streamlit as st

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")   # where the API lives

SAMPLE = """CREATE OR REPLACE PROCEDURE give_raise(p_emp_id NUMBER, p_percent NUMBER) IS
BEGIN
  UPDATE employees SET salary = salary * (1 + p_percent / 100) WHERE employee_id = p_emp_id;
END;"""

st.title("PL/SQL explainer")
st.caption("Do not paste confidential or client code: it is sent to an external AI service.")
st.caption("The free server sleeps when idle, so the first request can take up to a minute.")

code = st.text_area("PL/SQL code", value=SAMPLE, height=250)

if st.button("Explain"):
    with st.spinner("Asking the model..."):
        try:
            r = httpx.post(f"{API_URL}/explain", json={"code": code}, timeout=90)
        except httpx.HTTPError:
            st.error("Could not reach the API. Is it running?")
            st.stop()

    if r.status_code == 200:
        data = r.json()
        st.subheader("Summary")
        st.write(data["summary"])
        for title, key in [("Inputs", "inputs"), ("Outputs", "outputs"), ("Risks", "risks")]:
            st.subheader(title)
            for item in data[key] or ["(none)"]:
                st.markdown(f"- {item}")
    else:
        try:
            detail = r.json().get("detail", r.text)
        except ValueError:
            detail = r.text
        st.error(f"{r.status_code}: {detail}")