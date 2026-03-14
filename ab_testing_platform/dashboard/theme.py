from dataclasses import dataclass

import streamlit as st


@dataclass(frozen=True)
class DashboardColors:
    primary: str = "#7367F0"
    primary_hover: str = "#5E50EE"
    primary_tint: str = "#EDEBFF"
    variant_b: str = "#14B8A6"
    success: str = "#22C55E"
    danger: str = "#EF4444"
    warning: str = "#F59E0B"
    neutral: str = "#9CA3AF"
    app_bg: str = "#F8F8FB"
    card_bg: str = "#FFFFFF"
    text: str = "#1F2937"
    muted_text: str = "#6B7280"
    light_grey_text: str = "#9CA3AF"


COLORS = DashboardColors()


def apply_global_styles() -> None:
    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

        html, body, [class*="css"]  {{
            font-family: 'Inter', sans-serif;
            color: {COLORS.text};
        }}

        .stApp {{
            background-color: {COLORS.app_bg};
        }}

        .block-container {{
            padding-top: calc(2.8rem + env(safe-area-inset-top));
            padding-bottom: 1.2rem;
            max-width: 1400px;
        }}

        .card {{
            background: {COLORS.card_bg};
            border-radius: 10px;
            box-shadow: 0 2px 8px rgba(17, 24, 39, 0.06);
            padding: 16px 18px;
            margin-bottom: 12px;
        }}

        .overview-uniform {{
            min-height: 228px;
            height: 228px;
            display: flex;
            flex-direction: column;
            justify-content: flex-start;
        }}

        .metric-centered .metric-label,
        .metric-centered .metric-value,
        .metric-centered .metric-sub {{
            text-align: center;
        }}

        .metric-centered {{
            justify-content: center;
        }}

        .metadata-centered .metric-label,
        .metadata-centered .light-grey-text {{
            text-align: center;
        }}

        .metadata-centered {{
            justify-content: center;
        }}

        .card-compact {{
            display: inline-block;
            width: auto;
            max-width: 100%;
        }}

        .metric-label {{
            font-size: 12px;
            color: {COLORS.muted_text};
            letter-spacing: 0.1px;
            margin-bottom: 4px;
        }}

        .metric-value {{
            font-size: 30px;
            font-weight: 800;
            line-height: 1.1;
            color: {COLORS.text};
        }}

        .metric-sub {{
            font-size: 12px;
            color: {COLORS.muted_text};
            margin-top: 3px;
        }}

        .light-grey-text {{
            color: {COLORS.light_grey_text};
        }}

        .section-title {{
            font-size: 18px;
            font-weight: 700;
            color: {COLORS.text};
            margin-bottom: 10px;
        }}

        .title-xl {{
            font-size: 30px;
            font-weight: 800;
            color: {COLORS.text};
            margin-bottom: 2px;
            text-align: center;
        }}

        .title-sub {{
            font-size: 13px;
            color: {COLORS.muted_text};
            margin-bottom: 12px;
            text-align: center;
        }}

        .chip {{
            display: inline-block;
            padding: 4px 10px;
            border-radius: 999px;
            font-size: 12px;
            font-weight: 600;
            margin-right: 6px;
        }}

        .chip-wide {{
            white-space: normal;
            line-height: 1.35;
            margin-top: 4px;
        }}

        .header-subtitle-wrap {{
            text-align: center;
            margin-bottom: 12px;
        }}

        .header-chip-row {{
            text-align: center;
            margin-bottom: 14px;
        }}

        .chip-neutral {{
            background: #F3F4F6;
            color: #374151;
        }}

        .chip-positive {{
            background: #ECFDF3;
            color: #166534;
        }}

        .chip-negative {{
            background: #FEF2F2;
            color: #991B1B;
        }}

        .chip-warning {{
            background: #FFFBEB;
            color: #92400E;
        }}

        .decision-panel {{
            border-left: 6px solid {COLORS.primary};
            background: {COLORS.card_bg};
            border-radius: 10px;
            box-shadow: 0 2px 8px rgba(17, 24, 39, 0.06);
            padding: 16px 18px;
            margin-top: 4px;
        }}

        .decision-title {{
            font-size: 18px;
            font-weight: 700;
            margin-bottom: 6px;
            color: {COLORS.light_grey_text};
        }}

        .decision-summary {{
            font-size: 14px;
            margin-bottom: 8px;
            color: {COLORS.light_grey_text};
        }}

        .decision-details {{
            color: {COLORS.light_grey_text};
        }}

        .mono {{
            font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", "Courier New", monospace;
            font-size: 12px;
            color: {COLORS.muted_text};
        }}

        .stButton > button {{
            background-color: {COLORS.primary};
            color: #FFFFFF;
            border-radius: 8px;
            border: none;
            padding: 0.4rem 0.8rem;
            font-weight: 600;
        }}

        .stButton > button:hover {{
            background-color: {COLORS.primary_hover};
        }}

        [data-testid="stSidebar"] {{
            background: #FFFFFF;
            border-right: 1px solid #F3F4F6;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )
