"""DeliverAI local review desk. Run from the project root with Streamlit."""
from pathlib import Path
from html import escape
import calendar
from base64 import b64encode
import logging

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from evidence import assess, final, history, manifest, table

BLUE, GREEN, ORANGE = "#1a4be0", "#08765e", "#b64819"
PAGES = ["Overview", "Assess order", "Model analytics", "Methodology"]
ICONS = [
    "M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z",
    "M3 7l9-5 9 5v10l-9 5-9-5zM3 7l9 5 9-5M12 12v10M8 4.5l9 5",
    "M3 3v18h18M8 16v-4M13 16V5M18 16V9",
    "M12 6Q7 3 2 5v14q5-2 10 1 5-3 10-1V5q-5-2-10 1v14",
    "M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0M8 12l3 3 5-6",
    "M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0M12 7v6m0 3v.1",
    "M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0M12 7v5l4 2",
]
STATES = dict(zip("AC AL AM AP BA CE DF ES GO MA MG MS MT PA PB PE PI PR RJ RN RO RR RS SC SE SP TO".split(),
    "Acre|Alagoas|Amazonas|Amapá|Bahia|Ceará|Federal District|Espírito Santo|Goiás|Maranhão|Minas Gerais|Mato Grosso do Sul|Mato Grosso|Pará|Paraíba|Pernambuco|Piauí|Paraná|Rio de Janeiro|Rio Grande do Norte|Rondônia|Roraima|Rio Grande do Sul|Santa Catarina|Sergipe|São Paulo|Tocantins".split("|"), strict=True))
DAYS = list(calendar.day_name)
WINDOWS = ["2017", "Jan – Jun 2017", "Jul – Dec 2017", "All dates", "2016 (partial)", "2018 (partial)"]


def graphic(svg, cls, width):
    data = b64encode(svg.encode()).decode()
    return f'<img alt="" class="{cls}" width="{width}" src="data:image/svg+xml;base64,{data}">'


def icon(i, color="#455169", size=18):
    return graphic(f'<svg xmlns="http://www.w3.org/2000/svg" aria-hidden="true" width="{size}" height="{size}" viewBox="0 0 24 24" stroke="{color}" fill="none" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="{ICONS[i]}"/></svg>', 'symbol', size)


def navigation():
    page = st.query_params.get("page", PAGES[0])
    if page not in PAGES:
        page = PAGES[0]
    links = ""
    for i, name in enumerate(PAGES):
        active = 'aria-current="page"' if page == name else ""
        links += f'<a target="_self" href="?page={name.replace(" ", "+")}" {active}>{icon(i)}{name}</a>'
    st.html(f'<nav class="desk"><strong>{icon(1, BLUE, 32)}DeliverAI</strong>{links}<small>Olist &nbsp; / &nbsp; Brazil</small></nav>')
    return page


def title(name, detail):
    st.html(f'<h1>{name}</h1><div class="sub">{detail}</div>')


def panel(name):
    return st.container(key="panel_" + name)


def heading(name, detail=""):
    st.html(f'<h2>{name}</h2><div class="hint">{detail}</div>')


def trace(series, color):
    if series is None or len(series) < 3:
        return ""
    spread = series.max() - series.min()
    points = " ".join(f"{i*96/(len(series)-1):.2f},{30-26*(v-series.min())/(spread or 1):.2f}"
                      for i, v in enumerate(series))
    return graphic(f'<svg xmlns="http://www.w3.org/2000/svg" aria-hidden="true" class="trace" viewBox="-2 0 100 36"><polygon points="0,35 {points} 96,35" fill="{color}" opacity=".07"/><polyline points="{points}" stroke="{color}" stroke-width="2" stroke-linejoin="round" fill="none"/></svg>', 'trace', 90)


def summary(items):
    cells = ""
    for label, number, note, i, color, series in items:
        cells += f'<div class="stat"><div class="label">{icon(i,color)}{label}</div><div class="num">{number}</div>{trace(series,color)}<div class="hint">{note}</div></div>'
    st.html(f'<div class="summary">{cells}</div>')


def plot(fig, height=285, percent=False):
    fig.update_layout(height=height, margin=dict(t=12, r=14, b=8, l=0),
                      font=dict(family="Source Sans Pro, sans-serif", size=13, color="#535f75"),
                      plot_bgcolor="white", paper_bgcolor="white", showlegend=False,
                      hoverlabel=dict(bgcolor="white", font_size=14), dragmode=False)
    fig.update_xaxes(showgrid=False, fixedrange=True, automargin=True, nticks=5)
    fig.update_yaxes(gridcolor="#e6eaf1", zeroline=False, fixedrange=True,
                     automargin=True, rangemode="tozero", tickformat=".1%" if percent else ",~g")
    st.plotly_chart(fig, theme=None, width="stretch", config={"displayModeBar": False, "responsive": True})


def rank(df, field, label):
    groups = df.groupby(field).late.agg(["size", "sum", "mean"]).nlargest(6, "size")
    rows = ""
    for group, row in groups.iterrows():
        width = row["size"] / groups["size"].max() * 100
        name = STATES.get(group, group) if field == "customer_state" else group
        rows += f'<tr><td>{escape(name)}</td><td class="metercol"><span class="meter"><i style="width:{width:.2f}%"></i></span></td><td>{row["size"]:,.0f}</td><td>{row["mean"]:.2%}</td></tr>'
    st.html(f'<table class="ledger" aria-label="Orders by {label}"><thead><tr><th>{label}</th><th class="metercol" aria-label="Relative order volume"></th><th>Orders</th><th>Late</th></tr></thead><tbody>{rows}</tbody></table>')


def development():
    return history(meta["hashes"][r"data\processed\development_eda.parquet"])


def reset():
    st.session_state.update(window="2017", region="All states",
                            product="All categories", measure="Orders")


def dashboard():
    d = development()
    title("Delivery overview", "Completed Olist orders in Brazil · Historical development data")
    a, b, c, e = st.columns([1, 1.25, 1.35, .55], vertical_alignment="bottom")
    window = a.selectbox("Purchase period", WINDOWS, key="window")
    region = b.selectbox("Destination", ["All states", *sorted(d.customer_state.unique())],
                         format_func=lambda x: f"{x} · {STATES[x]}" if x in STATES else x, key="region")
    product = c.selectbox("Product category", ["All categories", *sorted(d.category.unique())], key="product")
    e.button("Reset", on_click=reset, width="stretch")
    if window != "All dates":
        d = d[d.day.dt.year == int(window[:4] if window[:4].isdigit() else window[-4:])]
        if window.startswith("Jan"):
            d = d[d.day.dt.month <= 6]
        if window.startswith("Jul"):
            d = d[d.day.dt.month > 6]
    if region in STATES:
        d = d[d.customer_state == region]
    if product != "All categories":
        d = d[d.category == product]
    if d.empty:
        st.info("No completed orders match these filters. Reset the filters or choose a wider period.")
        return
    if window in WINDOWS[3:]:
        st.caption("Coverage runs from 15 Sep 2016 to 8 Feb 2018 with gaps. Only deliveries recorded before 12 Feb 2018 qualify, so recent purchases favor quick deliveries.")
    if len(d) < 100:
        st.caption("Small sample. Individual orders can substantially change these rates.")
    m = d.groupby(d.day.dt.to_period("M"))
    rates = m.late.mean()
    late = d.late.sum()
    summary([
        ("Orders", f"{len(d):,}", "Completed deliveries", 1, BLUE, m.size()),
        ("On time", f"{1-d.late.mean():.2%}", f"{len(d)-late:,} orders", 4, GREEN, 1-rates),
        ("Late", f"{d.late.mean():.2%}", f"{late:,} orders", 5, ORANGE, rates),
        ("Median transit", f"{d.delivery_days.median():g} d", "Purchase to receipt", 6, BLUE, m.delivery_days.median())
    ])
    left, right = st.columns([1.55, 1])
    with left, panel("trend"):
        heading("Delivery trend", "By purchase week · Monday start")
        metric = st.segmented_control("Trend measure", ["Orders", "Late rate", "Median days"], default="Orders",
                                      selection_mode="single", label_visibility="collapsed", key="measure", required=True)
        weekly = d.resample("W-MON", on="day", closed="left", label="left").agg(
            n=("late", "size"), rate=("late", "mean"), days=("delivery_days", "median"))
        y = weekly[{"Orders":"n", "Late rate":"rate", "Median days":"days"}[metric]].where(weekly.n > 0)
        color = ORANGE if metric == "Late rate" else BLUE
        fig = go.Figure(go.Scatter(x=weekly.index, y=y, mode="lines+markers", marker_size=5,
            line=dict(color=color, width=2.4), fill="tozeroy" if y.notna().all() else None,
            fillcolor="rgba(26,75,224,.08)" if color == BLUE else "rgba(182,72,25,.08)",
            customdata=weekly.to_numpy(), hovertemplate="%{x|%d %b %Y}<br>%{customdata[0]:,.0f} orders<br>%{customdata[1]:.2%} late<br>Median %{customdata[2]:g} days<extra></extra>"))
        fig.update_xaxes(tickformat="%b\n%Y" if len(weekly) > 10 else "%d %b\n%Y")
        plot(fig, 264, metric == "Late rate")
    with right, panel("states"):
        heading("Destinations", "Leading states by order volume")
        rank(d, "customer_state", "State")
    left, right = st.columns([1.55, 1])
    with left, panel("categories"):
        heading("Product categories", "Leading categories by order volume · One dominant category per order")
        rank(d, "category", "Category")
    with right, panel("weekday"):
        heading("Late rate by weekday", "Based on purchase day")
        g = d.groupby("weekday").late.agg(["mean", "size"])
        plot(go.Figure(go.Bar(x=[DAYS[i][:3] for i in g.index], y=g["mean"], marker_color=BLUE,
                 customdata=g["size"], hovertemplate="%{x} · %{y:.2%} late<br>%{customdata:,} orders<extra></extra>")), 265, True)
    st.caption("Late means delivery after the original promised calendar day. Summary lines show months with orders. Boundary weeks can be partial. Gaps indicate weeks without matching orders.")
    with st.expander("View weekly figures and all groups"):
        st.write("Purchase week starting Monday")
        st.dataframe(weekly.rename(columns={"n":"Orders", "rate":"Late share", "days":"Median days"}))
        st.write("Purchase weekday")
        st.table(g.rename(index=dict(enumerate(DAYS)), columns={"mean":"Late share", "size":"Orders"}).style.format({"Late share":"{:.2%}", "Orders":"{:,}"}))
        for field in ["customer_state", "category"]:
            st.dataframe(d.groupby(field).late.agg(Orders="size", Late="sum", Late_share="mean").sort_values("Orders", ascending=False))


def assessment():
    title("Assess an order", "Use the delivery promise shown at checkout, before any shipping updates.")
    schema = meta["schema"]
    a, b = st.columns(2)
    with a, panel("checkout"):
        heading("Checkout details")
        state = st.selectbox("Destination state", schema["customer_state"]["values"], index=None,
                             format_func=lambda s: f"{s} · {STATES[s]}", placeholder="Choose a state")
        day = st.selectbox("Purchase weekday", range(7), index=None, format_func=DAYS.__getitem__, placeholder="Choose a day")
        rule = schema["promised_days"]
        lead = st.text_input("Calendar days from purchase to promised delivery",
                             placeholder=f"{rule['min']} to {rule['max']} days")
        submitted = st.button("Assess order", type="primary", width="stretch")
    with b, panel("result"):
        heading("Delivery risk", f'Logistic regression · {meta["version"]}')
        if submitted:
            try:
                result = assess(state, day, lead)
            except ValueError as error:
                st.warning(str(error))
                return
            flag = bool(result.alert)
            label = "Flagged for review" if flag else "Below review threshold"
            color = ORANGE if flag else GREEN
            st.html(f'<div class="rule" role="status" aria-live="polite"><div class="hint">Risk score</div><div class="score">{result.risk_score:.6f}</div><strong style="color:{color}">{label}</strong></div>')
            st.write(f"{STATES[state]} · {DAYS[day]} · {lead.strip().lstrip('0') or '0'} calendar days")
            st.write("Verify the original promise and check shipping records before acting." if flag else
                     "A delay is still possible. Check the shipping record if you have concerns.")
        else:
            st.write("Enter all three fields and assess the order to see its score.")
        st.caption(f'The model flags scores at or above {meta["threshold"]:.6f}. It applies the full cutoff before rounding. A score ranks risk and cannot tell you the probability of a delay.')
    with panel("meaning"):
        heading("How to read a flag")
        h = final()
        st.write(f'Of {h["alerts"]:,} alerts in the final holdout, {h["fp"]:,} were on-time orders. The model missed {h["fn"]:,} late orders. No messages are sent.')
        st.caption("Destination had the strongest influence on validation rankings overall. This group finding cannot explain the cause of an individual delay.")


def analytics():
    h = final()
    title("Model analytics", f'Logistic regression · {meta["version"]} · {meta["train_n"]:,} training orders')
    heading("Final holdout", f'12 Feb – 27 May 2018 · {h["n"]:,} eligible orders · {h["prevalence"]:.2%} late')
    summary([(label, f"{h[key]:.4f}", note, 2, BLUE, None) for label, key, note in [
        ("Avg. precision", "ap", "Ranking quality"), ("ROC AUC", "roc_auc", "Class separation"),
        ("Precision", "precision", "Late among alerts"), ("Recall", "recall", "Late orders found")]])
    a, b = st.columns(2)
    with a, panel("matrix"):
        heading("Confusion matrix", f'Frozen cutoff ≥ {meta["threshold"]:.6f}')
        st.html(f'<table class="ledger"><tr><th>Actual</th><th>No alert</th><th>Alert</th></tr><tr><td>On time</td><td>{h["tn"]:,}</td><td>{h["fp"]:,}</td></tr><tr><td>Late</td><td>{h["fn"]:,}</td><td>{h["tp"]:,}</td></tr></table>')
        st.caption(f'Accuracy {h["accuracy"]:.2%} · F1 {h["f1"]:.4f} · Brier error {h["brier"]:.4f}')
    with b, panel("caution"):
        heading("Limits of the score")
        st.write(f'{h["fp"]:,} false alerts and {h["fn"]:,} missed delays make automated action unsafe. All ten score groups underestimated observed lateness. Recall also varied sharply across states.')
        st.caption("Use for academic review only. The holdout was evaluated once.")
    for col, key, x, y, label, xl, yl in [
        (a, "roc", "fpr", "tpr", "ROC curve", "False positive rate", "True positive rate"),
        (b, "pr", "recall", "precision", "Precision–recall curve", "Recall", "Precision")]:
        with col, panel(key):
            heading(label, "Dashed line shows chance ranking" if key=="roc" else "Dashed line shows the observed late share")
            frame = table(key)
            fig = go.Figure(go.Scatter(x=frame[x], y=frame[y], mode="lines", line_color=BLUE))
            fig.add_scatter(x=[0,1], y=[0,1] if key=="roc" else [h["prevalence"]]*2,
                            line=dict(dash="dot", color="#68748a"), mode="lines", hoverinfo="skip")
            fig.update_xaxes(title=xl, range=[0,1], tickformat=".0%")
            fig.update_yaxes(title=yl, range=[0,1.02])
            plot(fig, 265, True)
    with panel("selection"):
        heading("Development validation", "14 configurations · Mean across three chronological folds")
        st.write("Unweighted logistic regression (lr1) led on average precision (AP) and ROC AUC. Weighted logistic regression nearly tied on AP but had lower recall and higher Brier error.")
        frame = table("search").sort_values("ap", ascending=False)
        st.dataframe(frame.rename(columns={"family":"Family","code":"Run","ap":"AP","ap_sd":"AP SD","auc":"ROC AUC","fit_s":"Fit (s)"}), hide_index=True, height=340)
        st.caption("SD measures variation across folds. Each run uses its own pooled validation F1 cutoff. A w suffix indicates class weighting. The late share changed between periods, so AP cannot be compared directly across cohorts.")
    with panel("importance"):
        heading("Feature importance", "Mean loss in validation AP after shuffling each feature eight times per fold")
        names = {"customer_state":"Destination state", "promised_days":"Promised days", "weekday":"Purchase weekday"}
        g = table("importance").sort_values("mean")
        plot(go.Figure(go.Bar(y=g.field.map(names), x=g["mean"], orientation="h", marker_color=BLUE,
                             text=g["mean"].map("{:.5f}".format), textposition="outside", cliponaxis=False)).update_xaxes(range=[0,g["mean"].max()*1.4]), 188)
        st.write(" · ".join(f"{names[r.field]} {r.mean:.5f}" for r in g.iloc[::-1].itertuples()))
        st.caption("Shuffling breaks associations and can create unusual combinations. These are global model dependencies, with no causal or individual interpretation.")


def methodology():
    title("Methodology", "Can checkout details help identify completed orders that will arrive late?")
    for i, (topic, body) in enumerate([
        ("Source and outcome", "Olist’s Brazilian E-Commerce Public Dataset contains 99,441 orders across nine related tables. Each completed order contributes one outcome. Receipt after the promised calendar day counts as late. Same-day receipt counts as on time."),
        ("Preparing the history", "We checked key uniqueness, aggregated item and seller information by order and validated joins. We excluded missing or inconsistent dates and incomplete deliveries. The overview includes 49,791 development orders delivered before 12 February 2018. Categories reflect the most frequent item category. Geography and products describe historical groups."),
        ("Checkout features", "The model uses the original destination state, purchase weekday and calendar days until the original delivery promise. We assume the archive preserves those checkout values. Later revisions would compromise that assumption. Reviews, tracking events and actual delivery dates never enter the score."),
        ("Training and selection", "We compared dummy, logistic regression, decision tree, forest and boosting models across three forward validation windows. We required observed receipts and a purchase gap of more than 45 days to reduce bias toward rapid deliveries. Each fold learned its own imputation and encoding. Logistic regression standardizes promised days and uses one-hot state and weekday indicators."),
        ("Testing the decision", "We prioritized average precision for rare delays and chose the cutoff that maximized pooled validation F1. The final fit used eligible development data. The model and cutoff were fixed before the February–May 2018 test. We required delivery by 31 August 2018, a provisional observation boundary. This app reads saved test summaries only."),
        ("Responsible use", "Historical Brazilian orders may differ from current shipments. Missing deliveries, changing late rates and regional disparities limit generalization. Do not penalize destinations, send automated warnings or enter personal information. The local prototype has had no operator usability study.")
    ]):
        with panel(f"method{i}"):
            heading(topic)
            st.write(body)
            if i == 0:
                st.markdown("[Olist data on Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)")


st.set_page_config(page_title="DeliverAI · Delivery analytics", layout="wide")
st.html(Path(__file__).with_name("style.css"))
page = navigation()
try:
    meta = manifest()
    with st.spinner("Reading verified project files…"):
        dict(zip(PAGES, [dashboard, assessment, analytics, methodology])).get(page, dashboard)()
except Exception:
    logging.exception("Unable to render DeliverAI")
    st.error("This view is unavailable. Check the trusted local project files and pinned environment, then reload. See the startup guide in 7. Prototype.")

