from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

d = Document()
sec = d.sections[0]
sec.page_width, sec.page_height = Inches(8.5), Inches(11)
for side in ("left_margin", "right_margin"):
    setattr(sec, side, Inches(0.8))
sec.top_margin = sec.bottom_margin = Inches(0.7)

st = d.styles["Normal"]
st.font.name = "Times New Roman"; st.font.size = Pt(10.5)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
st.paragraph_format.space_after = Pt(5); st.paragraph_format.line_spacing = 1.1


def para(text_runs, align=WD_ALIGN_PARAGRAPH.JUSTIFY, size=None, color=None, italic=False):
    p = d.add_paragraph(); p.alignment = align
    if isinstance(text_runs, str):
        text_runs = [(text_runs, False)]
    for t, b in text_runs:
        r = p.add_run(t); r.bold = b; r.italic = italic
        if size: r.font.size = Pt(size)
        if color: r.font.color.rgb = RGBColor.from_string(color)
    return p


def head(t):
    p = d.add_paragraph(); r = p.add_run(t); r.bold = True; r.font.size = Pt(11.5); r.font.name = "Arial"
    p.paragraph_format.space_before = Pt(8); p.paragraph_format.space_after = Pt(3)



def placeholder(lines, height_pt=150):
    t = d.add_table(rows=1, cols=1); t.style = "Table Grid"
    c = t.cell(0, 0); c.width = Inches(6.8)
    sh = OxmlElement("w:shd"); sh.set(qn("w:val"), "clear"); sh.set(qn("w:fill"), "FFF4E0")
    c._tc.get_or_add_tcPr().append(sh)
    trPr = t.rows[0]._tr.get_or_add_trPr(); hgt = OxmlElement("w:trHeight")
    hgt.set(qn("w:val"), str(int(height_pt * 20))); hgt.set(qn("w:hRule"), "atLeast"); trPr.append(hgt)
    c.paragraphs[0].text = ""
    for i, ln in enumerate(lines):
        p = c.paragraphs[0] if i == 0 else c.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(ln); r.font.size = Pt(9.5); r.font.name = "Arial"; r.bold = (i == 0)
        r.font.color.rgb = RGBColor.from_string("B00000")
    d.add_paragraph().paragraph_format.space_after = Pt(0)


t = d.add_paragraph(); r = t.add_run("Does Gold Protect Pakistani Savers? A Rupee Extension of “Economic Drivers of Gold”")
r.bold = True; r.font.size = Pt(15); r.font.name = "Arial"
para("Muhammad Murtaza Shahid · Lahore University of Management Sciences · murtazashahiduni@gmail.com · Pilot note, December 2026",
     align=WD_ALIGN_PARAGRAPH.LEFT, size=9.5, color="444444")

head("1. Question")
para("In Pakistan, households that save in gold treat it as protection against the rupee. Between the end of 2021 and "
     "September 2023 the rupee lost about 38% of its value against the dollar. I ask two questions. Does gold protect a "
     "rupee saver through such episodes? And does it do better than the simplest alternative, holding U.S. dollars?")

head("2. Starting point")
para("Bakshi, Crosby, Gao, Hansen and Zhang (2025) show that gold’s most robust driver is an asymmetric, inverse dependence "
     "on the U.S. dollar index. Using 419 monthly returns from 1990 to 2025, they estimate a slope of −0.71 and an R² of 14%, "
     "and the Ang–Chen exceedance test shows gold falls more sharply when the dollar strengthens than it rises when the dollar "
     "weakens. Their evidence is in dollars. For a rupee saver, the rupee price of gold is the dollar price times the "
     "rupee–dollar rate, so a second channel, the local currency, is added.")

head("3. What I did")
para("Using free data (COMEX gold futures, the ICE dollar index, the S&P 500, FRED Treasury yields and the official "
     "rupee–dollar rate), I built month-end log returns from September 2000 to December 2025 and did the analysis in Stata. I first re-estimated the paper’s single-variable regression and tested for asymmetry by giving months when the dollar rose and months when it fell separate slopes. I then "
     "priced gold in rupees, regressed it on the dollar index, and split rupee gold returns into the dollar gold return and "
     "the rupee’s depreciation, focusing on the 2018–19 and 2022–23 devaluations. My Stata code and data are available on request.")

head("4. Results")
para([("Table 1. ", True), ("Main regressions, exported from Stata with outreg2 (Step 9 of gold_pilot.do). Monthly log returns; "
      "Newey–West standard errors (3 lags) in parentheses. For comparison, the paper reports a slope of −0.71 and an R² of 14% "
      "for column 1 over 1990–2025.", False)],
     align=WD_ALIGN_PARAGRAPH.LEFT, size=9, color="444444")
placeholder(["[PASTE STATA TABLE HERE]", "Open results_table.doc, made by Step 9 of gold_pilot.do,", "copy the whole table and paste it here; then delete this box"], 150)

para([("The dollar link replicates, and is stronger after 2000. ", True),
      ("The slope is −0.95 and the dollar index explains 20% of monthly gold returns. The asymmetry points the same way: gold falls 1.12% for each 1% rise in the dollar but gains only 0.78% for each 1% fall. With a shorter sample and this simpler test, the difference is not statistically significant (p = 0.46). One difference: in my "
       "sample, changes in the 10-year real yield also explain about 20% of nominal gold returns, more than the paper finds "
       "for real gold returns. I would like to understand whether this reflects the post-2008 period or the specification.", False)])
para([("In rupees, the dollar link survives and the currency channel is separate. ", True),
      ("Gold in rupees still falls when the dollar index rises (slope −0.98). The rupee’s depreciation is essentially "
       "unrelated to the dollar index month to month (slope 0.03), and its correlation with the dollar gold return is zero. "
       "The rupee falls for domestic reasons, so the two channels do not offset each other; they add up.", False)])

placeholder(["[PASTE STATA FIGURE HERE]", "Insert figure1.png, made by Step 8 of gold_pilot.do", "(Insert > Pictures, width about 6.5 inches; then delete this box)"], 170)
para([("Figure 1. ", True), ("The 2022–23 devaluation, month-end values indexed to 100 in December 2021. Gold in rupees ends "
      "at 165, the dollar at 162 and gold in dollars at 102.", False)], align=WD_ALIGN_PARAGRAPH.LEFT, size=9, color="444444")

para([("Gold protected rupee savers mainly because it is priced in dollars. ", True),
      ("In 2022–23 gold rose only 2% in dollars, while the dollar index rose 11%, so almost all of the 65% gain in rupees "
       "came from the rupee’s fall. Across the rupee’s worst 20% of months, gold in rupees rose 3.9% on average, exactly the "
       "average depreciation, while gold in dollars was flat. In these episodes, a saver holding dollars would have done "
       "almost as well. Over the full period, by contrast, gold beat holding dollars by a wide margin because the dollar "
       "price of gold rose roughly tenfold. Gold’s advantage over dollars comes outside crises, not during them.", False)])

head("5. Next steps")
para("These results use the official interbank rate and international gold prices. A Pakistani household buys gold at the "
     "local Sarafa price and dollars at the open-market rate, and both carried premiums during the 2022–23 dollar shortage. "
     "As a PhD student, I would like to: (i) rebuild the rupee series with open-market exchange rates and local gold prices to "
     "measure the local premium; (ii) test formally when gold beats dollars for a rupee saver, conditioning on the paper’s "
     "asymmetry, since dollar strength hurts the gold leg just as rupee weakness helps; (iii) extend the comparison to India, "
     "Bangladesh, Turkey, Egypt and Argentina to see whether the exchange-rate regime matters; and (iv) study rupee gold "
     "around FOMC and CPI announcements, where the paper finds gold and the dollar move in opposite directions. The longer-run "
     "goal is to connect the paper’s reserve-commodity view of gold to how households in weak-currency economies protect "
     "their savings.")
para("References: Bakshi, G., J. Crosby, X. Gao, J. Hansen and Z. Zhang (2025), “Economic Drivers of Gold,” working paper, "
     "SSRN 4652113. Ang, A. and J. Chen (2002), “Asymmetric correlations of equity portfolios,” Journal of Financial "
     "Economics 63, 443–494.", align=WD_ALIGN_PARAGRAPH.LEFT, size=8.5, color="444444")

from docx.enum.text import WD_BREAK
d.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
head("Appendix: Stata output")
para("Selected Stata output from gold_pilot.do (Stata newey, 3 lags). Full code and log available on request.",
     align=WD_ALIGN_PARAGRAPH.LEFT, size=9, color="444444")
para([("A1. Gold on the dollar index, 2000–2025 ", True), ("(Step 2b: newey gold dxy, lag(3))", False)], align=WD_ALIGN_PARAGRAPH.LEFT, size=9.5)
placeholder(["[PASTE STATA SCREENSHOT HERE]", "Results window for:  newey gold dxy, lag(3)", "Check: slope about −0.95"], 120)
para([("A2. Asymmetry: separate slopes for dollar-up and dollar-down months ", True), ("(Step 3: newey gold dxy_up dxy_down, lag(3) and test dxy_up = dxy_down)", False)], align=WD_ALIGN_PARAGRAPH.LEFT, size=9.5)
placeholder(["[PASTE STATA SCREENSHOT HERE]", "Results window for the newey command and the test line below it", "Check: about −1.12 and −0.78; test p about 0.46"], 130)
para([("A3. Gold in rupees and the rupee on the dollar index ", True), ("(Step 4: regress gold_pkr dxy and regress fx dxy)", False)], align=WD_ALIGN_PARAGRAPH.LEFT, size=9.5)
placeholder(["[PASTE STATA SCREENSHOT HERE]", "Results window for both regressions", "Check: slopes about −0.98 and 0.03"], 130)

d.core_properties.title = "Does Gold Protect Pakistani Savers?"
d.core_properties.author = "Muhammad Murtaza Shahid"
d.save("/tmp/goldpilot/note/Shahid_gold_rupee_pilot_note.docx")
print("saved")
