"""
IntelliAgent Streamlit UI
Interactive and Attractive Interface for Research-Grade AI Assistant
"""

import streamlit as st
import asyncio
import sys
from datetime import datetime
import json
import plotly.graph_objects as go
import plotly.express as px
from typing import Dict, Any, List

# Handle Windows asyncio policy
if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

from main import IntelliAgent
from utils.llm_factory import get_llm_client
from utils.document_generator import generate_pdf_report, generate_word_report

# Page configuration
st.set_page_config(
    page_title="IntelliAgent - AI Research Assistant",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for attractive UI
st.markdown("""
<style>
    /* Main theme colors */
    :root {
        --primary-color: #6C63FF;
        --secondary-color: #4CAF50;
        --background-dark: #1E1E1E;
        --card-background: #2D2D2D;
    }
    
    /* Header styling */
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 10px;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    
    .main-header h1 {
        color: white;
        font-size: 2.5rem;
        margin: 0;
        font-weight: 700;
    }
    
    .main-header p {
        color: #E0E0E0;
        font-size: 1.1rem;
        margin: 0.5rem 0 0 0;
    }
    
    /* Card styling */
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        margin: 1rem 0;
    }
    
    .metric-card h3 {
        color: white;
        margin: 0 0 0.5rem 0;
        font-size: 1rem;
        font-weight: 500;
    }
    
    .metric-card p {
        color: white;
        margin: 0;
        font-size: 2rem;
        font-weight: 700;
    }
    
    /* Response card */
    .response-card {
        background: #F8F9FA;
        border-left: 4px solid #667eea;
        padding: 1.5rem;
        border-radius: 8px;
        margin: 1rem 0;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
    }
    
    /* Agent status badges */
    .agent-badge {
        display: inline-block;
        padding: 0.4rem 0.8rem;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 600;
        margin: 0.2rem;
    }
    
    .agent-active {
        background: #4CAF50;
        color: white;
    }
    
    .agent-processing {
        background: #FF9800;
        color: white;
    }
    
    .agent-complete {
        background: #2196F3;
        color: white;
    }
    
    /* Confidence meter */
    .confidence-high {
        color: #4CAF50;
        font-weight: 700;
    }
    
    .confidence-medium {
        color: #FF9800;
        font-weight: 700;
    }
    
    .confidence-low {
        color: #F44336;
        font-weight: 700;
    }
    
    /* Sidebar styling */
    .sidebar .sidebar-content {
        background: #F8F9FA;
    }
    
    /* Button styling */
    .stButton > button {
        width: 100%;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        padding: 0.75rem 1.5rem;
        font-size: 1rem;
        font-weight: 600;
        border-radius: 8px;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
    }
    
    /* Chat message styling */
    .user-message {
        background: #E3F2FD;
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
        border-left: 4px solid #2196F3;
    }
    
    .agent-message {
        background: #F3E5F5;
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
        border-left: 4px solid #9C27B0;
    }
    
    /* Loading animation */
    .loading {
        display: inline-block;
        width: 20px;
        height: 20px;
        border: 3px solid rgba(102, 126, 234, 0.3);
        border-radius: 50%;
        border-top-color: #667eea;
        animation: spin 1s ease-in-out infinite;
    }
    
    @keyframes spin {
        to { transform: rotate(360deg); }
    }
    
    /* Phase indicator */
    .phase-indicator {
        background: white;
        padding: 1rem;
        border-radius: 8px;
        margin: 0.5rem 0;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
        border-left: 4px solid #667eea;
    }
    
    /* Expander styling */
    .streamlit-expanderHeader {
        background: #F8F9FA;
        border-radius: 8px;
        font-weight: 600;
    }
    
    /* Download button styling */
    .download-section {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        margin: 1rem 0;
    }
    
    .download-section h3 {
        color: white;
        margin: 0 0 1rem 0;
    }
    
    /* Download button hover effect */
    .stDownloadButton > button {
        background: #4CAF50 !important;
        color: white !important;
        border: none !important;
        font-weight: 600 !important;
        transition: all 0.3s ease !important;
    }
    
    .stDownloadButton > button:hover {
        background: #45a049 !important;
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(76, 175, 80, 0.4);
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'agent' not in st.session_state:
    st.session_state.agent = None
    st.session_state.initialized = False

if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []

if 'processing' not in st.session_state:
    st.session_state.processing = False

if 'session_id' not in st.session_state:
    st.session_state.session_id = f"session_{datetime.now().timestamp()}"

if 'query_count' not in st.session_state:
    st.session_state.query_count = 0

if 'last_query' not in st.session_state:
    st.session_state.last_query = ""


def initialize_agent():
    """Initialize IntelliAgent"""
    import os
    config = {
        "model": {
            "provider": "gemini",
            "model_name": os.getenv("MODEL_NAME", "gemini-2.5-flash"),
            "temperature": float(os.getenv("TEMPERATURE", "0.7")),
            "max_tokens": int(os.getenv("MAX_TOKENS", "8192"))
        },
        "rag": {
            "embedding_model": os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2"),
            "top_k": int(os.getenv("TOP_K", "5")),
            "similarity_threshold": float(os.getenv("SIMILARITY_THRESHOLD", "0.7"))
        },
        "knowledge_graph": {
            "max_depth": int(os.getenv("KG_MAX_DEPTH", "3")),
            "min_confidence": float(os.getenv("KG_MIN_CONFIDENCE", "0.6")),
            "use_neo4j": os.getenv("NEO4J_ENABLED", "false").lower() in ("1", "true", "yes")
        },
        "neo4j": {
            "uri": os.getenv("NEO4J_URI", "bolt://localhost:7687"),
            "username": os.getenv("NEO4J_USERNAME", os.getenv("NEO4J_USER", "neo4j")),
            "password": os.getenv("NEO4J_PASSWORD", os.getenv("NEO4J_PASS", os.getenv("NEO4J_PASSWORD", "password"))),
            "database": os.getenv("NEO4J_DATABASE", "neo4j")
        },
        "verification": {
            "enable_fact_check": os.getenv("VERIFICATION_ENABLED", "true").lower() in ("1", "true", "yes"),
            "confidence_threshold": float(os.getenv("VERIFICATION_THRESHOLD", "0.75"))
        }
    }

    return IntelliAgent(config)


def get_confidence_color(confidence: float) -> str:
    """Get color class based on confidence level"""
    if confidence >= 0.8:
        return "confidence-high"
    elif confidence >= 0.6:
        return "confidence-medium"
    else:
        return "confidence-low"


def create_confidence_gauge(confidence: float):
    """Create a confidence gauge chart"""
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=confidence * 100,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': "Confidence Score", 'font': {'size': 20}},
        delta={'reference': 75, 'increasing': {'color': "green"}},
        gauge={
            'axis': {'range': [0, 100], 'tickwidth': 1, 'tickcolor': "darkblue"},
            'bar': {'color': "darkblue"},
            'bgcolor': "white",
            'borderwidth': 2,
            'bordercolor': "gray",
            'steps': [
                {'range': [0, 60], 'color': '#FFE0E0'},
                {'range': [60, 80], 'color': '#FFF4E0'},
                {'range': [80, 100], 'color': '#E0FFE0'}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 90
            }
        }
    ))

    fig.update_layout(
        paper_bgcolor="white",
        font={'color': "darkblue", 'family': "Arial"},
        height=250
    )

    return fig


def create_processing_timeline(result: Dict[str, Any]):
    """Create processing timeline visualization"""
    phases = ["Research", "Reasoning", "Verification", "Synthesis"]

    fig = go.Figure(data=[go.Bar(
        x=[1, 1, 1, 1],
        y=phases,
        orientation='h',
        marker=dict(
            color=['#667eea', '#764ba2', '#f093fb', '#4facfe'],
            line=dict(color='white', width=2)
        )
    )])

    fig.update_layout(
        title="Processing Pipeline",

        xaxis=dict(showticklabels=False, showgrid=False),
        yaxis=dict(showgrid=False),
        height=200,
        margin=dict(l=0, r=0, t=40, b=0),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)'
    )

    return fig


def create_knowledge_graph_visualization(graph_data: Dict[str, Any]) -> go.Figure:
    """Create interactive knowledge graph visualization using Plotly"""
    nodes = graph_data.get('nodes', [])
    links = graph_data.get('links', [])

    if not nodes:
        # Empty graph
        fig = go.Figure()
        fig.add_annotation(text="No entities in knowledge graph yet")
        return fig

    # Prepare node data
    node_x = []
    node_y = []
    node_text = []
    node_color = []
    node_size = []

    # Simple layout: arrange nodes in a circle
    import math
    for i, node in enumerate(nodes):
        angle = (2 * math.pi * i) / len(nodes)
        x = 10 * math.cos(angle)
        y = 10 * math.sin(angle)
        node_x.append(x)
        node_y.append(y)
        node_text.append(node.get('label', 'Unknown'))

        # Color by entity type
        entity_type = node.get('type', 'entity')
        color_map = {
            'concept': '#667eea',
            'entity': '#764ba2',
            'person': '#f093fb',
            'place': '#4facfe',
            'event': '#00f2fe'
        }
        node_color.append(color_map.get(entity_type, '#667eea'))
        node_size.append(25)

    # Create edge trace
    edge_x = []
    edge_y = []
    edge_text = []

    for link in links:
        source_idx = next((i for i, n in enumerate(nodes) if n['id'] == link['source']), None)
        target_idx = next((i for i, n in enumerate(nodes) if n['id'] == link['target']), None)

        if source_idx is not None and target_idx is not None:
            edge_x.append(node_x[source_idx])
            edge_x.append(node_x[target_idx])
            edge_x.append(None)

            edge_y.append(node_y[source_idx])
            edge_y.append(node_y[target_idx])
            edge_y.append(None)

            edge_text.append(link.get('label', 'related'))

    # Create Plotly figure
    fig = go.Figure()

    # Add edges
    fig.add_trace(go.Scatter(
        x=edge_x, y=edge_y,
        mode='lines',
        line=dict(width=1.5, color='rgba(125,125,125,0.5)'),
        hoverinfo='none',
        showlegend=False
    ))

    # Add nodes
    fig.add_trace(go.Scatter(
        x=node_x, y=node_y,
        mode='markers+text',
        hoverinfo='text',
        hovertext=node_text,
        text=node_text,
        textposition="top center",
        marker=dict(
            showscale=False,
            color=node_color,
            size=node_size,
            line={'color': 'white', 'width': 2}
        ),
        showlegend=False
    ))

    fig.update_layout(
        title="Knowledge Graph",
        showlegend=False,
        hovermode='closest',
        margin=dict(b=0, l=0, r=0, t=40),
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        paper_bgcolor='rgba(240,240,240,1)',
        plot_bgcolor='rgba(240,240,240,1)',
        height=500
    )

    return fig


async def process_query_async(agent, query: str, domain: str):
    """Process query asynchronously"""
    result = await agent.process_query(
        query=query,
        session_id=st.session_state.session_id,
        domain=domain if domain != "Auto-detect" else None
    )
    return result


def main():
    """Main Streamlit application"""

    # Header
    st.markdown("""
        <div class="main-header">
            <h1>🧠 IntelliAgent</h1>
            <p>Research-Grade Multi-Domain Adaptive AI Assistant</p>
        </div>
    """, unsafe_allow_html=True)

    # Sidebar
    with st.sidebar:
        # Try to load logo if it exists, otherwise skip
        from pathlib import Path
        logo_path = Path(__file__).parent / "intelliagent_logo.webp"
        if logo_path.exists():
            st.image(str(logo_path), width=150)
        
        # Page navigation
        st.markdown("### 📍 Navigation")
        page = st.radio(
            "Select Page",
            ["Chat Interface", "Knowledge Graph"],
            label_visibility="collapsed",
            help="Choose between chat interface and knowledge graph visualization"
        )
        
        st.markdown("---")
        st.markdown("### ⚙️ Configuration")

        # Domain selection
        domain = st.selectbox(
            "Domain",
            ["Auto-detect", "Science", "Medical", "Legal", "Technical", "Business", "General"],
            help="Select the domain for specialized processing"
        )

        # Model settings
        with st.expander("Model Settings"):
            temperature = st.slider("Temperature", 0.0, 1.0, 0.7, 0.1)
            max_tokens = st.slider("Max Tokens", 1000, 8192, 8192, 100)
            st.info("Current Model: Gemini 2.5 Flash")

        # Agent status
        st.markdown("### Agent Status")
        if st.session_state.initialized:
            st.markdown('<span class="agent-badge agent-active">✓ Research Agent</span>', unsafe_allow_html=True)
            st.markdown('<span class="agent-badge agent-active">✓ Reasoning Agent</span>', unsafe_allow_html=True)
            st.markdown('<span class="agent-badge agent-active">✓ Verification Agent</span>', unsafe_allow_html=True)
            st.markdown('<span class="agent-badge agent-active">✓ Synthesis Agent</span>', unsafe_allow_html=True)
            # Neo4j connection status (shows connected/disconnected and basic stats)
            try:
                agent = st.session_state.get('agent')
                if agent and getattr(agent, 'knowledge_graph', None):
                    kg = agent.knowledge_graph
                    # Prefer backend stats when available
                    neo_stats = {}
                    if getattr(kg, 'use_neo4j', False) and getattr(kg, 'backend', None):
                        try:
                            neo_stats = kg.backend.get_statistics() or {}
                        except Exception:
                            neo_stats = {"status": "error", "message": "failed to fetch stats"}

                    if neo_stats.get('status') == 'connected':
                        st.markdown('<span class="agent-badge agent-active">✓ Neo4j Connected</span>', unsafe_allow_html=True)
                        # show small stats
                        nodes = neo_stats.get('nodes', '?')
                        edges = neo_stats.get('edges', '?')
                        st.markdown(f"**KG:** {nodes} nodes • {edges} edges")
                    else:
                        # Fallback: indicate disabled or disconnected
                        status_text = neo_stats.get('status') if neo_stats else ('enabled' if getattr(kg, 'use_neo4j', False) else 'disabled')
                        st.markdown(f'<span class="agent-badge">⚠ Neo4j: {status_text}</span>', unsafe_allow_html=True)
                        if neo_stats.get('message'):
                            st.caption(neo_stats.get('message'))
            except Exception:
                # Non-fatal UI display error
                st.markdown('<span class="agent-badge">⚠ Neo4j: unknown</span>', unsafe_allow_html=True)
        else:
            st.markdown('<span class="agent-badge">Initializing...</span>', unsafe_allow_html=True)

        # Session info
        st.markdown("### Session Info")
        st.metric("Queries Processed", st.session_state.query_count)
        st.metric("Session ID", st.session_state.session_id[-8:])

        # Clear history button
        if st.button("Clear History"):
            st.session_state.chat_history = []
            st.session_state.query_count = 0
            st.session_state.last_query = ""
            st.rerun()

        # About section
        with st.expander(" About"):
            st.markdown("""
            **IntelliAgent** is a research-grade AI assistant featuring:
            - 🔬 Multi-agent reasoning
            - 📚 Domain-aware RAG
            - ✅ Verification layer
            - 🧩 Knowledge graph intelligence
            - 🔄 Workflow orchestration
            - 📄 IEEE format reports
            
            Powered by Google Gemini 2.5 Flash
            """)

    # Initialize agent
    if not st.session_state.initialized:
        with st.spinner("Initializing IntelliAgent..."):
            try:
                st.session_state.agent = initialize_agent()
                st.session_state.initialized = True
                st.success("✓ IntelliAgent initialized successfully!")
            except Exception as e:
                st.error(f" Failed to initialize: {str(e)}")
                st.info("Please check your GEMINI_API_KEY in .env file")
                st.stop()

    # PAGE ROUTING
    if page == "Chat Interface":
        # Main chat interface
        st.markdown("### Chat Interface")

    # Display chat history
    chat_container = st.container()
    with chat_container:
        for i, message in enumerate(st.session_state.chat_history):
            if message['role'] == 'user':
                st.markdown(f"""
                    <div class="user-message">
                        <strong>👤 You:</strong><br>
                        {message['content']}
                    </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                    <div class="agent-message">
                        <strong>🤖 IntelliAgent:</strong><br>
                        {message['content']}
                    </div>
                """, unsafe_allow_html=True)

                # Show detailed results in expander
                if 'result' in message and 'query' in message:
                    with st.expander("📊 View Detailed Analysis & Download Report"):
                        result = message['result']
                        query = message['query']

                        # Download Section at the top
                        st.markdown("### 📥 Download Research Report")
                        st.markdown("*Download your research in IEEE conference paper format*")

                        col_download1, col_download2 = st.columns(2)

                        with col_download1:
                            try:
                                with st.spinner("Generating IEEE format PDF..."):
                                    pdf_buffer = generate_pdf_report(result, query)

                                st.download_button(
                                    label="📄 Download PDF Report",
                                    data=pdf_buffer,
                                    file_name=f"intelliagent_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                                    mime="application/pdf",
                                    key=f"download_pdf_{i}",
                                    use_container_width=True,
                                    help="Download as IEEE format PDF"
                                )
                            except Exception as e:
                                st.error(f"PDF generation error: {str(e)}")

                        with col_download2:
                            try:
                                with st.spinner("Generating IEEE format Word document..."):
                                    word_buffer = generate_word_report(result, query)

                                st.download_button(
                                    label="📝 Download Word Report",
                                    data=word_buffer,
                                    file_name=f"intelliagent_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.docx",
                                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                                    key=f"download_word_{i}",
                                    use_container_width=True,
                                    help="Download as IEEE format Word document"
                                )
                            except Exception as e:
                                st.error(f"Word generation error: {str(e)}")

                        st.markdown("---")

                        # Metrics row
                        col1, col2, col3, col4 = st.columns(4)
                        with col1:
                            st.metric("Confidence", f"{result.get('confidence', 0):.1%}")
                        with col2:
                            st.metric("Domain", result.get('domain', 'general').title())
                        with col3:
                            st.metric("Processing Time", f"{result.get('metadata', {}).get('processing_time', 0):.2f}s")
                        with col4:
                            verification = result.get('verification', {})
                            st.metric("Verification", "✓ Passed" if verification.get('verified', False) else "⚠ Review")

                        # Confidence gauge
                        st.plotly_chart(
                            create_confidence_gauge(result.get('confidence', 0)),
                            use_container_width=True,
                            key=f"confidence_gauge_{i}"
                        )

                        # Processing timeline
                        st.plotly_chart(
                            create_processing_timeline(result),
                            use_container_width=True,
                            key=f"processing_timeline_{i}"
                        )

                        # Detailed tabs
                        tab1, tab2, tab3, tab4 = st.tabs(["🔬 Research", "🧠 Reasoning", "✅ Verification", "📝 Synthesis"])

                        with tab1:
                            st.markdown("#### Research Findings")
                            research = result.get('research', {})

                            if 'key_findings' in research:
                                st.markdown("**Key Findings:**")
                                for idx, finding in enumerate(research['key_findings'], 1):
                                    st.markdown(f"{idx}. {finding}")

                            if 'summary' in research:
                                st.markdown("**Summary:**")
                                st.write(research['summary'])

                            st.markdown("**Full Research Data:**")
                            st.json(research)

                        with tab2:
                            st.markdown("#### Reasoning Analysis")
                            reasoning = result.get('reasoning', {})

                            if 'reasoning_chain' in reasoning:
                                st.markdown("**Reasoning Chain:**")
                                for step in reasoning['reasoning_chain']:
                                    st.markdown(f"• {step}")

                            if 'conclusions' in reasoning:
                                st.markdown("**Conclusions:**")
                                for conclusion in reasoning['conclusions']:
                                    conf_val = conclusion.get('confidence', 0)
                                    st.markdown(f"• {conclusion.get('statement', 'N/A')} (Confidence: {conf_val:.1%})")

                            st.markdown("**Full Reasoning Data:**")
                            st.json(reasoning)

                        with tab3:
                            st.markdown("#### Verification Results")
                            verification = result.get('verification', {})

                            col_v1, col_v2 = st.columns(2)
                            with col_v1:
                                st.metric("Overall Score", f"{verification.get('overall_score', 0):.1%}")
                            with col_v2:
                                st.metric("Status", "✓ Verified" if verification.get('verified', False) else "⚠ Needs Review")

                            if 'checks_performed' in verification:
                                st.markdown("**Verification Checks:**")
                                for check in verification['checks_performed']:
                                    method = check.get('method', 'Unknown')
                                    score = check.get('score', 0)
                                    details = check.get('details', 'No details')

                                    with st.container():
                                        st.markdown(f"**{method.replace('_', ' ').title()}:** {score:.1%}")
                                        st.caption(details)

                            st.markdown("**Full Verification Data:**")
                            st.json(verification)

                        with tab4:
                            st.markdown("#### Synthesis")
                            synthesis = result.get('synthesis', {})

                            if 'structure' in synthesis:
                                structure = synthesis['structure']

                                if 'executive_summary' in structure:
                                    st.markdown("**Executive Summary:**")
                                    st.write(structure['executive_summary'])

                                if 'conclusions' in structure:
                                    st.markdown("**Conclusions:**")
                                    for conclusion in structure['conclusions']:
                                        st.markdown(f"• {conclusion}")

                                if 'recommendations' in structure:
                                    st.markdown("**Recommendations:**")
                                    for rec in structure['recommendations']:
                                        st.markdown(f"• {rec}")

                                if 'limitations' in structure:
                                    st.markdown("**Limitations:**")
                                    for lim in structure['limitations']:
                                        st.markdown(f"• {lim}")

                            st.markdown("**Full Synthesis Data:**")
                            st.json(synthesis)

    # Query input
    st.markdown("---")
    col1, col2 = st.columns([5, 1])

    with col1:
        query_input = st.text_area(
            "Enter your query:",
            placeholder="Ask me anything... (e.g., 'Explain quantum computing' or 'What are the applications of AI in healthcare?')",
            height=100,
            key="query_input_field",
            value=""
        )

    with col2:
        st.write("")  # Spacing
        st.write("")  # Spacing
        submit_button = st.button("Submit", type="primary", use_container_width=True)

    # Quick suggestions
    st.markdown("**Quick Suggestions:**")
    col1, col2, col3, col4 = st.columns(4)

    suggestions = [
        "Explain quantum computing",
        "AI in healthcare",
        "Climate change solutions",
        "Machine learning basics"
    ]

    suggestion_clicked = None
    for i, (col, suggestion) in enumerate(zip([col1, col2, col3, col4], suggestions)):
        with col:
            if st.button(suggestion, key=f"suggestion_{i}", use_container_width=True):
                suggestion_clicked = suggestion

    # Handle suggestion click
    if suggestion_clicked:
        query_input = suggestion_clicked
        submit_button = True

    # Process query
    if submit_button and query_input.strip() and not st.session_state.processing:
        st.session_state.processing = True
        st.session_state.last_query = query_input

        # Add user message
        st.session_state.chat_history.append({
            'role': 'user',
            'content': query_input
        })

        # Show processing status
        progress_placeholder = st.empty()
        status_placeholder = st.empty()

        with progress_placeholder.container():
            progress_bar = st.progress(0)

        with status_placeholder.container():
            st.info("IntelliAgent is processing your query...")

        # Simulate progress with phases
        phases = [
            ("🔍 Researching relevant information...", 25),
            ("🧠 Applying reasoning strategies...", 50),
            ("✅ Verifying facts and consistency...", 75),
            ("📝 Synthesizing final response...", 90)
        ]

        try:
            # Start actual processing
            result = None

            for i, (phase_text, progress_val) in enumerate(phases):
                status_placeholder.info(phase_text)
                progress_bar.progress(progress_val)

                # Process query on first iteration
                if i == 0:
                    result = asyncio.run(process_query_async(
                        st.session_state.agent,
                        query_input,
                        domain
                    ))

            # Complete
            progress_bar.progress(100)
            status_placeholder.success("✓ Processing complete!")

            # Add agent response with query
            st.session_state.chat_history.append({
                'role': 'agent',
                'content': result['response'],
                'result': result,
                'query': query_input  # Store original query
            })

            st.session_state.query_count += 1

        except Exception as e:
            status_placeholder.error(f"Error processing query: {str(e)}")
            st.error("Please try again or check your API key configuration.")

        finally:
            st.session_state.processing = False

        # Clear input and rerun
        st.rerun()

    elif submit_button and not query_input.strip():
        st.warning("Please enter a query before submitting.")

        # Footer
        st.markdown("---")
        st.markdown("""
            <div style="text-align: center; color: #666; padding: 1rem;">
                <p><strong>IntelliAgent v1.0</strong> </p>
                <p>Your queries are processed securely |  Download reports in IEEE format</p>
                <p style="font-size: 0.85rem; margin-top: 0.5rem;">
                    Features: Multi-Agent Reasoning • Domain-Aware RAG • Verification Layer • Knowledge Graph Intelligence
                </p>
            </div>
        """, unsafe_allow_html=True)

    elif page == "Knowledge Graph":
        # Knowledge Graph Visualization Page
        st.markdown("### 📊 Knowledge Graph Visualization")
        st.markdown("Explore the interconnected knowledge extracted from queries and documents.")

        # Create sample graph data
        graph_data = {
            "nodes": [
                {"id": "e1", "label": "Machine Learning", "type": "concept"},
                {"id": "e2", "label": "Neural Networks", "type": "concept"},
                {"id": "e3", "label": "Deep Learning", "type": "concept"},
                {"id": "e4", "label": "AI", "type": "concept"},
            ],
            "links": [
                {"source": "e1", "target": "e2", "label": "includes"},
                {"source": "e2", "target": "e3", "label": "part_of"},
                {"source": "e1", "target": "e4", "label": "is_a"},
            ]
        }

        # Try to get real graph data from agent if available
        try:
            # Attempt to get knowledge graph from the initialized agent
            if st.session_state.initialized and hasattr(st.session_state.agent, 'knowledge_graph'):
                kg = st.session_state.agent.knowledge_graph
                graph_data = kg.get_visualization_data(limit=50)
        except Exception as e:
            st.warning(f"Could not load knowledge graph data: {e}")

        # Display graph statistics
        st.markdown("---")
        col1, col2, col3, col4 = st.columns(4)

        stats = graph_data.get("statistics", {})
        
        with col1:
            st.metric("📍 Entities", stats.get("entity_count", 0))
        
        with col2:
            st.metric("🔗 Relations", stats.get("relation_count", 0))
        
        with col3:
            st.metric("🏷️ Entity Types", stats.get("entity_types", 0))
        
        with col4:
            st.metric("📚 Relation Types", stats.get("relation_types", 0))

        # Graph visualization
        st.markdown("---")
        st.markdown("#### Graph Visualization")

        if graph_data.get("nodes"):
            fig = create_knowledge_graph_visualization(graph_data)
            st.plotly_chart(fig, use_container_width=True, key="kg_viz")
        else:
            st.info("No entities in knowledge graph yet. Start by processing some queries!")

        # Entity browser
        st.markdown("---")
        st.markdown("#### Entity Browser")

        if graph_data.get("nodes"):
            selected_node = st.selectbox(
                "Select an entity to explore",
                [n["label"] for n in graph_data["nodes"]]
            )

            # Find and display selected node details
            for node in graph_data["nodes"]:
                if node["label"] == selected_node:
                    st.markdown(f"**Name:** {node['label']}")
                    st.markdown(f"**Type:** {node['type']}")
                    
                    # Find related entities
                    related = [link for link in graph_data["links"] 
                              if link["source"] == node["id"] or link["target"] == node["id"]]
                    
                    if related:
                        st.markdown("**Related Entities:**")
                        for link in related:
                            relation = link["label"]
                            if link["source"] == node["id"]:
                                target_label = next((n["label"] for n in graph_data["nodes"] 
                                                   if n["id"] == link["target"]), "Unknown")
                                st.markdown(f"• {relation.title()} → {target_label}")
                            else:
                                source_label = next((n["label"] for n in graph_data["nodes"] 
                                                   if n["id"] == link["source"]), "Unknown")
                                st.markdown(f"• ← {relation.title()} {source_label}")
                    break
        else:
            st.info("No entities available for browsing.")

        # Neo4j Status
        st.markdown("---")
        st.markdown("#### Database Status")

        neo4j_stats = stats.get("neo4j", {})
        if neo4j_stats.get("status") == "connected":
            st.success(f"✓ Neo4j Connected | Nodes: {neo4j_stats.get('nodes', 0)} | Edges: {neo4j_stats.get('edges', 0)}")
        elif neo4j_stats.get("status") == "disconnected":
            st.info("ℹ Neo4j Not Connected - Using in-memory knowledge graph")
        else:
            st.warning(f"⚠ {neo4j_stats.get('message', 'Unknown Neo4j status')}")

        st.markdown("---")
        st.markdown("""
            <div style="text-align: center; color: #666; padding: 1rem;">
                <p><strong>IntelliAgent v1.0</strong> - Knowledge Graph</p>
                <p style="font-size: 0.85rem;">Neo4j Integration • Graph Intelligence • Entity Relations</p>
            </div>
        """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()