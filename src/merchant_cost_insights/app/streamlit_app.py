"""Streamlit chat interface for the Merchant Cost Insights agent."""

import streamlit as st

from merchant_cost_insights.agents.langchain_agent import build_agent
from merchant_cost_insights.app.chat import run_chat_turn


st.set_page_config(
    page_title="Merchant Cost Insights",
    page_icon="📊",
    layout="centered",
)


@st.cache_resource
def get_agent():
    """Build one agent graph and reuse it across Streamlit reruns."""

    return build_agent()


def initialize_chat_state() -> None:
    """Create browser-session conversation state on the first page load."""

    if "messages" not in st.session_state:
        st.session_state.messages = []


def render_sidebar() -> None:
    """Show scope and safety context beside the conversation."""

    with st.sidebar:
        st.header("Analysis scope")
        st.markdown(
            """
            This assistant can answer questions about:

            - Overall portfolio KPIs
            - Monthly cost trends
            - Merchant-category rankings
            - High-cost screening candidates
            - Data-quality summaries
            - KPI, schema, and policy definitions
            """
        )
        st.info(
            "Amount proxy and simulated costs are analytical units—not "
            "currency or actual processing fees."
        )

        if st.button("Clear conversation", use_container_width=True):
            st.session_state.messages = []
            st.rerun()


def render_citations(citations: list[dict[str, str]]) -> None:
    """Display retrieved document locations without exposing raw passages."""

    if not citations:
        return

    with st.expander(f"Sources ({len(citations)})"):
        for citation in citations:
            st.markdown(
                f"- `{citation['source']}` — {citation['section']}"
            )


def render_provenance(
    provenance: str | None,
    tools_used: list[str],
) -> None:
    """Explain the answer path using verified execution metadata."""

    if not provenance:
        return

    st.caption(f"Answer source: **{provenance}**")
    if tools_used:
        with st.expander("How this answer was generated"):
            st.markdown("The agent used these approved tools:")
            for tool_name in tools_used:
                st.markdown(f"- `{tool_name}`")


def main() -> None:
    """Render the page and process at most one new user turn."""

    initialize_chat_state()
    render_sidebar()

    st.title("Merchant Cost Insights")
    st.caption(
        "Ask an approved analytical question. Answers are generated from "
        "controlled KPI tools and traced in LangSmith."
    )

    if not st.session_state.messages:
        st.markdown(
            """
            Try asking:

            - *What are the overall transaction count and simulated cost ratio?*
            - *How did transaction volume change by month?*
            - *Show the top 5 high-cost merchant candidates.*
            - *How is simulated cost ratio defined?*
            """
        )

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            render_provenance(
                message.get("provenance"),
                message.get("tools_used", []),
            )
            render_citations(message.get("citations", []))

    prompt = st.chat_input("Ask about merchant cost insights")
    if not prompt:
        return

    user_message = {"role": "user", "content": prompt}
    st.session_state.messages.append(user_message)
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Reviewing approved analytics…"):
            try:
                turn = run_chat_turn(
                    get_agent(),
                    st.session_state.messages,
                )
                answer = turn.content
                citations = [
                    {
                        "source": citation.source,
                        "section": citation.section,
                    }
                    for citation in turn.citations
                ]
                provenance = turn.provenance
                tools_used = list(turn.tools_used)
            except Exception:
                answer = (
                    "I could not verify an answer right now. Please try again "
                    "or ask a different approved analytical question."
                )
                citations = []
                provenance = None
                tools_used = []
        st.markdown(answer)
        render_provenance(provenance, tools_used)
        render_citations(citations)

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": answer,
            "citations": citations,
            "provenance": provenance,
            "tools_used": tools_used,
        }
    )


if __name__ == "__main__":
    main()
