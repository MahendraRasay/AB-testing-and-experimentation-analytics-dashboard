from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from ab_testing_platform.analytics.metrics import (
    calculate_conversion_trend,
    calculate_segment_metrics,
    calculate_variant_metrics,
)
from ab_testing_platform.analytics.statistical_tests import evaluate_experiment_significance
from ab_testing_platform.dashboard.components import (
    decision_panel,
    info_card,
    metric_card,
    mono_stat,
    page_header,
    section_header,
    stat_chip,
)
from ab_testing_platform.dashboard.theme import COLORS, apply_global_styles
from ab_testing_platform.database.mongodb_connection import get_database


st.set_page_config(page_title="A/B Testing Platform Dashboard", layout="wide")


@st.cache_data(ttl=120)
def load_events() -> pd.DataFrame:
    try:
        db = get_database()
        records = list(db["events"].find({}, {"_id": 0}))
        if records:
            df = pd.DataFrame(records)
            df["timestamp"] = pd.to_datetime(df["timestamp"])
            return df
    except Exception:
        pass

    csv_path = Path(__file__).resolve().parents[1] / "data" / "experiment_events.csv"
    if not csv_path.exists():
        return pd.DataFrame()
    df = pd.read_csv(csv_path)
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    return df


def pct(value: float) -> str:
    return f"{value * 100:.2f}%"


def _plot_style(fig: go.Figure) -> go.Figure:
    fig.update_layout(
        paper_bgcolor=COLORS.card_bg,
        plot_bgcolor=COLORS.card_bg,
        margin=dict(l=8, r=8, t=40, b=10),
        font=dict(family="Inter", color=COLORS.text),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        bargap=0.36,
        barcornerradius=8,
    )
    fig.update_xaxes(showgrid=False, linecolor="#E5E7EB", linewidth=1)
    fig.update_yaxes(showgrid=True, gridcolor="#F3F4F6", linecolor="#E5E7EB", linewidth=1)
    return fig


def _funnel_table(events_df: pd.DataFrame) -> pd.DataFrame:
    stage_order = ["page_view", "product_view", "add_to_cart", "purchase"]
    rows = []
    previous_count = None

    for stage in stage_order:
        stage_users = events_df.loc[events_df["event_type"] == stage, "user_id"].nunique()
        if previous_count in (None, 0):
            drop_off = 0.0
        else:
            drop_off = (previous_count - stage_users) / previous_count
        rows.append({"stage": stage, "users": stage_users, "drop_off_rate": drop_off})
        previous_count = stage_users

    return pd.DataFrame(rows)


def main() -> None:
    apply_global_styles()

    with st.sidebar:
        st.markdown("### Experimentation")
        selected_page = st.radio(
            "Navigation",
            [
                "Dashboard",
                "Experiments",
                "Segments",
                "Statistical Analysis",
                "Data Overview",
            ],
            index=0,
            label_visibility="collapsed",
        )
        st.markdown("---")
        st.caption("Active experiment")
        st.markdown("**Checkout Button Color Test**")

        st.caption("Filters")
        segment_choice = st.selectbox("Segment", ["country", "device"], index=1)
        variant_focus = st.selectbox("Variant Focus", ["All", "A", "B"], index=0)

    events_df = load_events()
    if events_df.empty:
        st.warning("No event data found. Run the data generator first.")
        return

    if variant_focus in ["A", "B"]:
        events_df = events_df[events_df["variant"] == variant_focus].copy()

    metrics = calculate_variant_metrics(events_df)
    stats = evaluate_experiment_significance(
        conversions_a=metrics["A"]["conversions"],
        visitors_a=metrics["A"]["visitors"],
        conversions_b=metrics["B"]["conversions"],
        visitors_b=metrics["B"]["visitors"],
    )
    trend_df = calculate_conversion_trend(events_df)

    total_users = int(events_df["user_id"].nunique())
    total_conversions = int(events_df.groupby("user_id")["converted"].max().sum())
    overall_conversion = (total_conversions / total_users) if total_users else 0.0

    page_header(
        "A/B Testing & Experimentation Analytics Platform",
        "Professional analytics dashboard for experiment interpretation and decision support.",
    )
    readiness_kind = "chip-positive" if stats["is_significant"] else "chip-warning"
    st.markdown(
        (
            '<div class="header-chip-row">'
            '<span class="chip chip-neutral">Live Data: MongoDB</span>'
            f'<span class="chip {readiness_kind}">Decision Ready</span>'
            '<span class="chip chip-neutral">95% Confidence</span>'
            "</div>"
        ),
        unsafe_allow_html=True,
    )

    if selected_page != "Dashboard":
        info_card(
            "Page Placeholder",
            f"{selected_page} currently routes to the main analytics dashboard view in this version.",
        )

    section_header("Experiment Overview")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        info_card(
            "Experiment Metadata",
            "Name: Checkout Button Color Test<br>"
            f"Sample Size: {total_users:,} users<br>"
            "Variant Split: 50 / 50<br>"
            "Status: Completed<br>"
            f"Start Time: {events_df['timestamp'].min()}<br>"
            f"Data Freshness: {events_df['timestamp'].max()}",
            compact=False,
            extra_class="overview-uniform metadata-centered",
        )
    with c2:
        metric_card(
            "Total Users",
            f"{total_users:,}",
            "All exposed users",
            extra_class="overview-uniform metric-centered",
        )
    with c3:
        metric_card(
            "Total Conversions",
            f"{total_conversions:,}",
            "Users with purchase conversion",
            extra_class="overview-uniform metric-centered",
        )
    with c4:
        metric_card(
            "Overall Conversion Rate",
            pct(overall_conversion),
            "Global baseline",
            extra_class="overview-uniform metric-centered",
        )

    section_header("Variant Comparison")
    v1, v2, v3 = st.columns([4, 4, 4])
    with v1:
        metric_card(
            "Variant A (Control)",
            pct(metrics["A"]["conversion_rate"]),
            f"Visitors: {metrics['A']['visitors']:,} | Conversions: {metrics['A']['conversions']:,}",
        )
    with v2:
        metric_card(
            "Variant B (Treatment)",
            pct(metrics["B"]["conversion_rate"]),
            f"Visitors: {metrics['B']['visitors']:,} | Conversions: {metrics['B']['conversions']:,}",
        )
    with v3:
        lift_value = metrics["summary"]["lift"]
        lift_prefix = "+" if lift_value >= 0 else ""
        lift_color_kind = "positive" if lift_value >= 0 else "negative"
        metric_card("Lift (B vs A)", f"{lift_prefix}{pct(lift_value)}", "Relative uplift against control")
        stat_chip("Positive Lift" if lift_value >= 0 else "Negative Lift", lift_color_kind)

    section_header("Conversion Funnel")
    funnel_df = _funnel_table(events_df)
    funnel_fig = px.bar(
        funnel_df,
        x="users",
        y="stage",
        orientation="h",
        text="users",
        color_discrete_sequence=[COLORS.primary],
        title="Event Funnel Progression",
    )
    funnel_fig.update_traces(textposition="outside")
    funnel_fig = _plot_style(funnel_fig)
    left_funnel, right_funnel = st.columns([8, 4])
    with left_funnel:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.plotly_chart(funnel_fig, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)
    with right_funnel:
        tmp = funnel_df.copy()
        tmp["drop_off_rate"] = tmp["drop_off_rate"].map(lambda x: f"{x * 100:.1f}%")
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.dataframe(tmp.rename(columns={"stage": "Stage", "users": "Users", "drop_off_rate": "Drop-off"}), use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    section_header("Statistical Significance Analysis")
    s1, s2, s3 = st.columns(3)
    with s1:
        metric_card("z-score", f"{stats['z_score']:.4f}", "Two-proportion z-test")
    with s2:
        metric_card("p-value", f"{stats['p_value']:.6f}", "Threshold: 0.05")
    with s3:
        metric_card("95% CI (B - A)", f"[{pct(stats['ci_lower'])}, {pct(stats['ci_upper'])}]", "Confidence interval")

    interpretation = "Statistically Significant" if stats["p_value"] < 0.05 else "Not Statistically Significant"
    if stats["p_value"] < 0.05:
        stat_chip(interpretation, "positive")
    else:
        stat_chip(interpretation, "warning")
    mono_stat("Decision Rule: p < 0.05 → significant; p ≥ 0.05 → not significant")

    section_header("Lift Visualization")
    lift_col1, lift_col2 = st.columns(2)

    rates_df = pd.DataFrame(
        {
            "variant": ["Variant A", "Variant B"],
            "conversion_rate": [metrics["A"]["conversion_rate"], metrics["B"]["conversion_rate"]],
        }
    )
    rates_fig = px.bar(
        rates_df,
        x="variant",
        y="conversion_rate",
        text_auto=".2%",
        title="Conversion Rate Comparison",
        color="variant",
        color_discrete_map={"Variant A": COLORS.primary, "Variant B": COLORS.variant_b},
    )
    rates_fig.update_yaxes(tickformat=".1%")
    rates_fig = _plot_style(rates_fig)
    with lift_col1:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.plotly_chart(rates_fig, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    lift_df = pd.DataFrame({"metric": ["Lift (B vs A)"], "lift": [metrics["summary"]["lift"]]})
    lift_fig = px.bar(
        lift_df,
        x="metric",
        y="lift",
        text_auto=".2%",
        title="Lift Percentage",
        color="lift",
        color_continuous_scale=[COLORS.danger, COLORS.warning, COLORS.success],
    )
    lift_fig.update_layout(coloraxis_showscale=False)
    lift_fig.update_yaxes(tickformat=".1%")
    lift_fig = _plot_style(lift_fig)
    with lift_col2:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.plotly_chart(lift_fig, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    section_header("Segment Analysis")
    segment_df = calculate_segment_metrics(events_df, segment_col=segment_choice)
    segment_long = segment_df.melt(
        id_vars=[segment_choice],
        value_vars=["conversion_a", "conversion_b"],
        var_name="variant_metric",
        value_name="conversion_rate",
    )
    segment_long["variant_metric"] = segment_long["variant_metric"].map(
        {"conversion_a": "Variant A", "conversion_b": "Variant B"}
    )
    seg_fig = px.bar(
        segment_long,
        x=segment_choice,
        y="conversion_rate",
        color="variant_metric",
        barmode="group",
        title=f"Conversion Rate by {segment_choice.title()}",
        color_discrete_map={"Variant A": COLORS.primary, "Variant B": COLORS.variant_b},
    )
    seg_fig.update_yaxes(tickformat=".1%")
    seg_fig = _plot_style(seg_fig)

    seg_lift_fig = px.bar(
        segment_df,
        x=segment_choice,
        y="lift",
        title=f"Lift by {segment_choice.title()}",
        color="lift",
        color_continuous_scale=[COLORS.danger, COLORS.warning, COLORS.success],
    )
    seg_lift_fig.update_layout(coloraxis_showscale=False)
    seg_lift_fig.update_yaxes(tickformat=".1%")
    seg_lift_fig = _plot_style(seg_lift_fig)

    seg_col1, seg_col2 = st.columns([7, 5])
    with seg_col1:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.plotly_chart(seg_fig, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)
    with seg_col2:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.plotly_chart(seg_lift_fig, use_container_width=True)
        seg_table = segment_df.copy()
        seg_table["conversion_a"] = seg_table["conversion_a"].map(lambda v: f"{v * 100:.2f}%")
        seg_table["conversion_b"] = seg_table["conversion_b"].map(lambda v: f"{v * 100:.2f}%")
        seg_table["lift"] = seg_table["lift"].map(lambda v: f"{v * 100:.2f}%")
        st.dataframe(seg_table, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    section_header("Timeline Trends")
    timeline_choice = st.selectbox("Timeline Metric", ["conversion_rate", "conversions", "visitors"], index=0)
    timeline_fig = px.line(
        trend_df,
        x="date",
        y=timeline_choice,
        color="variant",
        title=f"{timeline_choice.replace('_', ' ').title()} Over Time",
        color_discrete_map={"A": COLORS.primary, "B": COLORS.variant_b},
    )
    if timeline_choice == "conversion_rate":
        timeline_fig.update_yaxes(tickformat=".1%")
    timeline_fig = _plot_style(timeline_fig)
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.plotly_chart(timeline_fig, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

    section_header("Experiment Decision Panel")
    rate_a = metrics["summary"]["conversion_rate_a"]
    rate_b = metrics["summary"]["conversion_rate_b"]
    if stats["is_significant"] and rate_b > rate_a:
        outcome_title = "Winner: Variant B"
        outcome_summary = (
            f"Variant B outperforms Variant A with statistical significance. Lift: {pct(metrics['summary']['lift'])}."
        )
    else:
        outcome_title = "No Statistically Significant Winner"
        outcome_summary = "Current experiment result is inconclusive at the 95% confidence level."

    outcome_details = (
        f"p-value={stats['p_value']:.6f} | z-score={stats['z_score']:.4f} | "
        f"95% CI=[{pct(stats['ci_lower'])}, {pct(stats['ci_upper'])}]"
    )
    decision_panel(outcome_title, outcome_summary, outcome_details)

if __name__ == "__main__":
    main()
