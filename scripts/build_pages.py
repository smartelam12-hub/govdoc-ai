"""Export static HTML pages into docs/ for GitHub Pages deployment."""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app import app
from services.scholarship_catalog import SCHOLARSHIPS

OUT = ROOT / "docs"
(OUT / "scholarships").mkdir(parents=True, exist_ok=True)
client = app.test_client()


def rewrite(html: str, prefix: str = "") -> str:
    # Remove local Supabase setup warning banner from static GitHub Pages export
    html = re.sub(
        r'\s*<div class="wrap" style="padding-top:14px;">\s*<div class="alert alert-warning"[^>]*>.*?Database Setup Notice:.*?</div>\s*</div>',
        "",
        html,
        flags=re.DOTALL,
    )
    html = html.replace('"/static/', f'"{prefix}static/')
    html = html.replace("'/static/", f"'{prefix}static/")
    html = html.replace('href="/"', f'href="{prefix}index.html"')
    html = html.replace('href="/#services"', f'href="{prefix}index.html#services"')
    html = html.replace('href="/scholarships"', f'href="{prefix}scholarships.html"')
    html = html.replace('href="/contact"', f'href="{prefix}contact.html"')
    html = html.replace('href="/eligibility-check"', f'href="{prefix}eligibility-check.html"')
    html = re.sub(
        r'href="/scholarships/([a-z0-9-]+)"',
        lambda m: f'href="{prefix}scholarships/{m.group(1)}.html"',
        html,
    )
    # Fix language switch links so they never 404 on GitHub Pages
    html = html.replace('href="/set-language/ta"', f'href="{prefix}index.html"')
    html = html.replace('href="/set-language/en"', f'href="{prefix}index.html"')
    html = html.replace('href="/lang/ta"', f'href="{prefix}index.html"')
    html = html.replace('href="/lang/en"', f'href="{prefix}index.html"')
    # Proper static login/register pages
    html = html.replace('href="/login"', f'href="{prefix}login.html"')
    html = html.replace('href="/register"', f'href="{prefix}register.html"')
    html = html.replace('href="/applications/new"', f'href="{prefix}register.html"')
    return html


def main() -> None:
    (OUT / "index.html").write_text(rewrite(client.get("/").get_data(as_text=True)), encoding="utf-8")
    (OUT / "scholarships.html").write_text(rewrite(client.get("/scholarships").get_data(as_text=True)), encoding="utf-8")
    (OUT / "contact.html").write_text(rewrite(client.get("/contact").get_data(as_text=True)), encoding="utf-8")

    # Export clean Register & Login pages for GitHub Pages
    static_auth_note = (
        '<div class="alert alert-info" style="margin-bottom:16px;font-size:0.84rem;">'
        '<strong>Static Preview Notice:</strong> This page is hosted on GitHub Pages. '
        'To create an account, verify OTP, and scan documents, run the Flask backend locally '
        '(<code>python app.py</code>) or deploy it on Render.'
        '</div>'
    )
    reg_html = rewrite(client.get("/register").get_data(as_text=True))
    reg_html = reg_html.replace('<form method="post">', static_auth_note + '<form onsubmit="alert(\'Account registration & OTP require the Flask backend (python app.py or Render).\'); return false;">')
    reg_html = reg_html.replace('href="/auth/google"', 'href="#" onclick="alert(\'Google Sign-In requires the live Flask backend (python app.py or Render).\'); return false;"')
    (OUT / "register.html").write_text(reg_html, encoding="utf-8")

    login_html = rewrite(client.get("/login").get_data(as_text=True))
    login_html = login_html.replace('action="/auth/otp/send"', 'onsubmit="alert(\'OTP Login requires the live Flask backend (python app.py or Render).\'); return false;"')
    login_html = login_html.replace('action="/login"', 'onsubmit="alert(\'Password Login requires the live Flask backend (python app.py or Render).\'); return false;"')
    login_html = login_html.replace('<form id="form-otp" method="post"', '<form id="form-otp"')
    login_html = login_html.replace('<form id="form-pw" method="post"', '<form id="form-pw"')
    login_html = login_html.replace('href="/auth/google"', 'href="#" onclick="alert(\'Google Sign-In requires the live Flask backend (python app.py or Render).\'); return false;"')
    login_html = login_html.replace('<div class="auth-wrap card">', '<div class="auth-wrap card">' + static_auth_note)
    (OUT / "login.html").write_text(login_html, encoding="utf-8")

    for s in SCHOLARSHIPS:
        slug = s["slug"]
        page = rewrite(client.get(f"/scholarships/{slug}").get_data(as_text=True), prefix="../")
        (OUT / "scholarships" / f"{slug}.html").write_text(page, encoding="utf-8")

    elig_html = rewrite(client.get("/eligibility-check").get_data(as_text=True))
    js_data = json.dumps(SCHOLARSHIPS, ensure_ascii=False)
    client_js = (
        '\n<div id="staticResultsWrap" class="wrap" style="padding-bottom:48px;"></div>\n'
        "<script>\n"
        f"const ALL_SCHOLARSHIPS = {js_data};\n"
        """
document.addEventListener('DOMContentLoaded', () => {
  const form = document.querySelector('main form');
  if (!form) return;
  form.addEventListener('submit', (e) => {
    e.preventDefault();
    const inst = document.getElementById('institution').value;
    const lvl = document.getElementById('level').value;
    const rel = document.getElementById('religion').value;
    const comm = document.getElementById('community').value;
    const incRaw = document.getElementById('income').value.trim();
    const inc = incRaw ? parseInt(incRaw, 10) : null;
    const gen = document.getElementById('gender').value;
    if (!inst || !lvl || !rel || !comm || !gen) return;

    const isAdw = ['SC', 'ST', 'SCC'].includes(comm);
    const isSchool = ['govt_school', 'aided_school', 'pvt_school'].includes(inst);
    const isGovtSchool = ['govt_school', 'aided_school'].includes(inst);
    const isCollege = ['govt_college', 'pvt_college'].includes(inst);

    const rows = ALL_SCHOLARSHIPS.map((s) => {
      const slug = s.slug;
      const cat = s.category || 'TN State (ADW)';
      const reasons = [];

      if (cat === 'TN State (ADW)') {
        if (!isAdw) reasons.push(`Community '${comm}' is not eligible under ADW schemes (only SC / ST / SCC qualify).`);
        else if (comm === 'SCC' && ['prematric', 'girl-child-incentive'].includes(slug)) {
          reasons.push('SCC are primarily covered under state post-matric / special schemes.');
        }
        if (comm === 'SC' && !['hindu', 'sikh', 'buddhist'].includes(rel)) {
          reasons.push('For this religion, SC status may be classified as SCC or Minority.');
        }
      } else if (slug === 'bc-mbc-postmatric') {
        if (!['BC', 'MBC'].includes(comm)) reasons.push('Only BC / MBC / DNC communities qualify.');
        if (!['class_11_12', 'ug', 'pg', 'diploma', 'law_final'].includes(lvl)) reasons.push('Requires Class 11–12, UG, PG, Diploma, or professional course.');
        if (inc !== null && inc > 250000) reasons.push('Income exceeds ₹2,50,000 limit.');
      } else if (slug === 'bc-mbc-free-education') {
        if (!['BC', 'MBC'].includes(comm)) reasons.push('Only BC / MBC / DNC communities qualify.');
        if (inst !== 'govt_college' || lvl !== 'ug') reasons.push('Requires UG degree in a Govt / Govt-Aided college.');
        if (inc !== null && inc > 250000) reasons.push('Income exceeds ₹2,50,000 limit.');
      } else if (slug === 'minority-postmatric') {
        if (!['muslim', 'christian', 'sikh', 'buddhist', 'jain'].includes(rel)) reasons.push('Only notified minority religions qualify.');
        if (!['class_11_12', 'ug', 'pg', 'diploma', 'phd', 'law_final'].includes(lvl)) reasons.push('Requires Class 11–12 or college enrollment.');
        if (inc !== null && inc > 200000) reasons.push('Income exceeds ₹2,00,000 limit.');
      } else if (slug === 'nsp-csss') {
        if (!isCollege || !['ug', 'pg'].includes(lvl)) reasons.push('Requires regular UG or PG enrollment.');
        if (inc !== null && inc > 450000) reasons.push('Income exceeds ₹4,50,000 limit.');
      } else if (slug === 'nsp-pragati') {
        if (gen !== 'female') reasons.push('Exclusively for female students.');
        if (!isCollege || !['ug', 'diploma'].includes(lvl)) reasons.push('Requires technical UG or Diploma enrollment.');
        if (inc !== null && inc > 800000) reasons.push('Income exceeds ₹8,00,000 limit.');
      } else if (slug === 'nsp-nmms') {
        if (!isGovtSchool || !['class_9_10', 'class_11_12'].includes(lvl)) reasons.push('Only Class 9–12 in Govt / Aided schools qualify.');
        if (inc !== null && inc > 350000) reasons.push('Income exceeds ₹3,50,000 limit.');
      } else if (slug === 'sbi-asha') {
        if (!['class_3_8', 'class_9_10', 'class_11_12', 'ug', 'pg', 'diploma'].includes(lvl)) reasons.push('Requires school, UG, PG, or Diploma enrollment.');
        const cap = isSchool ? 300000 : 600000;
        if (inc !== null && inc > cap) reasons.push(`Income exceeds ₹${cap.toLocaleString('en-IN')} limit.`);
      } else if (slug === 'hdfc-parivartan') {
        if (!['class_3_8', 'class_9_10', 'class_11_12', 'ug', 'pg', 'diploma'].includes(lvl)) reasons.push('Requires school, Diploma, UG, or PG enrollment.');
        if (inc !== null && inc > 250000) reasons.push('Income exceeds ₹2,50,000 limit.');
      } else if (slug === 'reliance-foundation') {
        if (!isCollege || lvl !== 'ug') reasons.push('Only regular UG college students qualify.');
        if (inc !== null && inc > 1500000) reasons.push('Income exceeds ₹15,00,000 limit.');
      } else if (slug === 'tata-capital-pankh') {
        if (!['class_11_12', 'diploma', 'ug'].includes(lvl)) reasons.push('Requires Class 11–12, Diploma, or UG enrollment.');
        if (inc !== null && inc > 250000) reasons.push('Income exceeds ₹2,50,000 limit.');
      }

      if (slug === 'prematric' && (!isSchool || lvl !== 'class_9_10')) reasons.push('Only Class 9 & 10 school students qualify.');
      if (slug === 'postmatric' && !['class_11_12', 'ug', 'pg', 'diploma', 'law_final'].includes(lvl)) reasons.push('Requires Class 11–12, UG, PG, Diploma, or professional course.');
      if (slug === 'higher-education-special' && (!isCollege || !['ug', 'pg', 'diploma'].includes(lvl))) reasons.push('Only college hostellers (UG/PG/Diploma) qualify.');
      if (slug === 'overseas' && !['overseas', 'pg', 'phd'].includes(lvl)) reasons.push('Only Master / PhD overseas applicants qualify.');
      if (slug === 'phd' && (!isCollege || lvl !== 'phd')) reasons.push('Only full-time PhD scholars qualify.');
      if (slug === 'state-special-postmatric' && !['class_11_12', 'ug', 'pg', 'diploma', 'law_final'].includes(lvl)) reasons.push('Requires Class 11 to PG / Diploma.');
      if (slug === 'law-internship' && (!isCollege || lvl !== 'law_final')) reasons.push('Only final-year Law College students qualify.');
      if (slug === 'girl-child-incentive' && (gen !== 'female' || !isGovtSchool || !['class_3_8', 'class_9_10'].includes(lvl))) reasons.push('Only girl students in Govt / Aided schools qualify.');
      if (slug === 'skill-voucher' && !['skill', 'diploma', 'ug', 'class_11_12'].includes(lvl)) reasons.push('Requires approved skill/vocational enrollment.');

      return {
        s,
        eligible: reasons.length === 0,
        reasons: reasons.length ? reasons : ['Matches community, institution, course level, and income guidelines.'],
      };
    }).sort((a, b) => (a.eligible === b.eligible ? 0 : a.eligible ? -1 : 1));

    const avail = rows.filter((r) => r.eligible).length;
    const unavail = rows.length - avail;
    const wrap = document.getElementById('staticResultsWrap');
    wrap.innerHTML =
      `<div class="grid-2" style="margin-bottom:20px;">
        <div class="stat-card" style="border-left-color:var(--ok);"><div class="stat-value" style="color:var(--ok);">${avail}</div><div class="stat-label">Available Scholarships</div></div>
        <div class="stat-card" style="border-left-color:var(--err);"><div class="stat-value" style="color:var(--err);">${unavail}</div><div class="stat-label">Not Available</div></div>
      </div>
      <div class="card"><h2 style="margin-bottom:14px;">Eligibility Results</h2><div class="table-wrap"><table class="data-table">
        <thead><tr><th>Scholarship &amp; Category</th><th>Status</th><th>Reason</th><th>Action</th></tr></thead><tbody>` +
      rows.map((r) => `<tr>
        <td><span class="badge badge-info" style="margin-bottom:4px;">${r.s.category}</span><br><strong>${r.s.title}</strong>
        <div style="font-size:0.78rem;color:var(--ink-muted);">Start: ${r.s.start_date} | End: ${r.s.end_date}</div></td>
        <td>${r.eligible ? '<span class="badge badge-ok">Available</span>' : '<span class="badge badge-err">Not Available</span>'}</td>
        <td style="font-size:0.85rem;">${r.reasons.join('<br>')}</td>
        <td><div style="display:flex;flex-direction:column;gap:6px;">
          <a class="btn btn-primary btn-sm" href="scholarships/${r.s.slug}.html">View Details</a>
          ${r.eligible ? `<a class="btn btn-secondary btn-sm" target="_blank" rel="noopener" href="${r.s.portal_url}">Official Portal &#8599;</a>` : ''}
        </div></td>
      </tr>`).join('') +
      '</tbody></table></div></div>';
    wrap.scrollIntoView({ behavior: 'smooth' });
  });
});
</script>\n"""
    )
    (OUT / "eligibility-check.html").write_text(elig_html.replace("</body>", client_js + "</body>"), encoding="utf-8")
    print(f"Exported docs/ successfully! {len(SCHOLARSHIPS)} scholarship detail pages created.")


if __name__ == "__main__":
    main()
