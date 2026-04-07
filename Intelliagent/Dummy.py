if 'result' in message:
    with st.expander("📊 View Detailed Analysis"):
        result = message['result']

        # Metrics row
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Confidence", f"{result['confidence']:.1%}")
        with col2:
            st.metric("Domain", result['domain'].title())
        with col3:
            st.metric("Processing Time", f"{result['metadata']['processing_time']:.2f}s")
        with col4:
            st.metric("Verification",
                      "✓ Passed" if result['verification'].get('verified', False) else "⚠ Review")

        # Confidence gauge
        st.plotly_chart(
            create_confidence_gauge(result['confidence']),
            use_container_width=True
        )

        # Processing timeline
        st.plotly_chart(
            create_processing_timeline(result),
            use_container_width=True
        )

        # Detailed tabs
        tab1, tab2, tab3, tab4 = st.tabs(["🔬 Research", "🧠 Reasoning", "✅ Verification", "📝 Synthesis"])

        with tab1:
            st.json(result.get('research', {}))

        with tab2:
            st.json(result.get('reasoning', {}))

        with tab3:
            verification = result.get('verification', {})
            st.write("**Overall Score:**", f"{verification.get('overall_score', 0):.2%}")
            st.write("**Status:**",
                     "✓ Verified" if verification.get('verified', False) else "⚠ Needs Review")
            if 'checks_performed' in verification:
                st.write("**Checks:**")
                for check in verification['checks_performed']:
                    st.write(f"- {check.get('method', 'Unknown')}: {check.get('score', 0):.2%}")

        with tab4:
            synthesis = result.get('synthesis', {})
            if 'structure' in synthesis:
                st.write("**Executive Summary:**")
                st.write(synthesis['structure'].get('executive_summary', 'N/A'))
                st.write("**Conclusions:**")
                for conclusion in synthesis['structure'].get('conclusions', []):
                    st.write(f"- {conclusion}")