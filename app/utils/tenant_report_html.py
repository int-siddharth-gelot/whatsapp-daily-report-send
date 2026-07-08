from datetime import datetime


class TenantHTMLReportGenerator:
    """
    Generates tenant-level daily report HTML with:
    - Tenant info + aggregate stats at the top
    - Plant-wise breakdown table at the bottom
    Uses the same "Horizon" theme as plant reports for visual consistency.
    """

    @staticmethod
    def generate_html(
        tenant: dict,
        summary: dict,
        plant_rows: list,
        report_date: str,
    ) -> str:

        # Build plant rows HTML
        plant_table_rows = ""
        for idx, pr in enumerate(plant_rows, 1):
            row_bg = 'background:var(--s2);' if idx % 2 == 0 else ''
            no_data_class = ' style="color:var(--ink4);font-style:italic;"' if not pr.get("has_data") else ''

            alarm_cls = "bad" if pr.get("active_alarms", 0) > 0 else "good"
            inactive_cls = "warn" if pr.get("inactive_components", 0) > 0 else ""

            plant_table_rows += f"""
                <tr style="{row_bg}">
                    <td style="color:var(--ink4);font-size:9px;">{idx}</td>
                    <td{no_data_class}><strong>{pr.get('plant_name', '—')}</strong></td>
                    <td class="r td-num">{pr.get('generation', 0):,.2f}</td>
                    <td class="r td-num">{pr.get('pr', 0):.2f}</td>
                    <td class="r td-num">{pr.get('ac_cuf', 0):.2f}</td>
                    <td class="r td-num">{pr.get('ac_pr', 0):.2f}</td>
                    <td class="r td-num">{pr.get('dc_pr', 0):.2f}</td>
                    <td class="r td-num">{pr.get('energy_yield', 0):.2f}</td>
                    <td class="r"><span class="mt-dot {alarm_cls}"></span> {pr.get('active_alarms', 0)}</td>
                    <td class="r"><span class="mt-dot {inactive_cls}"></span> {pr.get('inactive_components', 0)}</td>
                </tr>
            """

        # Calculate totals for footer
        total_gen = sum(pr.get("generation", 0) for pr in plant_rows)
        avg_pr = sum(pr.get("pr", 0) for pr in plant_rows) / len(plant_rows) if plant_rows else 0
        avg_cuf = sum(pr.get("cuf", 0) for pr in plant_rows) / len(plant_rows) if plant_rows else 0
        plant_count = len(plant_rows)

        return f"""
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Tenant Daily Report — IntelliSolar</title>
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600;700&display=swap');
@page {{ size: A4; margin: 12mm 10mm; }}
*, *::before, *::after {{ margin:0; padding:0; box-sizing:border-box; }}

:root {{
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
}}

html {{ font-size:11px; }}
body {{
    font-family:'Inter',system-ui,sans-serif;
    background:#eef1f6; color:var(--ink); line-height:1.5;
    padding:10px; -webkit-print-color-adjust:exact; print-color-adjust:exact;
}}
.wrap {{ max-width:900px; margin:0 auto; display:flex; flex-direction:column; gap:11px; }}

/* Masthead */
.masthead {{
    position:relative; overflow:hidden;
    background:linear-gradient(120deg,var(--navy) 0%,var(--navy2) 55%,var(--navy3) 100%);
    border-radius:var(--r-lg); page-break-inside:avoid; box-shadow:var(--sh-md);
}}
.mh-glow {{
    position:absolute; right:-40px; top:-70px; width:220px; height:220px; border-radius:50%;
    background:radial-gradient(circle,rgba(232,163,61,.55) 0%,rgba(232,163,61,.12) 45%,transparent 70%);
}}
.mh-body {{ position:relative; padding:14px 20px; display:flex; align-items:center; justify-content:space-between; gap:12px; }}
.mh-brand {{ display:flex; align-items:center; gap:11px; }}
.mh-mark {{
    width:36px; height:36px; border-radius:9px; flex-shrink:0;
    background:linear-gradient(135deg,var(--gold),var(--gold-dk));
    display:flex; align-items:center; justify-content:center;
    box-shadow:0 0 18px rgba(232,163,61,.45);
}}
.mh-mark svg {{ width:18px; height:18px; stroke:var(--navy); }}
.mh-title  {{ font-size:14px; font-weight:800; color:#fff; letter-spacing:-.02em; }}
.mh-sub    {{ font-size:9.5px; color:#8a97ad; margin-top:2px; letter-spacing:.02em; }}
.mh-right  {{ text-align:right; }}
.mh-tenant {{ font-size:12.5px; font-weight:700; color:var(--gold); letter-spacing:.01em; }}
.mh-date   {{ font-size:9.5px; color:#8a97ad; margin-top:4px; font-family:'JetBrains Mono',monospace; }}

.solar-strip {{
    height:11px; border-radius:3px; overflow:hidden; page-break-inside:avoid;
    background:repeating-linear-gradient(95deg,var(--gold) 0 16px,transparent 16px 20px,var(--navy2) 20px 36px,transparent 36px 40px);
    opacity:.55;
}}

/* KPI Strip */
.kpi-strip {{ display:grid; grid-template-columns:repeat(5,1fr); gap:var(--gap); page-break-inside:avoid; }}
.kpi {{
    position:relative; background:var(--surface); border:1px solid var(--border);
    border-radius:var(--r); padding:12px 13px 11px; box-shadow:var(--sh);
    display:flex; flex-direction:column; gap:3px; overflow:hidden;
}}
.kpi::before {{
    content:""; position:absolute; top:0; left:0; right:0; height:3px;
    background:linear-gradient(90deg,var(--gold),var(--gold-dk));
}}
.kpi.kpi-green::before {{ background:linear-gradient(90deg,var(--green),#0a7a56); }}
.kpi.kpi-blue::before  {{ background:linear-gradient(90deg,var(--blue),#164ea8); }}
.kpi-val   {{ font-size:19px; font-weight:700; color:var(--navy); font-family:'JetBrains Mono',monospace; line-height:1; letter-spacing:-.03em; }}
.kpi-unit  {{ font-size:8.5px; color:var(--ink4); font-weight:500; text-transform:uppercase; letter-spacing:.06em; }}
.kpi-lbl   {{ font-size:8.5px; color:var(--ink3); text-transform:uppercase; letter-spacing:.07em; font-weight:600; margin-top:4px; }}

/* Plant Card */
.plant-card  {{ background:var(--surface); border:1px solid var(--border); border-radius:var(--r-lg); box-shadow:var(--sh-md); overflow:hidden; page-break-inside:avoid; }}
.plant-header{{ padding:11px 20px; background:var(--navy); display:flex; align-items:center; gap:9px; }}
.ph-dot      {{ width:7px; height:7px; border-radius:50%; background:var(--gold); box-shadow:0 0 7px rgba(232,163,61,.8); flex-shrink:0; }}
.ph-name     {{ font-size:12px; font-weight:700; color:#fff; letter-spacing:-.01em; }}
.ph-tags     {{ margin-left:auto; display:flex; gap:5px; }}
.tag         {{ font-size:8.7px; font-weight:600; padding:2.5px 8px; border-radius:20px; white-space:nowrap; }}
.tag-loc     {{ background:rgba(255,255,255,.08); color:#cdd6e4; border:1px solid rgba(255,255,255,.12); }}
.plant-body  {{ padding:16px 20px; display:flex; flex-direction:column; gap:15px; }}

/* Section Head */
.sec-head {{ display:flex; align-items:center; gap:8px; margin-bottom:10px; }}
.sec-marker {{ width:5px; height:5px; background:var(--gold); transform:rotate(45deg); flex-shrink:0; }}
.sec-title  {{ font-size:10px; font-weight:700; text-transform:uppercase; letter-spacing:.1em; color:var(--navy2); white-space:nowrap; }}
.sec-rule   {{ flex:1; height:1px; background:linear-gradient(90deg,var(--border),transparent); }}

/* Metric Grids */
.g3 {{ display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:var(--gap); }}
.g4 {{ display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:var(--gap); }}
.g6 {{ display:grid; grid-template-columns:repeat(6,minmax(0,1fr)); gap:var(--gap); }}

/* Metric Tile */
.mt {{
    position:relative; background:var(--s2); border:1px solid var(--border);
    border-radius:var(--r); padding:9px 10px 8px;
    display:flex; flex-direction:column; gap:2px;
}}
.mt::before {{ content:""; position:absolute; top:0; left:10px; right:10px; height:2px; background:var(--border); border-radius:2px; }}
.mt-lbl  {{ font-size:8.3px; color:var(--ink4); text-transform:uppercase; letter-spacing:.06em; font-weight:600; }}
.mt-val  {{ font-size:15px; font-weight:700; color:var(--ink); font-family:'JetBrains Mono',monospace; letter-spacing:-.02em; line-height:1.25; display:flex; align-items:center; gap:5px; }}
.mt-unit {{ font-size:8.3px; color:var(--ink4); font-weight:500; }}
.mt-dot  {{ width:6px; height:6px; border-radius:50%; flex-shrink:0; display:inline-block; }}
.mt.good::before {{ background:var(--green); }} .mt.good .mt-val {{ color:var(--green); }}
.mt.bad::before  {{ background:var(--red); }}   .mt.bad  .mt-val {{ color:var(--red); }}
.mt.warn::before {{ background:var(--gold); }}  .mt.warn .mt-val {{ color:var(--gold-dk); }}
.good {{ background:var(--green); }}
.bad  {{ background:var(--red); }}
.warn {{ background:var(--gold); }}

.divider {{ height:1px; background:var(--border); margin:1px 0; }}

/* Data Table */
.data-table {{ width:100%; border-collapse:collapse; font-size:10px; table-layout:auto; }}
.data-table thead tr {{ background:var(--navy); }}
.data-table th {{ padding:8px 9px; font-weight:700; color:var(--gold); text-transform:uppercase; letter-spacing:.05em; font-size:8.3px; white-space:nowrap; text-align:left; }}
.data-table th.r {{ text-align:right; }}
.data-table td {{ padding:6.5px 9px; border-bottom:1px solid var(--border); vertical-align:middle; font-size:10px; }}
.data-table td.r {{ text-align:right; }}
.data-table .td-num {{ font-family:'JetBrains Mono',monospace; font-weight:600; color:var(--ink); }}
.data-table tbody tr:nth-child(even) {{ background:var(--s2); }}
.data-table tfoot tr {{ background:var(--gold-lt); border-top:2px solid #f3d9a8; }}

/* Footer */
.report-footer {{
    background:var(--navy); border-radius:var(--r); overflow:hidden; page-break-inside:avoid;
}}
.footer-inner {{ padding:9px 20px; display:flex; align-items:center; justify-content:space-between; }}
.footer-brand {{ font-weight:700; color:var(--gold); font-size:10px; display:flex; align-items:center; gap:6px; }}
.footer-brand svg {{ width:12px; height:12px; stroke:var(--gold); }}
.footer-meta  {{ font-size:8.8px; color:#8a97ad; }}
.footer-meta strong {{ color:#cdd6e4; }}

@media print {{
    body {{ background:#fff; padding:0; }}
    .wrap {{ gap:9px; }}
    .plant-card,.kpi {{ box-shadow:none; }}
    .kpi-strip {{ page-break-inside:avoid; }}
    .report-footer {{ page-break-inside:avoid; }}
}}
</style>
</head>
<body>
<div class="wrap">

<!-- Masthead -->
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
                <div class="mh-title">Tenant Daily Report</div>
                <div class="mh-sub">IntelliSolar Monitoring System</div>
            </div>
        </div>
        <div class="mh-right">
            <div class="mh-tenant">{summary.get('tenant_name', 'IntelliSolar')}</div>
            <div class="mh-date">{report_date} &middot; {plant_count} Plants</div>
        </div>
    </div>
</div>

<div class="solar-strip"></div>

<!-- KPI Strip — Tenant Aggregate -->
<div class="kpi-strip">
    <div class="kpi">
        <div class="kpi-val">{summary.get('today_generation_kwh', 0):,.1f}</div>
        <div class="kpi-unit">kWh</div>
        <div class="kpi-lbl">Today's Generation</div>
    </div>
    <div class="kpi kpi-green">
        <div class="kpi-val">{summary.get('ac_cuf', 0):.2f}</div>
        <div class="kpi-unit">%</div>
        <div class="kpi-lbl">AC CUF</div>
    </div>
    <div class="kpi kpi-blue">
        <div class="kpi-val">{summary.get('pr', 0):.2f}</div>
        <div class="kpi-unit">%</div>
        <div class="kpi-lbl">Performance Ratio</div>
    </div>
    <div class="kpi">
        <div class="kpi-val">{summary.get('power_kw', 0):,.1f}</div>
        <div class="kpi-unit">kW</div>
        <div class="kpi-lbl">Current Power</div>
    </div>
    <div class="kpi kpi-green">
        <div class="kpi-val">{summary.get('energy_yield', 0):.2f}</div>
        <div class="kpi-unit">kWh/kW</div>
        <div class="kpi-lbl">Energy Yield</div>
    </div>
</div>

<!-- Tenant Stats Card -->
<div class="plant-card">
    <div class="plant-header">
        <div class="ph-dot"></div>
        <div class="ph-name">{tenant.get('name', 'Tenant')} — Aggregate Stats</div>
        <div class="ph-tags">
            <span class="tag tag-loc">{', '.join(filter(None, [tenant.get('city'), tenant.get('state'), tenant.get('country')]))}</span>
        </div>
    </div>
    <div class="plant-body">

        <!-- Generation -->
        <div>
            <div class="sec-head">
                <div class="sec-marker"></div>
                <span class="sec-title">Generation</span>
                <div class="sec-rule"></div>
            </div>
            <div class="g6">
                <div class="mt">
                    <div class="mt-lbl">Today</div>
                    <div class="mt-val">{summary.get('today_generation_kwh', 0):,.1f}</div>
                    <div class="mt-unit">kWh</div>
                </div>
                <div class="mt">
                    <div class="mt-lbl">Lifetime Total</div>
                    <div class="mt-val">{summary.get('total_generation_kwh', 0):,.0f}</div>
                    <div class="mt-unit">kWh</div>
                </div>
                <div class="mt">
                    <div class="mt-lbl">Current Power</div>
                    <div class="mt-val">{summary.get('power_kw', 0):,.1f}</div>
                    <div class="mt-unit">kW</div>
                </div>
                <div class="mt">
                    <div class="mt-lbl">Export Today</div>
                    <div class="mt-val">{summary.get('today_export_kwh', 0):,.1f}</div>
                    <div class="mt-unit">kWh</div>
                </div>
                <div class="mt">
                    <div class="mt-lbl">Import Today</div>
                    <div class="mt-val">{summary.get('today_import_kwh', 0):,.1f}</div>
                    <div class="mt-unit">kWh</div>
                </div>
                <div class="mt">
                    <div class="mt-lbl">Import Power</div>
                    <div class="mt-val">{summary.get('import_power_kw', 0):,.1f}</div>
                    <div class="mt-unit">kW</div>
                </div>
            </div>
        </div>

        <div class="divider"></div>

        <!-- Performance -->
        <div>
            <div class="sec-head">
                <div class="sec-marker"></div>
                <span class="sec-title">Performance</span>
                <div class="sec-rule"></div>
            </div>
            <div class="g6">
                <div class="mt">
                    <div class="mt-lbl">AC CUF</div>
                    <div class="mt-val">{summary.get('ac_cuf', 0):.2f}</div>
                    <div class="mt-unit">%</div>
                </div>
                <div class="mt">
                    <div class="mt-lbl">DC CUF</div>
                    <div class="mt-val">{summary.get('dc_cuf', 0):.2f}</div>
                    <div class="mt-unit">%</div>
                </div>
                <div class="mt">
                    <div class="mt-lbl">PR</div>
                    <div class="mt-val">{summary.get('pr', 0):.2f}</div>
                    <div class="mt-unit">%</div>
                </div>
                <div class="mt">
                    <div class="mt-lbl">AC PR</div>
                    <div class="mt-val">{summary.get('ac_pr', 0):.2f}</div>
                    <div class="mt-unit">%</div>
                </div>
                <div class="mt">
                    <div class="mt-lbl">DC PR</div>
                    <div class="mt-val">{summary.get('dc_pr', 0):.2f}</div>
                    <div class="mt-unit">%</div>
                </div>
                <div class="mt">
                    <div class="mt-lbl">Energy Yield</div>
                    <div class="mt-val">{summary.get('energy_yield', 0):.2f}</div>
                    <div class="mt-unit">kWh/kW</div>
                </div>
            </div>
        </div>

        <div class="divider"></div>

        <!-- Health -->
        <div>
            <div class="sec-head">
                <div class="sec-marker"></div>
                <span class="sec-title">Health</span>
                <div class="sec-rule"></div>
            </div>
            <div class="g3">
                <div class="mt {'good' if summary.get('active_alert_count', 0) == 0 else 'bad'}">
                    <div class="mt-lbl">Active Alerts</div>
                    <div class="mt-val"><span class="mt-dot"></span> {summary.get('active_alert_count', 0)}</div>
                </div>
                <div class="mt {'good' if summary.get('active_alarm_count', 0) == 0 else 'bad'}">
                    <div class="mt-lbl">Active Alarms</div>
                    <div class="mt-val"><span class="mt-dot"></span> {summary.get('active_alarm_count', 0)}</div>
                </div>
                <div class="mt {'good' if summary.get('resolved_alarm_count', 0) > 0 else ''}">
                    <div class="mt-lbl">Resolved Alarms</div>
                    <div class="mt-val">{summary.get('resolved_alarm_count', 0)}</div>
                </div>
                <div class="mt {'good' if summary.get('active_component_count', 0) > 0 else 'warn'}">
                    <div class="mt-lbl">Active Components</div>
                    <div class="mt-val">{summary.get('active_component_count', 0)}</div>
                </div>
                <div class="mt {'good' if summary.get('inactive_component_count', 0) == 0 else 'warn'}">
                    <div class="mt-lbl">Inactive Components</div>
                    <div class="mt-val">{summary.get('inactive_component_count', 0)}</div>
                </div>
            </div>
        </div>
    </div>
</div>

<!-- Plant-wise Breakdown Table -->
<div class="plant-card">
    <div class="plant-header">
        <div class="ph-dot"></div>
        <div class="ph-name">Plant-wise Breakdown</div>
        <div class="ph-tags">
            <span class="tag tag-loc">{plant_count} Plants</span>
        </div>
    </div>
    <div class="plant-body">
        <div class="sec-head">
            <div class="sec-marker"></div>
            <span class="sec-title">Per Plant Performance</span>
            <div class="sec-rule"></div>
        </div>
        <table class="data-table">
            <thead>
                <tr>
                    <th>#</th>
                    <th>Plant Name</th>
                    <th class="r">Generation (kWh)</th>
                    <th class="r">PR (%)</th>
                    <th class="r">AC CUF (%)</th>
                    <th class="r">AC PR (%)</th>
                    <th class="r">DC PR (%)</th>
                    <th class="r">Yield</th>
                    <th class="r">Alarms</th>
                    <th class="r">Inactive</th>
                </tr>
            </thead>
            <tbody>
                {plant_table_rows}
            </tbody>
            <tfoot>
                <tr style="font-weight:700;">
                    <td colspan="2"><strong>Total / Avg ({plant_count} plants)</strong></td>
                    <td class="r td-num">{total_gen:,.2f}</td>
                    <td class="r td-num">{avg_pr:.2f}</td>
                    <td class="r td-num">{avg_cuf:.2f}</td>
                    <td class="r" style="color:var(--ink3)">—</td>
                    <td class="r" style="color:var(--ink3)">—</td>
                    <td class="r" style="color:var(--ink3)">—</td>
                    <td class="r" style="color:var(--ink3)">—</td>
                    <td class="r" style="color:var(--ink3)">—</td>
                </tr>
            </tfoot>
        </table>
    </div>
</div>

<!-- Footer -->
<div class="report-footer">
    <div class="footer-inner">
        <span class="footer-meta">Generated on <strong>{report_date}</strong> &nbsp;&middot;&nbsp; IntelliSolar Monitoring System</span>
        <span class="footer-brand">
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
            IntelliSolar
        </span>
    </div>
</div>

</div>
</body>
</html>
"""