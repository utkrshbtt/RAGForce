import streamlit as st

from UI.css import configure_page, load_css
from UI.components import (
    init_session_state,
    load_chain,
)
from UI.sidebar import render_sidebar
from UI.welcome import (
    render_hero,
    render_welcome,
)
from UI.chat import (
    render_chat_history,
    handle_user_input,
)
from UI.footer import render_footer
from UI.upload import render_upload_panel
from UI.layout import create_layout


def main():

    configure_page()

    load_css()

    init_session_state()

    render_sidebar()

    render_hero()

    left, right = create_layout()


    with left:

        result = render_upload_panel()

        if result.processed or result.deleted:

            load_chain.clear()

            st.rerun()

    # --------------------------------------------------
    # Right Panel
    # --------------------------------------------------

    with right:

        chain = load_chain()

        if not st.session_state.messages:

            render_welcome()

        else:

            render_chat_history()

        handle_user_input(chain)

    render_footer()


if __name__ == "__main__":

    main()