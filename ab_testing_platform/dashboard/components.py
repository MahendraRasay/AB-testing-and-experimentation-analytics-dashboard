import streamlit as st


def page_header(title: str, subtitle: str) -> None:
    st.markdown(f'<div class="title-xl">{title}</div>', unsafe_allow_html=True)
    st.markdown(
        f'<div class="header-subtitle-wrap"><span class="chip chip-positive chip-wide">{subtitle}</span></div>',
        unsafe_allow_html=True,
    )


def section_header(title: str) -> None:
    st.markdown(f'<div class="section-title">{title}</div>', unsafe_allow_html=True)


def metric_card(label: str, value: str, subtext: str = "", extra_class: str = "") -> None:
    card_class = "card" if not extra_class else f"card {extra_class}"
    st.markdown(
        f'''
        <div class="{card_class}">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            <div class="metric-sub">{subtext}</div>
        </div>
        ''',
        unsafe_allow_html=True,
    )


def info_card(title: str, body: str, compact: bool = False, extra_class: str = "") -> None:
    card_class = "card card-compact" if compact else "card"
    if extra_class:
        card_class = f"{card_class} {extra_class}"
    st.markdown(
        f'''
        <div class="{card_class}">
            <div class="metric-label">{title}</div>
            <div class="light-grey-text" style="font-size:13px;">{body}</div>
        </div>
        ''',
        unsafe_allow_html=True,
    )


def stat_chip(text: str, kind: str = "neutral") -> None:
    klass = {
        "neutral": "chip-neutral",
        "positive": "chip-positive",
        "negative": "chip-negative",
        "warning": "chip-warning",
    }.get(kind, "chip-neutral")
    st.markdown(f'<span class="chip {klass}">{text}</span>', unsafe_allow_html=True)


def mono_stat(text: str) -> None:
    st.markdown(f'<div class="mono">{text}</div>', unsafe_allow_html=True)


def decision_panel(title: str, summary: str, details: str) -> None:
    st.markdown(
        f'''
        <div class="decision-panel">
            <div class="decision-title">{title}</div>
            <div class="decision-summary">{summary}</div>
            <div class="mono decision-details">{details}</div>
        </div>
        ''',
        unsafe_allow_html=True,
    )
