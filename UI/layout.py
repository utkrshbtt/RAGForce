import streamlit as st


def create_layout():

    left, right = st.columns(
        [1, 2],
        gap="large",
    )

    return left, right