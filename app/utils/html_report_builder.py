from jinja2 import Environment, BaseLoader

# ─────────────────────────────────────────────────────────────
# Shared CSS — "Horizon" theme
# A sunrise-over-array motif: deep dusk navy meeting warm gold,
# with restrained editorial typography and hairline rules
# instead of heavy boxed cards. Built for print (A4).
# ─────────────────────────────────────────────────────────────
_SHARED_CSS = r"""
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600;700&display=swap');
@page { size: A4; margin: 12mm 10mm; }
*, *::before, *::after { margin:0; padding:0; box-sizing:border-box; }

:root {
    /* horizon palette — dusk navy rising into solar gold */
    --navy:#0b1220; --navy2:#16233b; --navy3:#1f2f4d;
    --gold:#e8a33d; --gold-dk:#b8791f; --gold-lt:#fdf1dd; --gold-glow:rgba(232,163,61,.10);

    --ink:#0f172a; --ink2:#334155; --ink3:#64748b; --ink4:#94a3b8;
    --surface:#ffffff; --s2:#f8fafc; --s3:#f1f5f9; --border:#e6e9ef;

    --green:#0d9268; --green-bg:#ecfdf5; --green-bd:#a7e8cf;
    --red:#c92a2a;   --red-bg:#fef2f2;   --red-bd:#f5b8b8;
    --orange:#c2660c; --orange-bg:#fff7ed; --orange-bd:#f8cfa0;
    --blue:#1d5fd6;  --blue-bg:#eff5ff;  --blue-bd:#b9d1f7;

    --r:7px; --r-lg:12px;
    --sh:0 1px 3px rgba(15,23,42,.05); --sh-md:0 4px 16px rgba(15,23,42,.07);
    --gap:8px; --pad:18px;
}

html { font-size:11px; }
body {
    font-family:'Inter',system-ui,sans-serif;
    background:#eef1f6; color:var(--ink); line-height:1.5;
    padding:10px; -webkit-print-color-adjust:exact; print-color-adjust:exact;
}
.wrap { max-width:900px; margin:0 auto; display:flex; flex-direction:column; gap:11px; }
svg.i { width:14px; height:14px; display:block; }

/* ── MASTHEAD ── */
.masthead {
    position:relative; overflow:hidden;
    background:linear-gradient(120deg,var(--navy) 0%,var(--navy2) 55%,var(--navy3) 100%);
    border-radius:var(--r-lg); page-break-inside:avoid; box-shadow:var(--sh-md);
}
.mh-glow {
    position:absolute; right:-40px; top:-70px; width:220px; height:220px; border-radius:50%;
    background:radial-gradient(circle,rgba(232,163,61,.55) 0%,rgba(232,163,61,.12) 45%,transparent 70%);
}
.mh-body   { position:relative; padding:14px 20px; display:flex; align-items:center; justify-content:space-between; gap:12px; }
.mh-brand  { display:flex; align-items:center; gap:11px; }
.mh-mark {
    width:36px; height:36px; border-radius:9px; flex-shrink:0;
    background:linear-gradient(135deg,var(--gold),var(--gold-dk));
    display:flex; align-items:center; justify-content:center;
    box-shadow:0 0 18px rgba(232,163,61,.45);
}
.mh-mark svg { width:18px; height:18px; stroke:var(--navy); }
.mh-title  { font-size:14px; font-weight:800; color:#fff; letter-spacing:-.02em; }
.mh-sub    { font-size:9.5px; color:#8a97ad; margin-top:2px; letter-spacing:.02em; }
.mh-right  { text-align:right; }
.mh-tenant { font-size:12.5px; font-weight:700; color:var(--gold); letter-spacing:.01em; }
.mh-date   { font-size:9.5px; color:#8a97ad; margin-top:4px; font-family:'JetBrains Mono',monospace; }

/* ── SOLAR STRIP — decorative array/horizon divider ── */
.solar-strip {
    height:11px; border-radius:3px; overflow:hidden; page-break-inside:avoid;
    background:
        repeating-linear-gradient(95deg,
            var(--gold) 0 16px, transparent 16px 20px,
            var(--navy2) 20px 36px, transparent 36px 40px);
    opacity:.55;
}

/* ── KPI STRIP ── */
.kpi-strip { display:grid; grid-template-columns:repeat(5,1fr); gap:var(--gap); page-break-inside:avoid; }
.kpi {
    position:relative; background:var(--surface); border:1px solid var(--border);
    border-radius:var(--r); padding:12px 13px 11px; box-shadow:var(--sh);
    display:flex; flex-direction:column; gap:3px; overflow:hidden;
}
.kpi::before {
    content:""; position:absolute; top:0; left:0; right:0; height:3px;
    background:linear-gradient(90deg,var(--gold),var(--gold-dk));
}
.kpi.kpi-green::before { background:linear-gradient(90deg,var(--green),#0a7a56); }
.kpi.kpi-blue::before  { background:linear-gradient(90deg,var(--blue),#164ea8); }
.kpi-icon  { width:20px; height:20px; border-radius:6px; background:var(--gold-lt); display:flex; align-items:center; justify-content:center; margin-bottom:3px; }
.kpi-icon svg { stroke:var(--gold-dk); }
.kpi.kpi-green .kpi-icon { background:var(--green-bg); } .kpi.kpi-green .kpi-icon svg { stroke:var(--green); }
.kpi.kpi-blue  .kpi-icon { background:var(--blue-bg); }  .kpi.kpi-blue  .kpi-icon svg { stroke:var(--blue); }
.kpi-val   { font-size:19px; font-weight:700; color:var(--navy); font-family:'JetBrains Mono',monospace; line-height:1; letter-spacing:-.03em; }
.kpi-unit  { font-size:8.5px; color:var(--ink4); font-weight:500; text-transform:uppercase; letter-spacing:.06em; }
.kpi-lbl   { font-size:8.5px; color:var(--ink3); text-transform:uppercase; letter-spacing:.07em; font-weight:600; margin-top:4px; }

/* ── PLANT CARD ── */
.plant-card  { background:var(--surface); border:1px solid var(--border); border-radius:var(--r-lg); box-shadow:var(--sh-md); overflow:hidden; page-break-inside:avoid; }
.plant-header{ padding:11px 20px; background:var(--navy); display:flex; align-items:center; gap:9px; }
.ph-dot      { width:7px; height:7px; border-radius:50%; background:var(--gold); box-shadow:0 0 7px rgba(232,163,61,.8); flex-shrink:0; }
.ph-name     { font-size:12px; font-weight:700; color:#fff; letter-spacing:-.01em; }
.ph-tags     { margin-left:auto; display:flex; gap:5px; flex-wrap:wrap; justify-content:flex-end; align-items:center; }
.tag         { font-size:8.7px; font-weight:600; padding:2.5px 8px; border-radius:20px; white-space:nowrap; line-height:1.5; display:inline-flex; align-items:center; gap:4px; }
.tag-loc     { background:rgba(255,255,255,.08); color:#cdd6e4; border:1px solid rgba(255,255,255,.12); }
.tag-loc svg { width:9px; height:9px; stroke:#cdd6e4; }
.tag-dc      { background:rgba(232,163,61,.15); color:var(--gold); border:1px solid rgba(232,163,61,.35); }
.tag-ac      { background:rgba(29,95,214,.18); color:#8fb4f5; border:1px solid rgba(29,95,214,.35); }

.plant-body  { padding:16px 20px; display:flex; flex-direction:column; gap:15px; }

/* ── SECTION HEAD — editorial rule with marker ── */
.sec-head { display:flex; align-items:center; gap:8px; margin-bottom:10px; }
.sec-marker { width:5px; height:5px; background:var(--gold); transform:rotate(45deg); flex-shrink:0; }
.sec-title  { font-size:10px; font-weight:700; text-transform:uppercase; letter-spacing:.1em; color:var(--navy2); white-space:nowrap; }
.sec-rule   { flex:1; height:1px; background:linear-gradient(90deg,var(--border),transparent); }
.sec-icon-sm { display:flex; align-items:center; margin-left:auto; }
.sec-icon-sm svg { width:13px; height:13px; stroke:var(--ink4); }

/* ── METRIC GRIDS ── */
.g2 { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:var(--gap); }
.g3 { display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:var(--gap); }
.g4 { display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:var(--gap); }
.g6 { display:grid; grid-template-columns:repeat(6,minmax(0,1fr)); gap:var(--gap); }

/* ── METRIC TILE — top hairline accent, minimal fill ── */
.mt {
    position:relative; background:var(--s2); border:1px solid var(--border);
    border-radius:var(--r); padding:9px 10px 8px;
    display:flex; flex-direction:column; gap:2px;
}
.mt::before { content:""; position:absolute; top:0; left:10px; right:10px; height:2px; background:var(--border); border-radius:2px; }
.mt-lbl  { font-size:8.3px; color:var(--ink4); text-transform:uppercase; letter-spacing:.06em; font-weight:600; }
.mt-val  { font-size:15px; font-weight:700; color:var(--ink); font-family:'JetBrains Mono',monospace; letter-spacing:-.02em; line-height:1.25; display:flex; align-items:center; gap:5px; }
.mt-unit { font-size:8.3px; color:var(--ink4); font-weight:500; }
.mt-dot  { width:6px; height:6px; border-radius:50%; flex-shrink:0; }
.mt.good::before { background:var(--green); } .mt.good .mt-val { color:var(--green); } .mt.good .mt-dot { background:var(--green); }
.mt.bad::before  { background:var(--red); }   .mt.bad  .mt-val { color:var(--red); }   .mt.bad  .mt-dot { background:var(--red); }
.mt.warn::before { background:var(--gold); }  .mt.warn .mt-val { color:var(--gold-dk); } .mt.warn .mt-dot { background:var(--gold); }

/* ── SECONDARY ROW TILES ── */
.peak-row  { display:flex; gap:var(--gap); margin-top:var(--gap); }
.peak-tile { flex:1; background:var(--s2); border:1px solid var(--border); border-radius:var(--r); padding:9px 11px; }
.peak-lbl  { font-size:8.3px; color:var(--ink4); text-transform:uppercase; letter-spacing:.06em; font-weight:600; }
.peak-val  { font-size:13px; font-weight:700; font-family:'JetBrains Mono',monospace; color:var(--ink); margin-top:3px; }
.peak-unit { font-size:8.3px; color:var(--ink4); font-weight:400; }

/* ── DIVIDER ── */
.divider { height:1px; background:var(--border); margin:1px 0; }

/* ── DATA TABLE ── */
.data-table { width:100%; border-collapse:collapse; font-size:10px; table-layout:auto; }
.data-table thead tr { background:var(--navy); }
.data-table th { padding:8px 9px; font-weight:700; color:var(--gold); text-transform:uppercase; letter-spacing:.05em; font-size:8.3px; white-space:nowrap; text-align:left; }
.data-table th.r { text-align:right; }
.data-table td { padding:6.5px 9px; border-bottom:1px solid var(--border); vertical-align:middle; font-size:10px; }
.data-table td.r { text-align:right; }
.data-table .td-num { font-family:'JetBrains Mono',monospace; font-weight:600; color:var(--ink); }
.data-table tbody tr:nth-child(even) { background:var(--s2); }
.data-table tfoot tr { background:var(--gold-lt); border-top:2px solid #f3d9a8; }

/* ── INVERTER TABLE ── */
.inv-table { width:100%; border-collapse:collapse; font-size:10px; table-layout:fixed; }
.inv-table thead tr { background:var(--navy); }
.inv-table th { padding:8px 9px; font-weight:700; color:var(--gold); text-transform:uppercase; letter-spacing:.05em; font-size:8.3px; white-space:nowrap; text-align:right; }
.inv-table th:first-child { text-align:left; width:32%; }
.inv-table th:nth-child(2) { width:17%; }
.inv-table th:nth-child(3) { width:13%; }
.inv-table th:nth-child(4) { width:13%; }
.inv-table th:nth-child(5) { width:13%; }
.inv-table th:last-child   { text-align:center; width:12%; }
.inv-table td { padding:5.5px 9px; border-bottom:1px solid var(--border); vertical-align:middle; text-align:right; }
.inv-table td:first-child { text-align:left; padding-left:18px; color:var(--ink2); }
.inv-table td:last-child  { text-align:center; }
.inv-table .td-num { font-family:'JetBrains Mono',monospace; font-weight:600; color:var(--ink); }
.inv-table .td-cap { color:var(--ink3); }
.inv-table .tr-block td { padding:7px 9px; font-weight:700; color:var(--gold-dk); background:var(--gold-lt); text-align:left; border-left:3px solid var(--gold); letter-spacing:.03em; font-size:9px; text-transform:uppercase; }
.inv-table tbody tr:nth-child(even):not(.tr-block) { background:var(--s2); }

/* ── PILLS ── */
.status-pill { font-size:8.3px; font-weight:700; padding:2px 8px; border-radius:99px; display:inline-block; white-space:nowrap; }
.status-online  { background:var(--green-bg); color:var(--green); border:1px solid var(--green-bd); }
.status-offline { background:var(--red-bg);   color:var(--red);   border:1px solid var(--red-bd); }
.sev-pill     { font-size:8.3px; font-weight:700; padding:2px 8px; border-radius:99px; display:inline-block; white-space:nowrap; }
.sev-critical { background:var(--red-bg);    color:var(--red);    border:1px solid var(--red-bd); }
.sev-major    { background:var(--orange-bg); color:var(--orange); border:1px solid var(--orange-bd); }
.sev-minor    { background:var(--gold-lt);   color:var(--gold-dk); border:1px solid #f3d9a8; }
.sev-info     { background:var(--blue-bg);   color:var(--blue);   border:1px solid var(--blue-bd); }
.sev-default  { background:var(--s3);        color:var(--ink3);   border:1px solid var(--border); }

/* ── NO DATA ── */
.no-data { text-align:center; padding:22px; color:var(--ink4); font-size:10px; background:var(--s2); border-radius:var(--r); border:1px dashed var(--border); }

/* ── RANGE CARD ── */
.range-card        { background:var(--surface); border:1px solid var(--border); border-radius:var(--r-lg); box-shadow:var(--sh-md); overflow:hidden; }
.range-card-header { padding:11px 20px; background:var(--navy); display:flex; align-items:center; gap:9px; }

/* ── FOOTER ── */
.report-footer {
    background:var(--navy); border-radius:var(--r); overflow:hidden; page-break-inside:avoid;
}
.footer-inner { padding:9px 20px; display:flex; align-items:center; justify-content:space-between; }
.footer-brand { font-weight:700; color:var(--gold); font-size:10px; display:flex; align-items:center; gap:6px; }
.footer-brand svg { width:12px; height:12px; stroke:var(--gold); }
.footer-meta  { font-size:8.8px; color:#8a97ad; }
.footer-meta strong { color:#cdd6e4; }

/* ── PRINT ── */
@media print {
    body { background:#fff; padding:0; }
    .wrap { gap:9px; }
    .plant-card,.kpi,.range-card { box-shadow:none; page-break-inside:auto; }
    .kpi-strip { page-break-inside:avoid; }
    .report-footer { page-break-inside:avoid; }
    .inv-table tbody tr:nth-child(even):not(.tr-block) { background:var(--s2) !important; }
}
"""


class HTMLReportGenerator:

    def __init__(self):
        self.env = Environment(
            loader=BaseLoader(),
            autoescape=True,
        )

    # ──────────────────────────────────────────────────────────
    # DAILY REPORT
    # ──────────────────────────────────────────────────────────
    def generate_html(self, payload: dict) -> str:
        template = self.env.from_string(self._daily_template())
        return template.render(
            tenant=payload.get("tenant", {}),
            report_date=payload.get("report_date", ""),
            plants=payload.get("plants", []),
        )

    # ──────────────────────────────────────────────────────────
    # RANGE REPORT
    # ──────────────────────────────────────────────────────────
    def generate_range_html(self, payload: dict) -> str:
        template = self.env.from_string(self._range_template())
        return template.render(
            tenant          =payload.get("tenant", {}),
            plant           =payload.get("plant", {}),
            user            =payload.get("user", {}),
            start_date      =payload.get("start_date", ""),
            end_date        =payload.get("end_date", ""),
            summary         =payload.get("summary", {}),
            daily_summaries =payload.get("daily_summaries", []),
        )

    # ──────────────────────────────────────────────────────────
    # DAILY TEMPLATE
    # ──────────────────────────────────────────────────────────
    def _daily_template(self) -> str:
        return r"""
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Solar Plant Daily Report — IntelliSolar</title>
<style>
""" + _SHARED_CSS + r"""
</style>
</head>
<body>
<div class="wrap">

<!-- ══ MASTHEAD ══ -->
<div class="masthead">
    <div class="mh-glow"></div>
    <div class="mh-body">
        <div class="mh-brand">
            <div class="mh-mark">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                    <circle cx="12" cy="12" r="5"></circle>
                    <line x1="12" y1="1" x2="12" y2="3"></line>
                    <line x1="12" y1="21" x2="12" y2="23"></line>
                    <line x1="4.22" y1="4.22" x2="5.64" y2="5.64"></line>
                    <line x1="18.36" y1="18.36" x2="19.78" y2="19.78"></line>
                    <line x1="1" y1="12" x2="3" y2="12"></line>
                    <line x1="21" y1="12" x2="23" y2="12"></line>
                    <line x1="4.22" y1="19.78" x2="5.64" y2="18.36"></line>
                    <line x1="18.36" y1="5.64" x2="19.78" y2="4.22"></line>
                </svg>
            </div>
            <div>
                <div class="mh-title">Solar Plant Daily Report</div>
                <div class="mh-sub">IntelliSolar Monitoring System</div>
            </div>
        </div>
        <div class="mh-right">
            <div class="mh-tenant">{{ tenant.get('name', 'IntelliSolar') }}</div>
            <div class="mh-date">{{ report_date }}</div>
        </div>
    </div>
</div>

<div class="solar-strip"></div>

{% for p in plants %}
{% set s            = p.get('summary', {}) %}
{% set info         = p.get('plant_info', {}) %}
{% set hier         = p.get('hierarchy', []) %}
{% set show_hier    = p.get('show_hierarchy', False) %}

{% set loc_parts = [] %}
{% if info.get('city')    %}{% set _ = loc_parts.append(info.get('city'))    %}{% endif %}
{% if info.get('district')%}{% set _ = loc_parts.append(info.get('district'))%}{% endif %}
{% if info.get('state')   %}{% set _ = loc_parts.append(info.get('state'))   %}{% endif %}
{% if info.get('country') %}{% set _ = loc_parts.append(info.get('country')) %}{% endif %}

<!-- ── plant_stats fields (new schema) ── -->
{% set today_gen     = s.get('today_generation_kwh',      0) | float %}
{% set total_gen     = s.get('total_generation_kwh',      0) | float %}
{% set power_kw      = s.get('power_kw',                  0) | float %}
{% set import_power  = s.get('import_power_kw',           0) | float %}
{% set today_export  = s.get('today_export_kwh',          0) | float %}
{% set total_export  = s.get('total_export_kwh',          0) | float %}
{% set today_import  = s.get('today_import_kwh',           0) | float %}
{% set total_import  = s.get('total_import_kwh',           0) | float %}
{% set pr            = s.get('pr',                         0) | float %}
{% set ac_pr         = s.get('ac_pr',                      0) | float %}
{% set dc_pr         = s.get('dc_pr',                      0) | float %}
{% set ac_cuf        = s.get('ac_cuf',                     0) | float %}
{% set dc_cuf        = s.get('dc_cuf',                     0) | float %}
{% set energy_yield  = s.get('energy_yield',               0) | float %}
{% set inactive_comp    = s.get('inactive_component_count',  0) | int   %}
{% set active_comp      = s.get('active_component_count',     0) | int   %}
{% set active_alerts    = s.get('active_alert_count',          0) | int   %}
{% set active_alarms    = s.get('active_alarm_count',          0) | int   %}
{% set resolved_alarms  = s.get('resolved_alarm_count',        0) | int   %}
{% set dc_cap        = info.get('dc_capacity_kw',          0) | float %}
{% set ac_cap        = info.get('ac_capacity_kw',          0) | float %}
{% set last_data_at  = s.get('last_data_at', '&#8212;') %}

<!-- ══ KPI STRIP ══ -->
<div class="kpi-strip">
    <div class="kpi">
        <div class="kpi-icon"><svg class="i" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"></polygon></svg></div>
        <div class="kpi-val">{{ "%.1f" | format(today_gen) }}</div>
        <div class="kpi-unit">kWh</div>
        <div class="kpi-lbl">Today's Generation</div>
    </div>
    <div class="kpi kpi-green">
        <div class="kpi-icon"><svg class="i" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="7" height="7"></rect><rect x="14" y="3" width="7" height="7"></rect><rect x="14" y="14" width="7" height="7"></rect><rect x="3" y="14" width="7" height="7"></rect></svg></div>
        <div class="kpi-val">{{ "%.2f" | format(ac_cuf) }}</div>
        <div class="kpi-unit">%</div>
        <div class="kpi-lbl">AC CUF</div>
    </div>
    <div class="kpi kpi-blue">
        <div class="kpi-icon"><svg class="i" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="18" y1="20" x2="18" y2="10"></line><line x1="12" y1="20" x2="12" y2="4"></line><line x1="6" y1="20" x2="6" y2="14"></line></svg></div>
        <div class="kpi-val">{{ "%.2f" | format(pr) }}</div>
        <div class="kpi-unit">%</div>
        <div class="kpi-lbl">Performance Ratio</div>
    </div>
    <div class="kpi">
        <div class="kpi-icon"><svg class="i" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"></polygon></svg></div>
        <div class="kpi-val">{{ "%.1f" | format(power_kw) }}</div>
        <div class="kpi-unit">kW</div>
        <div class="kpi-lbl">Current Power</div>
    </div>
    <div class="kpi kpi-green">
        <div class="kpi-icon"><svg class="i" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="23 6 13.5 15.5 8.5 10.5 1 18"></polyline><polyline points="17 6 23 6 23 12"></polyline></svg></div>
        <div class="kpi-val">{{ "%.2f" | format(energy_yield) }}</div>
        <div class="kpi-unit">kWh/kW</div>
        <div class="kpi-lbl">Energy Yield</div>
    </div>
</div>

<!-- ══ PLANT CARD ══ -->
<div class="plant-card">

    <div class="plant-header">
        <div class="ph-dot"></div>
        <div class="ph-name">{{ info.get('plant_name', 'Unknown Plant') }}</div>
        <div class="ph-tags">
            {% if loc_parts %}
            <span class="tag tag-loc"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"></path><circle cx="12" cy="10" r="3"></circle></svg>{{ loc_parts | join(', ') }}</span>
            {% endif %}
            {% if dc_cap > 0 %}
            <span class="tag tag-dc">DC {{ "%.1f" | format(dc_cap) }} kW</span>
            {% endif %}
            {% if ac_cap > 0 %}
            <span class="tag tag-ac">AC {{ "%.1f" | format(ac_cap) }} kW</span>
            {% endif %}
        </div>
    </div>

    <div class="plant-body">

        <!-- ── GENERATION ── -->
        <div style="page-break-inside:avoid">
            <div class="sec-head">
                <div class="sec-marker"></div>
                <span class="sec-title">Generation</span>
                <div class="sec-rule"></div>
            </div>
            <div class="g6">
                <div class="mt">
                    <div class="mt-lbl">Today</div>
                    <div class="mt-val">{{ "%.1f" | format(today_gen) }}</div>
                    <div class="mt-unit">kWh</div>
                </div>
                <div class="mt">
                    <div class="mt-lbl">Lifetime Total</div>
                    <div class="mt-val">{{ "{:,.0f}".format(total_gen) }}</div>
                    <div class="mt-unit">kWh</div>
                </div>
                <div class="mt">
                    <div class="mt-lbl">Current Power</div>
                    <div class="mt-val">{{ "%.1f" | format(power_kw) }}</div>
                    <div class="mt-unit">kW</div>
                </div>
                <div class="mt">
                    <div class="mt-lbl">Export Today</div>
                    <div class="mt-val">{{ "%.1f" | format(today_export) }}</div>
                    <div class="mt-unit">kWh</div>
                </div>
                <div class="mt">
                    <div class="mt-lbl">Import Today</div>
                    <div class="mt-val">{{ "%.1f" | format(today_import) }}</div>
                    <div class="mt-unit">kWh</div>
                </div>
                <div class="mt">
                    <div class="mt-lbl">Import Power</div>
                    <div class="mt-val">{{ "%.1f" | format(import_power) }}</div>
                    <div class="mt-unit">kW</div>
                </div>
            </div>
            <div class="peak-row">
                <div class="peak-tile">
                    <div class="peak-lbl">Lifetime Export</div>
                    <div class="peak-val">{{ "{:,.0f}".format(total_export) }} <span class="peak-unit">kWh</span></div>
                </div>
                <div class="peak-tile">
                    <div class="peak-lbl">Lifetime Import</div>
                    <div class="peak-val">{{ "{:,.0f}".format(total_import) }} <span class="peak-unit">kWh</span></div>
                </div>
            </div>
        </div>

        <div class="divider"></div>

        <!-- ── PERFORMANCE ── -->
        <div style="page-break-inside:avoid">
            <div class="sec-head">
                <div class="sec-marker"></div>
                <span class="sec-title">Performance</span>
                <div class="sec-rule"></div>
            </div>
            <div class="g6">
                <div class="mt {% if ac_cuf >= 20 %}good{% elif ac_cuf >= 10 %}warn{% else %}bad{% endif %}">
                    <div class="mt-lbl">AC CUF</div>
                    <div class="mt-val"><span class="mt-dot"></span>{{ "%.2f" | format(ac_cuf) }}</div>
                    <div class="mt-unit">%</div>
                </div>
                <div class="mt {% if dc_cuf >= 20 %}good{% elif dc_cuf >= 10 %}warn{% else %}bad{% endif %}">
                    <div class="mt-lbl">DC CUF</div>
                    <div class="mt-val"><span class="mt-dot"></span>{{ "%.2f" | format(dc_cuf) }}</div>
                    <div class="mt-unit">%</div>
                </div>
                <div class="mt {% if pr >= 70 %}good{% elif pr >= 50 %}warn{% elif pr == 0 %}{% else %}bad{% endif %}">
                    <div class="mt-lbl">Performance Ratio</div>
                    <div class="mt-val"><span class="mt-dot"></span>{{ "%.2f" | format(pr) }}</div>
                    <div class="mt-unit">%</div>
                </div>
                <div class="mt">
                    <div class="mt-lbl">AC PR</div>
                    <div class="mt-val">{{ "%.2f" | format(ac_pr) }}</div>
                    <div class="mt-unit">%</div>
                </div>
                <div class="mt">
                    <div class="mt-lbl">DC PR</div>
                    <div class="mt-val">{{ "%.2f" | format(dc_pr) }}</div>
                    <div class="mt-unit">%</div>
                </div>
                <div class="mt">
                    <div class="mt-lbl">Energy Yield</div>
                    <div class="mt-val">{{ "%.2f" | format(energy_yield) }}</div>
                    <div class="mt-unit">kWh/kW</div>
                </div>
            </div>
        </div>

        <div class="divider"></div>

        <!-- ── HEALTH ── -->
        <div>
            <div class="sec-head">
                <div class="sec-marker"></div>
                <span class="sec-title">Plant Health</span>
                <div class="sec-rule"></div>
            </div>
            <div class="g3">
                <div class="mt {% if active_alerts == 0 %}good{% else %}bad{% endif %}">
                    <div class="mt-lbl">Active Alerts</div>
                    <div class="mt-val"><span class="mt-dot"></span>{{ active_alerts }}</div>
                    <div class="mt-unit">{% if active_alerts == 1 %}alert{% else %}alerts{% endif %}</div>
                </div>
                <div class="mt {% if active_alarms == 0 %}good{% else %}bad{% endif %}">
                    <div class="mt-lbl">Active Alarms</div>
                    <div class="mt-val"><span class="mt-dot"></span>{{ active_alarms }}</div>
                    <div class="mt-unit">{% if active_alarms == 1 %}alarm{% else %}alarms{% endif %}</div>
                </div>
                <div class="mt {% if resolved_alarms > 0 %}good{% endif %}">
                    <div class="mt-lbl">Resolved Alarms</div>
                    <div class="mt-val">{{ resolved_alarms }}</div>
                    <div class="mt-unit">{% if resolved_alarms == 1 %}alarm{% else %}alarms{% endif %}</div>
                </div>
                <div class="mt {% if active_comp > 0 %}good{% elif active_comp == 0 %}warn{% endif %}">
                    <div class="mt-lbl">Active Components</div>
                    <div class="mt-val">{{ active_comp }}</div>
                    <div class="mt-unit">components</div>
                </div>
                <div class="mt {% if inactive_comp == 0 %}good{% elif inactive_comp > 0 %}warn{% endif %}">
                    <div class="mt-lbl">Inactive Components</div>
                    <div class="mt-val">{{ inactive_comp }}</div>
                    <div class="mt-unit">components</div>
                </div>
                <div class="mt {% if last_data_at %}good{% endif %}">
                    <div class="mt-lbl">Last Sync</div>
                    <div class="mt-val">{{ last_data_at | string | truncate(19, true, '') }}</div>
                    <div class="mt-unit">timestamp</div>
                </div>
            </div>
        </div>

        <!-- ══ INVERTER HIERARCHY TABLE ══ -->
        {% if hier and hier | length > 0 %}
        <div class="divider"></div>
        <div>
            <div class="sec-head">
                <div class="sec-marker"></div>
                <span class="sec-title">Inverter Details</span>
                <div class="sec-rule"></div>
            </div>
            <table class="inv-table">
                <thead>
                    <tr>
                        <th style="text-align:left">Block / Inverter</th>
                        <th>Generation (kWh)</th>
                        <th>Power (kW)</th>
                        <th>DC Cap (kW)</th>
                        <th>AC Cap (kW)</th>
                        <th style="text-align:center">Status</th>
                    </tr>
                </thead>
                <tbody>
                {% for block in hier %}
                    <tr class="tr-block">
                        <td colspan="6">{{ block.get('name', 'Block') }}</td>
                    </tr>
                    {% for inv in block.get('inverters', []) %}
                    <tr>
                        <td>&#8627; {{ inv.get('name', '&#8212;') }}</td>
                        <td class="td-num">{{ "%.2f" | format(inv.get('generation_kwh', 0) | float) }}</td>
                        <td class="td-num">{{ "%.2f" | format(inv.get('power_kw', 0) | float) }}</td>
                        <td class="td-cap">{{ "%.1f" | format(inv.get('dc_capacity_kw', 0) | float) }}</td>
                        <td class="td-cap">{{ "%.1f" | format(inv.get('ac_capacity_kw', 0) | float) }}</td>
                        <td>
                            {% if inv.get('is_active') %}
                            <span class="status-pill status-online">ONLINE</span>
                            {% else %}
                            <span class="status-pill status-offline">OFFLINE</span>
                            {% endif %}
                        </td>
                    </tr>
                    {% endfor %}
                {% endfor %}
                </tbody>
            </table>
        </div>
        {% endif %}

    </div>
</div>
{% endfor %}

<!-- ══ FOOTER ══ -->
<div class="report-footer">
    <div class="footer-inner">
        <span class="footer-meta">Generated on <strong>{{ report_date }}</strong> &nbsp;&middot;&nbsp; IntelliSolar Monitoring System</span>
        <span class="footer-brand">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="5"></circle><line x1="12" y1="1" x2="12" y2="3"></line><line x1="12" y1="21" x2="12" y2="23"></line><line x1="4.22" y1="4.22" x2="5.64" y2="5.64"></line><line x1="18.36" y1="18.36" x2="19.78" y2="19.78"></line><line x1="1" y1="12" x2="3" y2="12"></line><line x1="21" y1="12" x2="23" y2="12"></line><line x1="4.22" y1="19.78" x2="5.64" y2="18.36"></line><line x1="18.36" y1="5.64" x2="19.78" y2="4.22"></line></svg>
            IntelliSolar
        </span>
    </div>
</div>

</div>
</body>
</html>
"""

    # ──────────────────────────────────────────────────────────
    # RANGE TEMPLATE
    # ──────────────────────────────────────────────────────────
    def _range_template(self) -> str:
        return r"""
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Solar Range Report — IntelliSolar</title>
<style>
""" + _SHARED_CSS + r"""
</style>
</head>
<body>
<div class="wrap">

<!-- ══ MASTHEAD ══ -->
<div class="masthead">
    <div class="mh-glow"></div>
    <div class="mh-body">
        <div class="mh-brand">
            <div class="mh-mark">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                    <circle cx="12" cy="12" r="5"></circle>
                    <line x1="12" y1="1" x2="12" y2="3"></line>
                    <line x1="12" y1="21" x2="12" y2="23"></line>
                    <line x1="4.22" y1="4.22" x2="5.64" y2="5.64"></line>
                    <line x1="18.36" y1="18.36" x2="19.78" y2="19.78"></line>
                    <line x1="1" y1="12" x2="3" y2="12"></line>
                    <line x1="21" y1="12" x2="23" y2="12"></line>
                    <line x1="4.22" y1="19.78" x2="5.64" y2="18.36"></line>
                    <line x1="18.36" y1="5.64" x2="19.78" y2="4.22"></line>
                </svg>
            </div>
            <div>
                <div class="mh-title">Solar Performance Range Report</div>
                <div class="mh-sub">IntelliSolar Monitoring System</div>
            </div>
        </div>
        <div class="mh-right">
            <div class="mh-tenant">{{ tenant.get('name', 'IntelliSolar') }}</div>
            <div class="mh-date">{{ start_date }} &#8594; {{ end_date }}</div>
        </div>
    </div>
</div>

<div class="solar-strip"></div>

{% set tot_gen  = summary.get('total_generation', 0) | float %}
{% set avg_pr   = summary.get('avg_pr',           0) | float %}
{% set avg_cuf  = summary.get('avg_cuf',          0) | float %}
{% set avg_ac_pr = summary.get('avg_ac_pr',       0) | float %}
{% set avg_dc_pr = summary.get('avg_dc_pr',       0) | float %}
{% set avg_yield = summary.get('avg_energy_yield', 0) | float %}
{% set days     = summary.get('days',             0) | int   %}

<!-- ══ PLANT INFO + RANGE KPIs ══ -->
<div class="range-card">
    <div class="range-card-header">
        <div class="ph-dot"></div>
        <div class="ph-name" style="color:#fff">{{ plant.get('plant_name', 'Unknown Plant') }}</div>
        <div class="ph-tags">
            {% set loc = [plant.get('city'), plant.get('state'), plant.get('country')] | select | list %}
            {% if loc %}
            <span class="tag tag-loc"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"></path><circle cx="12" cy="10" r="3"></circle></svg>{{ loc | join(', ') }}</span>
            {% endif %}
            {% if plant.get('dc_capacity_kw') %}
            <span class="tag tag-dc">DC {{ "%.1f" | format(plant.get('dc_capacity_kw') | float) }} kW</span>
            {% endif %}
            {% if plant.get('ac_capacity_kw') %}
            <span class="tag tag-ac">AC {{ "%.1f" | format(plant.get('ac_capacity_kw') | float) }} kW</span>
            {% endif %}
            <span class="tag tag-loc">{{ days }} days</span>
        </div>
    </div>
    <div style="padding: 12px 16px;">
        <div class="kpi-strip">
            <div class="kpi">
                <div class="kpi-icon"><svg class="i" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"></polygon></svg></div>
                <div class="kpi-val">{{ "{:,.0f}".format(tot_gen) }}</div>
                <div class="kpi-unit">kWh</div>
                <div class="kpi-lbl">Total Generation</div>
            </div>
            <div class="kpi kpi-blue">
                <div class="kpi-icon"><svg class="i" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="18" y1="20" x2="18" y2="10"></line><line x1="12" y1="20" x2="12" y2="4"></line><line x1="6" y1="20" x2="6" y2="14"></line></svg></div>
                <div class="kpi-val">{{ "%.2f" | format(avg_pr) }}</div>
                <div class="kpi-unit">%</div>
                <div class="kpi-lbl">Average PR</div>
            </div>
            <div class="kpi kpi-green">
                <div class="kpi-icon"><svg class="i" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="7" height="7"></rect><rect x="14" y="3" width="7" height="7"></rect><rect x="14" y="14" width="7" height="7"></rect><rect x="3" y="14" width="7" height="7"></rect></svg></div>
                <div class="kpi-val">{{ "%.2f" | format(avg_cuf) }}</div>
                <div class="kpi-unit">%</div>
                <div class="kpi-lbl">Average AC CUF</div>
            </div>
            <div class="kpi kpi-blue">
                <div class="kpi-icon"><svg class="i" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="18" y1="20" x2="18" y2="10"></line><line x1="12" y1="20" x2="12" y2="4"></line><line x1="6" y1="20" x2="6" y2="14"></line></svg></div>
                <div class="kpi-val">{{ "%.2f" | format(avg_ac_pr) }}</div>
                <div class="kpi-unit">%</div>
                <div class="kpi-lbl">Average AC PR</div>
            </div>
            <div class="kpi kpi-blue">
                <div class="kpi-icon"><svg class="i" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="18" y1="20" x2="18" y2="10"></line><line x1="12" y1="20" x2="12" y2="4"></line><line x1="6" y1="20" x2="6" y2="14"></line></svg></div>
                <div class="kpi-val">{{ "%.2f" | format(avg_dc_pr) }}</div>
                <div class="kpi-unit">%</div>
                <div class="kpi-lbl">Average DC PR</div>
            </div>
            <div class="kpi kpi-green">
                <div class="kpi-icon"><svg class="i" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="23 6 13.5 15.5 8.5 10.5 1 18"></polyline><polyline points="17 6 23 6 23 12"></polyline></svg></div>
                <div class="kpi-val">{{ "%.2f" | format(avg_yield) }}</div>
                <div class="kpi-unit">kWh/kW</div>
                <div class="kpi-lbl">Average Yield</div>
            </div>
        </div>
    </div>
</div>

<!-- ══ DAILY GENERATION TABLE ══ -->
<div class="plant-card">
    <div class="plant-header">
        <div class="ph-dot"></div>
        <div class="ph-name">Daily Generation Breakdown</div>
        <div class="ph-tags">
            <span class="tag tag-loc">{{ days }} days</span>
        </div>
    </div>
    <div class="plant-body">
        <div class="sec-head">
            <div class="sec-marker"></div>
            <span class="sec-title">Generation per Day</span>
            <div class="sec-rule"></div>
        </div>
        {% if daily_summaries %}
        <table class="data-table">
            <thead>
                <tr>
                    <th>#</th>
                    <th>Date</th>
                    <th class="r">Generation (kWh)</th>
                    <th class="r">Power (kW)</th>
                    <th class="r">PR (%)</th>
                    <th class="r">AC PR (%)</th>
                    <th class="r">DC PR (%)</th>
                    <th class="r">AC CUF (%)</th>
                    <th class="r">Yield</th>
                </tr>
            </thead>
            <tbody>
            {% set ns = namespace(total_gen=0, row_num=1) %}
            {% for row in daily_summaries %}
            {% set ns.total_gen = ns.total_gen + row.get('generation', 0) | float %}
            <tr>
                <td style="color:var(--ink4);font-size:9px;">{{ ns.row_num }}</td>
                <td><strong>{{ row.get('date', '—') }}</strong></td>
                <td class="r td-num">{{ "%.2f" | format(row.get('generation', 0) | float) }}</td>
                <td class="r td-num">{{ "%.2f" | format(row.get('power_kw', 0) | float) }}</td>
                <td class="r td-num">{{ "%.2f" | format(row.get('pr', 0) | float) }}</td>
                <td class="r td-num">{{ "%.2f" | format(row.get('ac_pr', 0) | float) }}</td>
                <td class="r td-num">{{ "%.2f" | format(row.get('dc_pr', 0) | float) }}</td>
                <td class="r td-num">{{ "%.2f" | format(row.get('ac_cuf', 0) | float) }}</td>
                <td class="r td-num">{{ "%.2f" | format(row.get('energy_yield', 0) | float) }}</td>
            </tr>
            {% set ns.row_num = ns.row_num + 1 %}
            {% endfor %}
            </tbody>
            <tfoot>
                <tr style="font-weight:700;">
                    <td colspan="2"><strong>Total / Avg</strong></td>
                    <td class="r td-num">{{ "{:,.2f}".format(tot_gen) }}</td>
                    <td class="r" style="color:var(--ink3)">—</td>
                    <td class="r td-num">{{ "%.2f" | format(avg_pr) }}</td>
                    <td class="r td-num">{{ "%.2f" | format(avg_ac_pr) }}</td>
                    <td class="r td-num">{{ "%.2f" | format(avg_dc_pr) }}</td>
                    <td class="r td-num">{{ "%.2f" | format(avg_cuf) }}</td>
                    <td class="r td-num">{{ "%.2f" | format(avg_yield) }}</td>
                </tr>
            </tfoot>
        </table>
        {% else %}
        <div class="no-data">No generation data available for this period.</div>
        {% endif %}
    </div>
</div>

<!-- ══ FOOTER ══ -->
<div class="report-footer">
    <div class="footer-inner">
        <span class="footer-meta">Period: <strong>{{ start_date }}</strong> &#8594; <strong>{{ end_date }}</strong> &nbsp;&middot;&nbsp; IntelliSolar Monitoring System</span>
        <span class="footer-brand">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="5"></circle><line x1="12" y1="1" x2="12" y2="3"></line><line x1="12" y1="21" x2="12" y2="23"></line><line x1="4.22" y1="4.22" x2="5.64" y2="5.64"></line><line x1="18.36" y1="18.36" x2="19.78" y2="19.78"></line><line x1="1" y1="12" x2="3" y2="12"></line><line x1="21" y1="12" x2="23" y2="12"></line><line x1="4.22" y1="19.78" x2="5.64" y2="18.36"></line><line x1="18.36" y1="5.64" x2="19.78" y2="4.22"></line></svg>
            IntelliSolar
        </span>
    </div>
</div>

</div>
</body>
</html>
"""