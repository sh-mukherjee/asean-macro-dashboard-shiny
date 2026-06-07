import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from global_macro_data import gmd
from shiny import App, render, ui, reactive
import shinyswatch

# ==========================================
# 1. DATA ACQUISITION & ADVANCED CLEANING
# ==========================================
# Target the 11 Southeast Asian nations (ASEAN Focus)
asean_iso3 = ["BRN", "KHM", "IDN", "LAO", "MYS", "MMR", "PHL", "SGP", "THA", "TLS", "VNM"]
df_raw = gmd(version="current", country=asean_iso3, fast=True)

# Parse formats and sanitize extreme inflation noise
df = df_raw[df_raw["year"] >= 1970].copy()
df["year"] = df["year"].astype(int)
df["countryname"] = df["countryname"].astype(str)

if "infl" in df.columns:
    df.loc[df["infl"] > 1000, "infl"] = np.nan

# Extract dynamic lists for UI input bindings
country_list = sorted(df["countryname"].dropna().unique().tolist())
income_groups = sorted(df["income_group"].dropna().unique().tolist())
default_countries = [c for c in ["Indonesia", "Malaysia", "Singapore", "Thailand", "Philippines", "Vietnam"] if c in country_list]

if not default_countries:
    default_countries = country_list[:4]

# ==========================================
# 2. USER INTERFACE (UI) STRUCTURAL DESIGN
# ==========================================
app_ui = ui.page_navbar(

    # TAB 1: MARKET OPPORTUNITY RADAR
    ui.nav_panel(
        "Market Opportunity Radar",
        ui.layout_sidebar(
            ui.sidebar(
                ui.markdown("### Radar Controls"),
                ui.input_checkbox_group(
                    "t1_income_group", 
                    "Income Tier Filtering:", 
                    choices=income_groups, 
                    selected=income_groups
                ),
                ui.input_switch(
                    "t1_currency_norm", 
                    "Currency Normalization (USD Value View)", 
                    value=False
                ),
                title="Tab Optimization Settings", open="desktop"
            ),
            ui.layout_columns(
                ui.card(
                    ui.card_header("The Consumer Engine Bubble Scatter Plot (Velocity Track)"),
                    ui.output_ui("plot_consumer_bubble")
                ),
                ui.card(
                    ui.card_header("Growth vs. Share Structural Framework Consumption Chart"),
                    ui.output_ui("plot_growth_share")
                ),
                col_widths=[12, 12]
            )
        )
    ),

    # TAB 2: SOVEREIGN RISK & FISCAL HEALTH
    ui.nav_panel(
        "Sovereign Risk & Fiscal Health",
        ui.layout_sidebar(
            ui.sidebar(
                ui.markdown("### Risk Infrastructure Controls"),
                ui.input_switch(
                    "t2_risk_warning", 
                    "Enable Critical Debt Visual Override", 
                    value=True
                ),
                ui.input_numeric(
                    "t2_threshold", 
                    "Sovereign Debt Limit Threshold (% of GDP):", 
                    value=60, 
                    min=10, 
                    max=200
                ),
                title="Sovereign Risk Parameters", open="desktop"
            ),
            ui.layout_columns(
                ui.card(
                    ui.card_header("The 'Twin Deficits' Strategic Quadrant Map Matrix"),
                    ui.output_ui("plot_twin_deficits")
                ),
                ui.card(
                    ui.card_header("Fiscal Scissors Clustered Profile & Long-Term Debt Overlay"),
                    ui.output_ui("plot_fiscal_scissors")
                ),
                col_widths=[6, 6]
            )
        )
    ),

    # TAB 3: YIELD & FX TRANSMISSION
    ui.nav_panel(
        "Yield & FX Transmission",
        ui.layout_sidebar(
            ui.sidebar(
                ui.markdown("### Transmission Parameters"),
                ui.input_select(
                    "t3_base_year", 
                    "Base Crisis Calibration Event Year (REER):", 
                    choices=[1997, 2008, 2015, 2020], 
                    selected="2015"
                ),
                ui.input_checkbox(
                    "t3_asean_bench", 
                    "Overlay Baseline ASEAN Average Index Curve", 
                    value=True
                ),
                title="FX & Allocation Tuning", open="desktop"
            ),
            ui.layout_columns(
                ui.card(
                    ui.card_header("The Carry Trade Operational Risk / Reward Model"),
                    ui.output_ui("plot_carry_trade")
                ),
                ui.card(
                    ui.card_header("REER vs. Nominal FX Spot Structuring Divergence Vector"),
                    ui.output_ui("plot_reer_fx_divergence")
                ),
                col_widths=[12, 12]
            )
        )
    ),

    # TAB 4: COST OF CAPITAL & INFLATION
    ui.nav_panel(
        "Cost of Capital & Inflation",
        ui.layout_sidebar(
            ui.sidebar(
                ui.markdown("### Target Asset Selection"),
                ui.input_radio_buttons(
                    "t4_asset_class", 
                    "Primary Target Index:", 
                    choices={"CPI": "Consumer Metrics (CPI Index)", "HPI": "Real Estate Metrics (HPI Index)"}
                ),
                ui.input_select(
                    "t4_smoothing", 
                    "Smoothing Filter Pipeline:", 
                    choices={"1": "Raw Volatility Series", "3": "3-Year Moving Average", "5": "5-Year Moving Average"}, 
                    selected="1"
                ),
                title="Inflation Noise Minimizer", open="desktop"
            ),
            ui.layout_columns(
                ui.card(
                    ui.card_header("Asset Bubble / Decoupling Performance Tracker"),
                    ui.output_ui("plot_asset_bubble")
                ),
                ui.card(
                    ui.card_header("Monetary Transmission Yield Curve Term Snapshot"),
                    ui.output_ui("plot_yield_curve")
                ),
                col_widths=[12, 12]
            )
        )
    ),
        # Dynamic modern theme applied globally
    theme=shinyswatch.theme.flatly,
    title="ASEAN Macroeconomic Analytics Radar",
    
    # GLOBAL CONTROLS (Top Banner Framework)
    header=ui.card(
        ui.layout_columns(
            ui.input_selectize(
                "global_countries", 
                "Global Country Horizon Scope:", 
                choices=country_list, 
                selected=default_countries, 
                multiple=True
            ),
            ui.input_slider(
                "global_years", 
                "Global Chronological Framework Timeline:", 
                min=1970, 
                max=int(df["year"].max()), 
                value=[1995, int(df["year"].max())], 
                sep="", 
                animate=True
            ),
            col_widths=[5, 7]
        ),
        style="margin-bottom: 25px; border-bottom: 2px solid #e2e8f0; background: #f8fafc; padding: 12px;"
    ),

)

# ==========================================
# 3. REACTIVE SERVER ARCHITECTURE
# ==========================================
def server(input, output, session):
    
    # Core Global Reactive Calculator filtering downstream nodes
    @reactive.calc
    def global_filtered_df():
        countries = input.global_countries()
        years = input.global_years()
        if not countries:
            return df[df["year"].between(years[0], years[1])]
        return df[df["countryname"].isin(countries) & df["year"].between(years[0], years[1])]

    # --- TAB 1 PLOTTING ENGINE ---
    @render.ui
    def plot_consumer_bubble():
        d = global_filtered_df()
        d = d[d["income_group"].isin(input.t1_income_group())].sort_values("year")
        if d.empty: return go.Figure()
        
        fig = px.scatter(
            d, x="hcons_GDP", y="rGDP_pc_USD", size="pop", color="countryname",
            hover_name="countryname", animation_frame="year",
            range_x=[d["hcons_GDP"].min()*0.85, d["hcons_GDP"].max()*1.15],
            range_y=[d["rGDP_pc_USD"].min()*0.85, d["rGDP_pc_USD"].max()*1.15],
            labels={"hcons_GDP": "Private Consumption (% of GDP)", "rGDP_pc_USD": "Real GDP per Capita (USD)"},
            template="plotly_white"
        )
        return fig

    @render.ui
    def plot_growth_share():
        d = global_filtered_df().sort_values(["countryname", "year"])
        if d.empty: return go.Figure()
        
        fig = make_subplots(rows=1, cols=2, subplot_titles=("Aggregated Private Consumption Velocity", "Internal Framework: Private vs Gov"))
        
        for country in d["countryname"].unique():
            sub = d[d["countryname"] == country]
            val = (sub["cons"] / sub["USDfx"].replace(0, np.nan)) if input.t1_currency_norm() else sub["cons"]
            fig.add_trace(go.Scatter(x=sub["year"], y=val, mode='lines', name=f"{country} Cons"), row=1, col=1)
            
        primary = input.global_countries()[0] if input.global_countries() else d["countryname"].iloc[0]
        sub_p = d[d["countryname"] == primary]
        fig.add_trace(go.Scatter(x=sub_p["year"], y=sub_p["hcons_GDP"], fill='tozeroy', name="Private Share (% GDP)"), row=1, col=2)
        fig.add_trace(go.Scatter(x=sub_p["year"], y=sub_p["gcons_GDP"], fill='tonexty', name="Gov Share (% GDP)"), row=1, col=2)
        
        fig.update_layout(template="plotly_white", height=450)
        return fig

    # --- TAB 2 PLOTTING ENGINE ---
    @render.ui
    def plot_twin_deficits():
        d = global_filtered_df()
        if d.empty: return go.Figure()
        
        thresh = input.t2_threshold()
        warn = input.t2_risk_warning()
        
        d["Risk_Profile"] = "Standard Horizon Profile"
        if warn:
            d.loc[d["govdebt_GDP"] > thresh, "Risk_Profile"] = "CRITICAL: Sovereign Risk Boundary Crossed"
            
        fig = px.scatter(
            d, x="govdef_GDP", y="CA_GDP", color="Risk_Profile", hover_name="countryname", text="year",
            color_discrete_map={"CRITICAL: Sovereign Risk Boundary Crossed": "#dc3545", "Standard Horizon Profile": "#2c3e50"},
            labels={"govdef_GDP": "Fiscal Deficit (% of GDP)", "CA_GDP": "Current Account Balance (% of GDP)"},
            template="plotly_white"
        )
        fig.add_hline(y=0, line_dash="dash", line_color="#7f8c8d")
        fig.add_vline(x=0, line_dash="dash", line_color="#7f8c8d")
        return fig

    @render.ui
    def plot_fiscal_scissors():
        d = global_filtered_df()
        if d.empty: return go.Figure()
        
        primary = input.global_countries()[0] if input.global_countries() else d["countryname"].iloc[0]
        sub = d[d["countryname"] == primary].sort_values("year")
        
        fig = go.Figure()
        fig.add_trace(go.Bar(x=sub["year"], y=sub["govrev_GDP"], name="Gov Revenues (% GDP)", marker_color='#18bc9c'))
        fig.add_trace(go.Bar(x=sub["year"], y=sub["govexp_GDP"], name="Gov Expenditures (% GDP)", marker_color='#e74c3c'))
        fig.add_trace(go.Scatter(x=sub["year"], y=sub["govdebt_GDP"], name="Total Debt Structure Overlay", yaxis="y2", mode="lines+markers", line=dict(color="#2c3e50", width=3)))
        
        fig.update_layout(
            barmode='group', template="plotly_white", title=f"Profile Allocation: {primary}",
            yaxis=dict(title="Fiscal Flows (% of GDP)"),
            yaxis2=dict(title="Aggregate Debt-to-GDP (%)", overlaying="y", side="right"),
            height=450
        )
        return fig

    # --- TAB 3 PLOTTING ENGINE ---
    @render.ui
    def plot_carry_trade():
        d = global_filtered_df()
        if d.empty: return go.Figure()
        
        primary = input.global_countries()[0] if input.global_countries() else d["countryname"].iloc[0]
        years = input.global_years()
        
        sub = df[df["countryname"] == primary].sort_values("year")
        sub_w = sub[sub["year"].between(years[0], years[1])].copy()
        sub_w["fx_delta"] = sub_w["USDfx"].pct_change() * 100
        
        fig = go.Figure()
        spread = sub_w["ltrate"] - 3.0  # Anchor calibrated to global benchmark floor
        fig.add_trace(go.Scatter(x=sub_w["year"], y=spread, name="Yield Spread Matrix Node", line=dict(color="#3498db")))
        fig.add_trace(go.Scatter(x=sub_w["year"], y=sub_w["fx_delta"], name="Annualized FX Depreciation Vector", yaxis="y2", line=dict(color="#e67e22")))
        
        if input.t3_asean_bench():
            asean_all = df[df["year"].between(years[0], years[1])].groupby("year")["ltrate"].mean() - 3.0
            fig.add_trace(go.Scatter(x=asean_all.index, y=asean_all.values, name="ASEAN Spread Benchmark", line=dict(dash="dot", color="#95a5a6")))
            
        fig.update_layout(
            template="plotly_white", title=f"Transmission Vectors: {primary}",
            yaxis=dict(title="Yield Premium Spread"),
            yaxis2=dict(title="FX Volatility Delta % Change", overlaying="y", side="right")
        )
        return fig

    @render.ui
    def plot_reer_fx_divergence():
        d = global_filtered_df()
        if d.empty: return go.Figure()
        
        primary = input.global_countries()[0] if input.global_countries() else d["countryname"].iloc[0]
        years = input.global_years()
        byr = int(input.t3_base_year())
        
        sub = df[df["countryname"] == primary].sort_values("year")
        base_match = sub[sub["year"] == byr]["REER"].dropna().values
        base_reer = base_match[0] if base_match.size > 0 else sub["REER"].median()
        
        sub_w = sub[sub["year"].between(years[0], years[1])].copy()
        sub_w["REER_indexed"] = (sub_w["REER"] / base_reer) * 100 if base_reer else 100
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=sub_w["year"], y=sub_w["REER_indexed"], name=f"Re-indexed REER ({byr}=100)", line=dict(color="#2c3e50")))
        fig.add_trace(go.Scatter(x=sub_w["year"], y=sub_w["USDfx"], name="Nominal Spot Exchange Rate", yaxis="y2", line=dict(color="#f39c12")))
        
        fig.update_layout(
            template="plotly_white", title=f"Valuation Tracking Map: {primary}",
            yaxis=dict(title="Indexed REER Valuation Engine"),
            yaxis2=dict(title="Spot Framework Exchange Line", overlaying="y", side="right")
        )
        return fig

    # --- TAB 4 PLOTTING ENGINE ---
    @render.ui
    def plot_asset_bubble():
        d = global_filtered_df()
        if d.empty: return go.Figure()
        
        primary = input.global_countries()[0] if input.global_countries() else d["countryname"].iloc[0]
        years = input.global_years()
        
        sub = df[df["countryname"] == primary].sort_values("year").copy()
        for col in ["HPI", "CPI", "rGDP_pc_USD"]:
            val_2015 = sub.loc[sub["year"] == 2015, col].values
            base = val_2015[0] if val_2015.size > 0 and not np.isnan(val_2015[0]) else sub[col].median()
            sub[f"{col}_idx"] = (sub[col] / base) * 100 if base else 100
            
        w = int(input.t4_smoothing())
        if w > 1:
            for col in ["HPI_idx", "CPI_idx", "rGDP_pc_USD_idx"]:
                sub[col] = sub[col].rolling(window=w, min_periods=1).mean()
                
        sub_w = sub[sub["year"].between(years[0], years[1])]
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=sub_w["year"], y=sub_w["HPI_idx"], name="House Price Valuation (HPI)", line=dict(color="#e74c3c", width=2.5)))
        fig.add_trace(go.Scatter(x=sub_w["year"], y=sub_w["CPI_idx"], name="Core Consumer Pricing (CPI)", line=dict(color="#34495e")))
        fig.add_trace(go.Scatter(x=sub_w["year"], y=sub_w["rGDP_pc_USD_idx"], name="Real Cap Convergent Velocity", line=dict(color="#18bc9c")))
        
        fig.update_layout(template="plotly_white", yaxis_title="Structural Index Performance Base ($2015=100$)")
        return fig

    @render.ui
    def plot_yield_curve():
        d = global_filtered_df()
        if d.empty: return go.Figure()
        
        latest_timeline_yr = d["year"].max()
        sub_yr = d[d["year"] == latest_timeline_yr]
        
        fig = go.Figure()
        nodes = ["cbrate", "strate", "ltrate"]
        node_labels = ["Policy Rate Node", "Short Term Node", "Long Term Node"]
        
        for _, row in sub_yr.iterrows():
            curve_points = [row[n] for n in nodes]
            fig.add_trace(go.Scatter(x=node_labels, y=curve_points, mode="lines+markers", name=str(row["countryname"])))
            
        fig.update_layout(
            template="plotly_white", 
            title=f"Sovereign Term Structure Cross-Section Framework Matrix ({latest_timeline_yr})",
            yaxis_title="Interest Architecture Yield %"
        )
        return fig

# Initialize application structure
app = App(app_ui, server)
