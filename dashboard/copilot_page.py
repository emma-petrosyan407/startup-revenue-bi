import streamlit as st

from ai_copilot.copilot import BusinessCopilot
from ai_copilot.report_generator import ManagementReportGenerator


def render_copilot():

    st.title("AI Business Copilot")

    st.caption(
        "AI-powered decision support | "
        "Validated financial metrics | "
        "Management reporting"
    )

    st.info(
        "Buffer and Telco are independent datasets. "
        "Modeled metrics and simulated profits "
        "are not realized business outcomes."
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Analytical domains", 3, border=True)
    col2.metric("Offline tests passed", "22/22", border=True)
    col3.metric("Financial data", "Validated", border=True)

    questions, reports, methodology = st.tabs([
        "Business Assistant",
        "Management Report",
        "Methodology"
    ])

    with questions:

        st.subheader("Ask your business data")

        example = st.selectbox(
            "Example questions",
            [
                "Write your own question",
                "Show the latest Buffer revenue snapshot",
                "Show Base scenario unit economics",
                "Show Optimistic scenario unit economics",
                "Show Profit-Based retention strategy",
                "Does net income prove positive cash flow?",
                "Does churn coverage mean prevented churn?"
            ]
        )

        question = st.text_area(
            "Business question",
            value="" if example == "Write your own question"
            else example,
            key=f"copilot_question_{example}"
        )

        consent = st.checkbox(
            "Allow this question and approved analytical "
            "context to be processed by the external AI service."
        )

        if st.button(
            "Analyze",
            type="primary",
            disabled=not consent or not question.strip()
        ):
            st.session_state.pop("copilot_result", None)

            try:
                with st.spinner("Analyzing business data..."):
                    st.session_state["copilot_result"] = (
                        BusinessCopilot().ask(question)
                    )
            except Exception:
                st.error(
                    "Analysis unavailable. "
                    "Check the local configuration and API access."
                )

        result = st.session_state.get("copilot_result")

        if result:
            st.caption(
                "Question: " + str(result.get("question", ""))
            )

            st.markdown(result.get("answer", ""))

            st.caption(
                "Status: " + str(result.get("status", "unknown"))
            )

            with st.expander("Analytical evidence"):
                st.json(result.get("data", {}))

            st.caption(
                "Recommendation mode: " +
                str(result.get("recommendation_mode", "N/A"))
            )

    with reports:

        st.subheader("Executive Management Report")

        st.write(
            "Generate a structured management report "
            "covering revenue, unit economics, "
            "retention and business recommendations."
        )

        report_consent = st.checkbox(
            "Allow approved report context to be "
            "processed by the external AI service."
        )

        if st.button(
            "Generate Management Report",
            type="primary",
            disabled=not report_consent
        ):
            st.session_state.pop("management_report", None)

            try:
                with st.spinner("Preparing management report..."):
                    st.session_state["management_report"] = (
                        ManagementReportGenerator().generate()
                    )
            except Exception:
                st.error("Report generation unavailable.")

        report = st.session_state.get("management_report")

        if report:
            content = report.get("report", "")

            if report.get("status") == "success" and content:
                st.markdown(content)

                st.download_button(
                    "Download Management Report",
                    data=content,
                    file_name="executive_management_report.md",
                    mime="text/markdown"
                )
            else:
                st.warning("Report generation was unsuccessful.")

    with methodology:

        st.subheader("Analytical architecture")

        st.markdown("""
1. Natural language question
2. Analytical tool routing
3. Financial data retrieval
4. Deterministic validation
5. Verified financial output
6. AI-assisted recommendation ranking

**Limitations**

- Financial scenarios are illustrative.
- Retention simulations are not causal evidence.
- AI recommendations require human review.
- Offline tests do not guarantee live model accuracy.
        """)
