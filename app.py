"""Synthetic User Generation Platform.  Run with:  streamlit run app.py"""

import altair as alt
import pandas as pd
import streamlit as st

import engine

APP = "Synthetic User Generation Platform"
ACC, BUDGETS = "#2d5be3", ["Low", "Medium", "High"]
RATING_COLORS = ["#c8553d", "#e08a5c", "#d9d9d2", "#7fa6d8", ACC]

st.set_page_config(page_title=APP, layout="wide", initial_sidebar_state="expanded")
st.markdown("""<style>
header[data-testid=stHeader], footer, #MainMenu {display:none}
.block-container {padding:1.6rem 2.2rem 3rem; max-width:1250px}
[data-testid=stSidebar] {background:#17212e; min-width:230px}
[data-testid=stSidebar] * {color:#c9d2de}
[data-testid=stSidebar] button * {color:#fff}
[data-testid=stSidebar] .brand {font-weight:650; font-size:15px; line-height:1.3; color:#fff; padding:6px 4px 14px}
[data-testid=stSidebar] .meta {font-size:12.5px; line-height:1.6; color:#8fa0b6}
[data-testid=stSidebar] [role=radiogroup] label {padding:6px 10px; border-radius:6px; width:100%}
[data-testid=stSidebar] [role=radiogroup] label:has(input:checked) {background:#2a3a52}
[data-testid=stSidebar] [role=radiogroup] label > div:first-child {display:none}
h1 {font-size:1.45rem !important; font-weight:650 !important; padding:0 !important}
h3 {font-size:1rem !important; font-weight:650 !important}
.facts {display:flex; gap:42px; margin:2px 0 22px; flex-wrap:wrap}
.facts div {font-size:12.5px; color:#667085}
.facts b {display:block; font-size:22px; color:#1c2430; font-weight:600}
.empty {max-width:440px; margin:90px auto 0; text-align:center; color:#667085}
.chip {display:inline-block; font-size:12px; background:#e6eaf2; border-radius:10px; padding:1px 9px; margin-right:4px}
[data-testid=stVerticalBlockBorderWrapper] {border-radius:6px}
</style>""", unsafe_allow_html=True)


@st.dialog("New experiment")
def new_experiment():
    product = st.text_input("Product", "Online Shopping App")
    a, b, c = st.columns(3)
    count = a.number_input("Users", 10, 500, 50, 10)
    exp_id = b.number_input("Experiment ID", 1, value=101)
    seed = c.number_input("Seed", 0, value=0, help="0 gives different users every run. "
                                                    "Use the same seed to get the same users again.")
    st.caption("Running replaces the current panel.")
    if st.button("Generate panel", type="primary", width="stretch"):
        with st.spinner("Generating users and collecting ratings..."):
            engine.run_experiment(int(exp_id), product.strip() or "Online Shopping App",
                                  int(count), int(seed))
        st.rerun()


# ------------------------------------------------------------------ charts
def bar_chart(df):
    base = alt.Chart(df).encode(y=alt.Y("feature:N", sort="-x", title=None, axis=alt.Axis(labelLimit=200)))
    bars = base.mark_bar(color=ACC, size=16, cornerRadiusEnd=3).encode(
        x=alt.X("avg:Q", scale=alt.Scale(domain=[0, 5]), title="Average rating (1 to 5)"))
    return (bars + base.mark_text(align="left", dx=5, fontWeight=600).encode(
        x="avg:Q", text=alt.Text("avg:Q", format=".2f"))).properties(height=40 * len(df) + 40)


def spread_chart(df):
    return alt.Chart(df).mark_bar(size=18).encode(
        y=alt.Y("feature:N", title=None, axis=alt.Axis(labelLimit=200)),
        x=alt.X("n:Q", stack="normalize", title="Share of ratings", axis=alt.Axis(format="%")),
        color=alt.Color("rating:O", title="Stars", scale=alt.Scale(domain=[1, 2, 3, 4, 5], range=RATING_COLORS)),
        tooltip=["feature", "rating", "n"]).properties(height=40 * df["feature"].nunique() + 60)


def heatmap(df, title, order=None):
    base = alt.Chart(df).encode(
        y=alt.Y("group:N", title=title, sort=order),
        x=alt.X("feature:N", title=None, axis=alt.Axis(orient="top", labelAngle=0)))
    rect = base.mark_rect(stroke="white", strokeWidth=2).encode(
        color=alt.Color("avg:Q", legend=None, scale=alt.Scale(domain=[1, 5], range=["#f4f6fa", ACC])))
    text = base.mark_text(fontWeight=600).encode(
        text=alt.Text("avg:Q", format=".2f"),
        color=alt.condition("datum.avg > 3.6", alt.value("white"), alt.value("#1c2430")))
    return (rect + text).properties(height=44 * df["group"].nunique() + 30)


def charts_block(s, with_budget=False):
    feats = pd.DataFrame(s["features"])
    left, right = st.columns(2)
    with left.container(border=True):
        st.markdown("### Average rating by feature")
        st.altair_chart(bar_chart(feats))
    with right.container(border=True):
        st.markdown("### How ratings were spread")
        st.altair_chart(spread_chart(pd.DataFrame(s["distribution"])))


# ------------------------------------------------------------------- pages
def overview(exp):
    st.title("Overview")
    s = engine.summary()
    feats = pd.DataFrame(s["features"]).sort_values("avg", ascending=False)
    st.markdown(f"""<div class="facts"><div><b>{s['overall']['users']}</b>users</div>
        <div><b>{s['overall']['avg']:.2f}</b>average rating</div>
        <div><b>{feats.iloc[0]['feature']}</b>highest rated</div>
        <div><b>{feats.iloc[-1]['feature']}</b>lowest rated</div></div>""", unsafe_allow_html=True)
    charts_block(s)
    with st.container(border=True):
        st.markdown("### Average rating by budget")
        st.altair_chart(heatmap(pd.DataFrame(s["by_budget"]), "Budget", BUDGETS))


def users_page(users):
    head, dl = st.columns([5, 1], vertical_alignment="center")
    head.title("Users")
    dl.download_button("Export CSV", users.assign(interests=users["interests"].str.join(", ")).to_csv(index=False),
                       "users.csv", "text/csv", width="stretch")
    q, b, o = st.columns([2, 1, 1])
    text = q.text_input("Search", placeholder="Name, city or ID", label_visibility="collapsed")
    budget = b.selectbox("Budget", ["Any budget"] + BUDGETS, label_visibility="collapsed")
    occ = o.selectbox("Occupation", ["Any occupation"] + sorted(users["occupation"].unique()),
                      label_visibility="collapsed")
    view = users
    if text:
        hay = (users["name"] + " " + users["city"] + " " + users["user_id"]).str.lower()
        view = view[hay.loc[view.index].str.contains(text.lower(), regex=False)]
    if budget != "Any budget":
        view = view[view["budget"] == budget]
    if occ != "Any occupation":
        view = view[view["occupation"] == occ]
    view = view.reset_index(drop=True)

    table, side = st.columns([2.2, 1])
    with table:
        st.caption(f"{len(view)} of {len(users)} users. Click a row to open the profile.")
        shown = view.drop(columns="interests").rename(columns={
            "user_id": "ID", "name": "Name", "age": "Age", "city": "City", "occupation": "Occupation",
            "budget": "Budget", "behavior": "Behaviour", "avg": "Avg rating"})
        event = st.dataframe(shown, hide_index=True, on_select="rerun", selection_mode="single-row",
                             height=560, column_config={"Avg rating": st.column_config.NumberColumn(format="%.1f")})
    with side.container(border=True):
        rows = event.selection.rows
        if not rows or rows[0] >= len(view):
            st.markdown("**No user selected**")
            st.caption("Pick a row to see their answer, ratings, psychology and shopping journey.")
            return
        u = engine.get_user(view.loc[rows[0], "user_id"])
        st.markdown(f"### {u['name']}")
        st.caption(f"{u['age']}, {u['occupation']} in {u['city']}")
        st.markdown("".join(f'<span class="chip">{t}</span>' for t in u["interests"] + [u["budget"] + " budget"]),
                    unsafe_allow_html=True)
        st.markdown(f"**{u['memory'][0]['question']}**")
        st.markdown(f"> {u['answer']}")
        st.markdown("**Feature ratings**")
        for r in u["ratings"]:
            st.markdown(f"{r['feature']}  \n{'★' * r['rating']}{'☆' * (5 - r['rating'])}")
        st.markdown("**Psychology**")
        st.markdown("  \n".join(f"{k.replace('_', ' ').capitalize()}: **{v}**" for k, v in u["psychology"].items()))
        st.markdown("**Shopping journey**")
        st.markdown("\n".join(f"{i}. {s}" for i, s in enumerate(u["journey"], 1)))


def segments_page(users):
    st.title("Segments")
    a, b, _ = st.columns([1, 1, 1])
    bud = a.multiselect("Budget", BUDGETS, placeholder="All budgets")
    occ = b.multiselect("Occupation", sorted(users["occupation"].unique()), placeholder="All occupations")
    s = engine.summary(bud, occ)
    if not s["features"]:
        st.warning("No users match these filters.")
        return
    st.caption(f"{s['overall']['users']} users, average rating {s['overall']['avg']}")
    charts_block(s)
    with st.container(border=True):
        st.markdown("### By occupation")
        st.altair_chart(heatmap(pd.DataFrame(s["by_occupation"]), "Occupation"))
    with st.container(border=True):
        st.markdown("### By behaviour")
        st.altair_chart(heatmap(pd.DataFrame(s["by_behavior"]), "Behaviour"))


# --------------------------------------------------------------------- app
exp = engine.get_experiment()
with st.sidebar:
    st.markdown(f'<div class="brand">{APP}</div>', unsafe_allow_html=True)
    page = st.radio("Page", ["Overview", "Users", "Segments"], label_visibility="collapsed")
    st.markdown("<br>" * 6, unsafe_allow_html=True)
    if exp:
        st.markdown(f'<div class="meta"><b>{exp["product"]}</b><br>Experiment {exp["experiment_id"]}<br>'
                    f'{exp["number_of_users"]} users<br>{exp["created_at"].replace("T", " ")}</div>',
                    unsafe_allow_html=True)
    if st.button("New experiment", type="primary", width="stretch"):
        new_experiment()

if not exp:
    st.markdown('<div class="empty"><h3>No panel yet</h3>Generate a group of synthetic customers, '
                'then see how they rate each product feature.</div>', unsafe_allow_html=True)
    st.stop()

users_df = pd.DataFrame(engine.list_users())
{"Overview": lambda: overview(exp), "Users": lambda: users_page(users_df),
 "Segments": lambda: segments_page(users_df)}[page]()
