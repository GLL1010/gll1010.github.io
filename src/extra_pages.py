"""Extra pages: portal login, Nebraska fix & flip guide, recently funded deals,
loan terms & FAQ, deal spotlights, loan cost calculator, BRRRR loans,
ground-up construction loans, hard money vs bank loans, local vs national
lenders, and how rehab draws work.

Brand rules: Josh's voice, no superlatives, no em dashes, no office visits,
no borrower names or addresses. Verified loan terms are published on
/loan-terms-faq, llms.txt, and the Wave 2 AEO pages that need exact answers.
"""
import json, os, datetime, html as H

SRC = os.path.dirname(os.path.abspath(__file__))


def _read(name):
    with open(os.path.join(SRC, name), encoding="utf-8") as f:
        return f.read()


def _hero(h1, sub, eyebrow=""):
    eb = f'<p class="hero-eyebrow">{eyebrow}</p>' if eyebrow else ""
    return f"""  <header class="page-hero">
    <div class="container">
      {eb}
      <h1>{h1}</h1>
      <p>{sub}</p>
    </div>
  </header>"""


def _crumbs(domain, slug, name):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{domain}/"},
        {"@type": "ListItem", "position": 2, "name": name, "item": f"{domain}/{slug}"}]}


def _faq_ld(faqs):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}


def _faq_html(faqs):
    return "\n".join(f'          <details class="faq-item"><summary><h3>{H.escape(q)}</h3></summary><p>{H.escape(a)}</p></details>'
                     for q, a in faqs)


# ---------------------------------------------------------------------------
def portal_login(ctx):
    page, write, D = ctx["page"], ctx["write"], ctx["DOMAIN"]
    body = _hero("Borrower &amp; Investor Portal Login",
                 "Good Life Lending borrowers and investors manage loans, draws, documents and payments in our secure online portal.",
                 "Good Life Lending Portal") + f"""
  <main>
    <section>
      <div class="container" style="max-width:760px;">
        <div class="card center" style="padding:40px 28px;">
          <h2 class="section-title" style="font-size:26px;">Log in to your portal</h2>
          <p style="color:var(--muted);margin-bottom:24px;">Use the same email you applied with. If you've forgotten your password, use the reset link on the login screen.</p>
          <a href="{ctx['PORTAL_URL']}" class="btn btn-primary">Go to the Portal Login <span class="btn-arrow" aria-hidden="true">→</span></a>
        </div>
        <div class="review-grid" style="margin-top:28px;">
          <article class="review-card"><h3>New borrower?</h3><p>Start a full loan application in the portal, or get a quick quote first.</p><p><a href="{ctx['APPLY_URL']}"><strong>Apply for a loan →</strong></a><br /><a href="/#contact"><strong>Get an instant quote →</strong></a></p></article>
          <article class="review-card"><h3>Need a proof of funds letter?</h3><p>Request a POF letter so you can make cash offers and stay ahead of the competition.</p><p><a href="{ctx['POF_URL']}"><strong>Request a POF letter →</strong></a></p></article>
          <article class="review-card"><h3>Trouble logging in?</h3><p>Call or email and we'll get you sorted out.</p><p><a href="tel:+14027707950"><strong>(402) 770-7950</strong></a><br /><a href="mailto:{ctx['EMAIL']}"><strong>{ctx['EMAIL']}</strong></a></p></article>
        </div>
        <p class="map-note" style="margin-top:24px;">This portal is for Good Life Lending, a private lender in Lincoln, Nebraska. It isn't affiliated with other companies that use the GoodLife name.</p>
      </div>
    </section>
  </main>"""
    write("portal-login.html", page("portal-login", "Borrower & Investor Portal Login | Good Life Lending",
                                    "Log in to the Good Life Lending borrower and investor portal to manage your loan, draws, documents and payments.",
                                    body, ld=[_org_ld(ctx, f"{D}/portal-login", "Good Life Lending borrower and investor portal login."),
                                              _crumbs(D, "portal-login", "Portal Login")]))


# ---------------------------------------------------------------------------
GUIDE_FAQS = [
    ("Can I get a fix and flip loan with no experience?", "Yes. We work with investors on their first or second flip. We look closely at the deal, your rehab plan, your contractor and the cash you're bringing, along with your credit."),
    ("How much cash do I need for a fix and flip loan?", "It depends on the deal. We require real cash in every deal, and we'll tell you exactly what yours needs up front, before you're committed."),
    ("Do you lend outside Omaha and Lincoln?", "Yes. We fund deals across Nebraska, from Omaha and Lincoln to Columbus, Norfolk, Beatrice, Kearney, Grand Island and Scottsbluff."),
    ("Do you lend outside Nebraska?", "Not right now. We fund deals in Nebraska only."),
    ("What are Good Life Lending fix and flip loan terms in Nebraska?", "Business-purpose loans only. Leverage is up to 90% of purchase price plus 100% of rehab costs, capped at 70% of after-repair value. The rate is 18%, interest-only, with 60-day minimum interest. The term is 6 months. Origination is 1 point ($1,000 minimum). Each rehab draw has a $250 fee. Credit check is a soft pull only."),
    ("How fast can a Nebraska fix and flip loan fund?", "As little as 5 days from approval to funding. Title and appraisal timing can move that a little."),
]


def guide(ctx):
    page, write, D = ctx["page"], ctx["write"], ctx["DOMAIN"]
    slug = "nebraska-fix-and-flip-loan-guide"
    title = "Nebraska Fix and Flip Loans Explained | 5-Day Funding"
    desc = "How Nebraska fix and flip loans work: up to 90% of purchase plus 100% of rehab, capped at 70% ARV. Soft credit pull, business-purpose only, funding in as little as 5 days."
    body = _hero("Nebraska Fix &amp; Flip Loan Guide",
                 "How hard money works in Nebraska, what lenders look for, what to have ready, and how the process runs from offer to payoff. Written by a lender who's been on the borrower side.",
                 "Investor Guide") + f"""
  <main>
    <section id="answers" class="answer-section">
      <div class="container">
        <p class="section-eyebrow">Direct answers</p>
        <h2 class="section-title">Nebraska fix and flip loan answers</h2>
        <div class="answer-grid">
          <article class="answer-card">
            <h3>What the loan covers</h3>
            <p>A short-term business-purpose loan for buying a property that needs work, renovating it, then selling or refinancing. Purchase money funds at closing. Rehab money is usually held back and released in draws.</p>
          </article>
          <article class="answer-card">
            <h3>Current terms</h3>
            <p>Up to 90% of purchase plus 100% of rehab, capped at 70% ARV. 18% interest-only, 60-day minimum interest, 6-month term. Origination 1 point ($1,000 minimum). $250 per rehab draw. Soft credit pull only.</p>
          </article>
          <article class="answer-card">
            <h3>Speed and purpose</h3>
            <p>Funding in as little as 5 days from approval. We do not offer long-term rental loans, owner-occupied loans, or consumer loans. If you refinance and keep the house, that long-term loan comes from another lender.</p>
          </article>
        </div>
        <p class="related-links">See <a href="/loan-terms-faq">loan terms</a>, the <a href="/hard-money-loan-calculator">loan cost calculator</a>, <a href="/how-hard-money-rehab-draws-work-nebraska">how rehab draws work</a>, <a href="/local-vs-national-hard-money-lender-nebraska">local vs national lenders</a>, <a href="/nebraska-brrrr-loans">BRRRR loans</a>, and <a href="/pre-qualify">the 60-second check</a>.</p>
      </div>
    </section>
    <section>
      <div class="container guide">
        <nav class="guide-toc" aria-label="In this guide">
          <strong>In this guide</strong>
          <a href="#what">What a fix and flip loan is</a>
          <a href="#vs-bank">Hard money vs. a bank loan</a>
          <a href="#look-for">What we look for</a>
          <a href="#ready">What to have ready</a>
          <a href="#process">How the process works</a>
          <a href="#nebraska">Nebraska-specific tips</a>
          <a href="#mistakes">Mistakes to avoid</a>
          <a href="#faq">FAQs</a>
        </nav>
        <article class="prose guide-body">
          <h2 id="what">What is a fix and flip loan?</h2>
          <p>A fix and flip loan is short-term financing for buying a property that needs work, renovating it, and then selling it or refinancing it. Instead of a 30-year mortgage, it's built for a project that lasts months, not decades. If you refinance and keep the house as a rental, that long-term loan comes from another lender. Good Life Lending does not offer long-term rental loans.</p>
          <p>Most fix and flip loans cover two things: the purchase and the renovation. The purchase money funds at closing. The renovation money is usually held back and released in draws as the work gets done and verified.</p>

          <h2 id="vs-bank">Hard money vs. a bank loan</h2>
          <ul>
            <li><strong>Speed.</strong> Banks often take 25–40+ days to close. We can fund in as little as 5 days from approval. When a seller wants a fast close, that's the difference between getting the deal and losing it.</li>
            <li><strong>Underwriting.</strong> Banks lean on tax returns and debt-to-income ratios. A hard money lender focuses on the deal itself: the property, the after-repair value and your plan, along with your credit and the cash you're bringing.</li>
            <li><strong>Property condition.</strong> Banks often won't lend on a house that needs major work. Fix and flip lenders will, because that's the whole point.</li>
            <li><strong>Term.</strong> Hard money loans are short term and built to be paid off when you sell or refinance.</li>
            <li><strong>Cost.</strong> Hard money costs more than a bank loan. You're paying for speed and convenience, so the deal has to have enough margin to cover it.</li>
          </ul>
          <p>I got cut off by my bank once when my income didn't look right on paper. That's a big part of why Good Life Lending looks at the person and the deal together.</p>
          <p>For a side-by-side look at closing speed, rehab draws, property condition, credit checks, cost, term, exit, and owner-occupied eligibility, see <a href="/hard-money-vs-bank-loans-nebraska">hard money vs bank loans in Nebraska</a>. For how a local Nebraska lender compares with a national hard money lender, see <a href="/local-vs-national-hard-money-lender-nebraska">local vs national hard money lenders</a>. For the rehab holdback and draw steps, see <a href="/how-hard-money-rehab-draws-work-nebraska">how hard money rehab draws work</a>.</p>

          <h2 id="look-for">What we look for</h2>
          <p>We're selective. That isn't gatekeeping; it's how we make sure our borrowers succeed. Every deal we fund has these:</p>
          <ul>
            <li><strong>Decent credit.</strong> Not perfect, but a history of handling what you owe.</li>
            <li><strong>Real cash in the deal.</strong> You need skin in the game, plus reserves for surprises.</li>
            <li><strong>A solid opportunity.</strong> The purchase price plus renovation needs to leave room under the after-repair value.</li>
            <li><strong>A realistic scope of work.</strong> A line-by-line rehab budget that matches the house.</li>
            <li><strong>Experience or a plan.</strong> If it's your first flip, show us your contractor and your plan.</li>
          </ul>

          <h2 id="ready">What to have ready when you apply</h2>
          <ul>
            <li>The property address and your purchase contract (or the price you plan to offer)</li>
            <li>A scope of work and rehab budget, broken out line by line</li>
            <li>Your after-repair value estimate, with comparable sales if you have them</li>
            <li>Your exit plan: sell, or refinance and rent</li>
            <li>The LLC or other entity you'll buy in. Most investors use one; if you don't have one yet, tell us</li>
            <li>Recent bank statements showing the cash you're bringing</li>
            <li>Insurance for a vacant or under-renovation property, with the lender named on the policy</li>
          </ul>

          <h2 id="process">How the process works</h2>
          <ol class="steps-list">
            <li>Get a quick quote online or by phone</li>
            <li>Submit your full application in our portal</li>
            <li>We review the property, your numbers and you</li>
            <li>Title, insurance and closing documents come together</li>
            <li>Funding, in as little as 5 days from approval</li>
            <li>Request rehab draws as work is completed</li>
            <li>Pay off the loan when you sell or refinance</li>
          </ol>
          <p>Closings run through a title company. In Nebraska, the loan is secured by a deed of trust on the property, and it's released once the loan is paid off. Everything else happens online and over the phone, so there's no office to drive to.</p>

          <h2 id="nebraska">Nebraska-specific tips</h2>
          <ul>
            <li><strong>Every market is different.</strong> Omaha and Lincoln have the most buyers and the most competition for good houses. Smaller towns often have lower purchase prices but fewer buyers, so be conservative with your after-repair value and timeline.</li>
            <li><strong>Plan for older houses.</strong> Many of the best value-add homes in established Nebraska neighborhoods are decades old. Budget for foundations, electrical, plumbing and sewer lines, not just finishes.</li>
            <li><strong>Winter changes your timeline.</strong> Exterior work, concrete and roofing slow down in the cold months. Build that into your schedule and your holding costs.</li>
            <li><strong>Know your end buyer.</strong> A finish level that sells in west Omaha may be overkill in a small town, and the reverse is true too.</li>
          </ul>

          <h2 id="mistakes">Mistakes to avoid</h2>
          <ul>
            <li>Underestimating the rehab. Add a contingency, because something always comes up.</li>
            <li>Stretching the after-repair value to make the numbers work.</li>
            <li>Overpaying because the deal feels exciting.</li>
            <li>Having no backup plan if the house doesn't sell as fast as you hoped.</li>
            <li>Waiting to line up financing until after you're under contract. Get pre-qualified first so you can close fast.</li>
          </ul>
          <p>See current terms on our <a href="/loan-terms-faq">Loan Terms &amp; FAQ</a> page, estimate costs with the <a href="/hard-money-loan-calculator">loan cost calculator</a>, read <a href="/how-hard-money-rehab-draws-work-nebraska">how rehab draws work</a>, compare <a href="/local-vs-national-hard-money-lender-nebraska">local vs national lenders</a>, read about <a href="/nebraska-brrrr-loans">BRRRR loans</a> and <a href="/nebraska-ground-up-construction-loans">ground-up construction</a>, or check where you stand with our <a href="/pre-qualify">60-second qualification check</a>.</p>

          <h2 id="faq">Fix and flip loan FAQs</h2>
          <div class="faq-list" style="margin:16px 0 0;">
{_faq_html(GUIDE_FAQS)}
          </div>
        </article>
      </div>
    </section>

    <section id="cta">
      <div class="container">
        <h2>Have a Nebraska Flip in Mind?</h2>
        <p>Tell us about the deal. If it works, we'll move fast. If it doesn't, we'll tell you why.</p>
        <div class="cta-group">
          <a href="{ctx['APPLY_URL']}" class="btn btn-gold">Apply for a Loan</a>
          <a href="/#contact" class="btn btn-outline" style="color:#fff;border-color:rgba(255,255,255,0.4);">Get a Quote</a>
        </div>
      </div>
    </section>
  </main>"""
    article = {"@context": "https://schema.org", "@type": "Article", "headline": "Nebraska Fix & Flip Loan Guide",
               "description": desc, "url": f"{D}/{slug}", "author": {"@type": "Person", "name": "Josh Nix"},
               "publisher": {"@type": "Organization", "name": "Good Life Lending", "logo": {"@type": "ImageObject", "url": f"{D}/assets/img/logo.png"}},
               "datePublished": "2026-11-12", "dateModified": "2026-12-23", "image": f"{D}/assets/img/og-image.jpg"}
    write(f"{slug}.html", page(slug, title, desc, body, ld=[
        article, _faq_ld(GUIDE_FAQS),
        _org_ld(ctx, f"{D}/{slug}", "Good Life Lending guide to Nebraska fix and flip loans."),
        _crumbs(D, slug, "Nebraska Fix & Flip Loan Guide")]))


# ---------------------------------------------------------------------------
def _months(a, b):
    d = (datetime.date.fromisoformat(b) - datetime.date.fromisoformat(a)).days / 30.44
    m = round(d * 2) / 2
    return f"{int(m)}" if m == int(m) else f"{m:.1f}".replace(".5", "½")


def recently_funded(ctx):
    page, write, D = ctx["page"], ctx["write"], ctx["DOMAIN"]
    slug = "recently-funded"
    deals = sorted(json.loads(_read("funded_deals.json"))["deals"], key=lambda x: x["sold"], reverse=True)
    def money(v): return f"${v:,.0f}"
    cards = []
    for d in deals:
        sold = datetime.date.fromisoformat(d["sold"]).strftime("%b %Y")
        scale = d["sale"]
        cards.append(f"""          <article class="deal-snap">
            <div class="deal-snap-head"><strong>{H.escape(d['town'])}, NE</strong><span class="deal-sold">Sold {sold}</span></div>
            <div class="tl-row"><div class="tl-top"><span>Purchase price</span><span class="tl-val">{money(d['purchase'])}</span></div><div class="tl-bar"><i style="width:{d['purchase'] / scale * 100:.0f}%;background:var(--navy);"></i></div></div>
            <div class="tl-row"><div class="tl-top"><span>Renovation</span><span class="tl-val">{money(d['renovation'])}</span></div><div class="tl-bar"><i style="width:{max(d['renovation'] / scale * 100, 3):.0f}%;background:var(--blue);"></i></div></div>
            <div class="tl-row"><div class="tl-top"><span>Sale price</span><span class="tl-val tl-tag-accent">{money(d['sale'])}</span></div><div class="tl-bar"><i style="width:100%;background:var(--orange);"></i></div></div>
            <p class="deal-foot">Fix &amp; flip · Funded to sold in about {_months(d['funded'], d['sold'])} months</p>
          </article>""")
    towns = sorted({d["town"] for d in deals})
    body = _hero("Recently Funded Fix &amp; Flip Deals",
                 "Here's what real deals look like. These are Nebraska flips we funded that have since sold. We share the town and the numbers, never the borrower or the address.",
                 "Real Deals") + f"""
  <main>
    <section>
      <div class="container">
        <div class="deal-snap-grid">
{chr(10).join(cards)}
        </div>
        <p class="map-note" style="margin-top:24px;">Purchase and renovation figures come from our loan records; sale prices as recorded at payoff. Every deal is different, and past results don't guarantee future ones.</p>
        <p style="margin-top:20px;">Flipping in {", ".join(towns[:-1])} or {towns[-1]}? See our <a href="/deal-spotlights"><strong>deal spotlights</strong></a>, <a href="/nebraska-fix-and-flip-loan-guide"><strong>Nebraska fix and flip loan guide</strong></a> or <a href="/hard-money-lenders-nebraska"><strong>Nebraska fix and flip loans</strong></a>.</p>
      </div>
    </section>

    <section id="cta">
      <div class="container">
        <h2>Your Deal Could Be Next</h2>
        <p>Working on a flip in Nebraska? Tell us about it. We fund in as little as 5 days from approval.</p>
        <div class="cta-group">
          <a href="{ctx['APPLY_URL']}" class="btn btn-gold">Apply for a Loan</a>
          <a href="/#contact" class="btn btn-outline" style="color:#fff;border-color:rgba(255,255,255,0.4);">Get a Quote</a>
        </div>
      </div>
    </section>
  </main>"""
    write(f"{slug}.html", page(slug, "Recently Funded Fix & Flip Deals in Nebraska | Good Life Lending",
                               "Real Nebraska fix and flip deals funded by Good Life Lending: purchase price, renovation and sale price. Towns only, no borrower details.",
                               body, ld=[
                                   _org_ld(ctx, f"{D}/{slug}", "Recently funded Nebraska fix and flip deals from Good Life Lending."),
                                   _crumbs(D, slug, "Recently Funded")]))


def _org_ld(ctx, url, description):
    ld = {
        "@context": "https://schema.org",
        "@type": ["FinancialService", "LocalBusiness"],
        "@id": "https://goodlife-lending.com/#organization",
        "name": "Good Life Lending",
        "url": url,
        "foundingDate": "2019",
        "telephone": ctx["PHONE"],
        "email": ctx["EMAIL"],
        "address": ctx["ORG_ADDRESS"],
        "areaServed": ctx["ORG_AREA_SERVED"],
        "sameAs": ctx["ORG_SAME_AS"],
        "description": description,
    }
    enrich = ctx.get("enrich_org_schema")
    return enrich(ld) if enrich else ld


LOAN_FAQS = [
    ("What are Good Life Lending loan terms?",
     "Business-purpose loans only. Leverage is up to 90% of purchase price plus 100% of rehab costs, capped at 70% of after-repair value. The rate is 18%, interest-only, with 60-day minimum interest. The term is 6 months. Origination is 1 point ($1,000 minimum). Each rehab draw has a $250 fee. A 90-day extension is available for 1 point ($1,000 minimum)."),
    ("How much leverage do you offer, and is there an ARV cap?",
     "Up to 90% of the purchase price plus 100% of rehab costs, capped at 70% of after-repair value (ARV)."),
    ("How fast can you close?",
     "As little as 5 days from approval to funding. Title and appraisal timing can move that a little."),
    ("Do you do a hard credit pull?",
     "No. We use a soft credit pull only. We still look at credit, along with the cash in the deal and the opportunity."),
    ("What is the draw fee?",
     "$250 per rehab draw."),
    ("Can I extend the loan?",
     "Yes. A 90-day extension is available for 1 point, with a $1,000 minimum."),
    ("Do you offer rental loans or owner-occupied loans?",
     "No. We do not offer long-term rental loans, owner-occupied loans, or consumer loans. All loans are for business and investment purposes only."),
    ("Do you fund ground-up construction?",
     "Case by case. Land equity toward the down payment is also considered case by case. Experienced builders may act as their own general contractor case by case."),
    ("Do you fund BRRRR purchase and rehab?",
     "Yes. We can fund the purchase and rehab. If you keep the property as a rental, you refinance the long-term loan with another lender. We do not offer that long-term rental loan."),
    ("Do you work with brokers?",
     "Yes. We work with commercial brokers, including non-NMLS brokers. Broker fee protection is an optional add-on, up to 2% paid at closing."),
    ("Where do you lend in Nebraska?",
     "Lincoln, Omaha, and across Nebraska. We do not lend outside Nebraska right now."),
]


def loan_terms_faq(ctx):
    page, write, D = ctx["page"], ctx["write"], ctx["DOMAIN"]
    slug = "loan-terms-faq"
    title = "Loan Terms & FAQ | Good Life Lending"
    desc = "Good Life Lending loan terms and FAQs for Nebraska investors: leverage, 70% ARV cap, 18% interest-only, 6-month term, fees, soft credit pull, and what we do not finance."
    rows = [
        ("Purpose", "Business and investment only: fix and flip, BRRRR purchase and rehab, and ground-up construction case by case. No long-term rental loans, no owner-occupied loans, and no consumer loans."),
        ("Leverage", "Up to 90% of purchase price + 100% of rehab costs, capped at 70% ARV (After Repair Value)"),
        ("Interest rate", "18%, interest-only payments (60-day minimum interest)"),
        ("Term", "6 months; 90-day extension available for 1 point ($1,000 minimum)"),
        ("Origination fee", "1 point ($1,000 minimum)"),
        ("Draw fee", "$250 per rehab draw"),
        ("Other fees", "No junk or hidden underwriting fees"),
        ("Credit check", "Soft credit pull only"),
        ("Construction / land", "Ground-up construction considered case by case; land equity toward down payment considered case by case; experienced builders may act as their own GC case by case"),
        ("Brokers", "Works with commercial brokers (including non-NMLS); broker fee protection available as an optional add-on (up to 2% paid at closing)"),
        ("Closing speed", "As little as 5 days from approval to funding"),
        ("Service area", "Lincoln, Omaha, and across Nebraska"),
    ]
    table = "\n".join(
        f'            <tr><td>{H.escape(k)}</td><td>{H.escape(v)}</td></tr>' for k, v in rows)
    body = _hero("Loan Terms &amp; FAQ",
                 "Plain answers on how our loans work. Every deal is still subject to underwriting. This page is not a commitment to lend.",
                 "For Nebraska Investors") + f"""
  <main>
    <section>
      <div class="container">
        <p class="section-eyebrow">Current terms</p>
        <h2 class="section-title">Loan Terms Summary</h2>
        <p class="section-lead">These are the terms we use for business-purpose investor loans in Nebraska. If a deal is a fit, we'll confirm the numbers for that property before you commit.</p>
        <div class="terms-wrap">
          <table class="terms-table">
            <tbody>
{table}
            </tbody>
          </table>
        </div>
        <p class="map-note">We look for decent credit, real cash in the deal, and a solid opportunity. We do not fund everyone.</p>
      </div>
    </section>

    <section id="faq" style="background:var(--bg-light);">
      <div class="container">
        <p class="section-eyebrow">Common Questions</p>
        <h2 class="section-title">Loan Terms FAQs</h2>
        <div class="faq-list">
{_faq_html(LOAN_FAQS)}
        </div>
        <p style="margin-top:24px;">Have a deal to talk through? Call <a href="tel:+14027707950"><strong>{H.escape(ctx["PHONE"])}</strong></a> or <a href="/#contact"><strong>get an instant quote</strong></a>. You can also estimate costs on the <a href="/hard-money-loan-calculator"><strong>loan cost calculator</strong></a>, compare <a href="/hard-money-vs-bank-loans-nebraska"><strong>hard money vs bank loans</strong></a>, compare <a href="/local-vs-national-hard-money-lender-nebraska"><strong>local vs national lenders</strong></a>, read <a href="/how-hard-money-rehab-draws-work-nebraska"><strong>how rehab draws work</strong></a>, or read about <a href="/nebraska-brrrr-loans"><strong>BRRRR loans</strong></a> and <a href="/nebraska-ground-up-construction-loans"><strong>ground-up construction</strong></a>.</p>
      </div>
    </section>

    <section id="cta">
      <div class="container">
        <h2>Ready to Talk About a Deal?</h2>
        <p>Tell us about the property and your plan. If it works, we'll move fast. If it doesn't, we'll tell you why.</p>
        <div class="cta-group">
          <a href="{ctx['APPLY_URL']}" class="btn btn-gold">Apply for a Loan</a>
          <a href="/#contact" class="btn btn-outline" style="color:#fff;border-color:rgba(255,255,255,0.4);">Get a Quote</a>
        </div>
      </div>
    </section>
  </main>"""
    write(f"{slug}.html", page(slug, title, desc, body, ld=[
        _org_ld(ctx, f"{D}/{slug}", "Good Life Lending publishes current business-purpose loan terms for Nebraska real estate investors."),
        _faq_ld(LOAN_FAQS),
        _crumbs(D, slug, "Loan Terms & FAQ"),
    ]))


def deal_spotlights(ctx):
    page, write, D = ctx["page"], ctx["write"], ctx["DOMAIN"]
    slug = "deal-spotlights"
    title = "Deal Spotlights | Funded Nebraska Projects | Good Life Lending"
    desc = "Recent Nebraska fix and flip projects funded by Good Life Lending. Towns and project notes only, never borrower names or street addresses."
    body = _hero("Deal Spotlights",
                 "A closer look at recent Nebraska projects we funded. We share the town and the work, never the borrower or the street address.",
                 "Funded Projects") + f"""
  <main>
    <section>
      <div class="container">
        <div class="spotlight-grid">
          <article class="spotlight-card">
            <p class="section-eyebrow">Omaha Fix &amp; Flip</p>
            <h2 class="section-title">Omaha Fix &amp; Flip</h2>
            <p>Good Life Lending closed a $200,000 fix and flip loan in Omaha in December 2026. Within 16 days of closing, the investor cleared the house, painted the interior, and sanded the hardwood floors to keep the rehab moving on schedule.</p>
            <p>This is a short-term purchase and rehab loan. The investor's plan is to finish the work and sell or refinance, not to hold a long-term rental loan with us.</p>
          </article>
          <article class="spotlight-card">
            <p class="section-eyebrow">Nebraska City Fix &amp; Flip</p>
            <h2 class="section-title">Nebraska City Fix &amp; Flip</h2>
            <p>This was a single-family fix and flip in Nebraska City, NE, financed with Good Life Lending purchase and rehab funds. The investor bought the house, completed a full rehab, and sold it.</p>
            <p>After rehab, closing costs, realtor fees, and interest, the investor cleared roughly $45,000. Every deal is different, and past results don't guarantee future ones.</p>
          </article>
        </div>
        <p class="map-note" style="margin-top:24px;">Towns and project notes only. We never publish borrower names or street addresses. For sold flips with purchase, renovation, and sale numbers, see <a href="/recently-funded">Recently Funded</a>.</p>
      </div>
    </section>

    <section id="cta">
      <div class="container">
        <h2>Working on a Nebraska Flip?</h2>
        <p>Tell us about the property and your plan. We fund in as little as 5 days from approval.</p>
        <div class="cta-group">
          <a href="{ctx['APPLY_URL']}" class="btn btn-gold">Apply for a Loan</a>
          <a href="/loan-terms-faq" class="btn btn-outline" style="color:#fff;border-color:rgba(255,255,255,0.4);">See Loan Terms</a>
        </div>
      </div>
    </section>
  </main>"""
    write(f"{slug}.html", page(slug, title, desc, body, ld=[
        _org_ld(ctx, f"{D}/{slug}", "Good Life Lending shares town-level spotlights of funded Nebraska fix and flip projects."),
        _crumbs(D, slug, "Deal Spotlights"),
    ]))


def calculator(ctx):
    page, write, D = ctx["page"], ctx["write"], ctx["DOMAIN"]
    slug = "hard-money-loan-calculator"
    title = "Nebraska Hard Money Loan Cost Calculator | Good Life Lending"
    desc = "Estimate Good Life Lending hard money costs in Nebraska: max loan, origination, 18% interest-only payments, draw fees, and optional 90-day extension."
    faqs = [
        ("How much does a hard money loan cost in Nebraska?",
         "On a sample Nebraska deal with a $180,000 purchase, $40,000 rehab, and $280,000 ARV, the 70% ARV cap limits the loan to $196,000. Estimated costs for a 5-month hold with 3 draws and no extension are $1,960 origination, $14,700 interest, and $750 in draw fees, for $17,410 in financing costs. Actual deals vary and are subject to underwriting."),
        ("How is the max loan amount calculated?",
         "The max loan is the lesser of 90% of purchase price plus 100% of rehab costs, or 70% of after-repair value. If 70% of ARV is lower, that cap is the binding limit and you bring more cash to closing."),
        ("What interest rate and fees does the calculator use?",
         "18% interest-only, with a 60-day (2-month) minimum interest charge. Origination is 1 point with a $1,000 minimum. Each rehab draw is $250. An optional 90-day extension is 1 point with a $1,000 minimum."),
        ("Is the calculator a loan approval?",
         "No. Results are estimates only. Every loan is subject to underwriting, cash requirements, and deal quality review. This is not a commitment to lend."),
    ]
    body = _hero("Nebraska Hard Money Loan Cost Calculator",
                 "Estimate max loan amount, fees, and interest using Good Life Lending's current terms. Results are estimates, not a quote or a commitment to lend.",
                 "Investor Tool") + f"""
  <main>
    <section>
      <div class="container calc-layout">
        <form class="card calc-form" id="loan-calculator" action="#" method="get">
          <h2 class="section-title" style="font-size:24px;">Enter the deal</h2>
          <label>Purchase price
            <input type="number" id="purchase" name="purchase" min="0" step="1000" value="180000" inputmode="decimal" />
          </label>
          <label>Rehab budget
            <input type="number" id="rehab" name="rehab" min="0" step="1000" value="40000" inputmode="decimal" />
          </label>
          <label>After repair value (ARV)
            <input type="number" id="arv" name="arv" min="0" step="1000" value="280000" inputmode="decimal" />
          </label>
          <label>Expected hold time (months)
            <input type="number" id="hold" name="hold" min="1" max="12" step="1" value="5" inputmode="numeric" />
          </label>
          <label>Number of rehab draws
            <input type="number" id="draws" name="draws" min="0" max="20" step="1" value="3" inputmode="numeric" />
          </label>
          <label class="calc-check">
            <input type="checkbox" id="extension" name="extension" />
            Optional 90-day extension (1 point, $1,000 minimum)
          </label>
          <p class="map-note">Defaults match the worked example below. Hold time default is 5 months, inside a typical 4 to 6 month flip.</p>
        </form>
        <div class="card calc-results" aria-live="polite">
          <h2 class="section-title" style="font-size:24px;">Estimated results</h2>
          <p class="calc-flag" id="arv-flag" hidden>The 70% ARV cap is the binding limit on this deal. Max loan is lower than 90% of purchase plus rehab.</p>
          <dl class="calc-dl">
            <div><dt>Max loan amount</dt><dd id="out-loan">$0</dd></div>
            <div><dt>Estimated cash needed at closing</dt><dd id="out-cash">$0</dd></div>
            <div><dt>Origination fee</dt><dd id="out-orig">$0</dd></div>
            <div><dt>Monthly interest-only payment</dt><dd id="out-monthly">$0</dd></div>
            <div><dt>Total estimated interest</dt><dd id="out-interest">$0</dd></div>
            <div><dt>Estimated rehab draw fees</dt><dd id="out-draws">$0</dd></div>
            <div><dt>Optional 90-day extension fee</dt><dd id="out-ext">$0</dd></div>
            <div class="calc-total"><dt>Total estimated financing cost</dt><dd id="out-total">$0</dd></div>
          </dl>
          <p class="map-note">Cash at closing is the purchase down payment plus origination. Title, insurance, and other closing costs are extra. Interest uses at least 2 months because of the 60-day minimum.</p>
          <div class="cta-group" style="margin-top:20px;">
            <a href="/pre-qualify" class="btn btn-gold">Do You Qualify?</a>
            <a href="{ctx['APPLY_URL']}" class="btn btn-primary">Apply for a Loan</a>
          </div>
        </div>
      </div>
    </section>

    <section style="background:var(--bg-light);">
      <div class="container prose" style="max-width:820px;">
        <p class="section-eyebrow">Worked example</p>
        <h2 class="section-title">Sample Nebraska deal, with the math written out</h2>
        <p>This example uses a $180,000 purchase, a $40,000 rehab budget, and a $280,000 after-repair value. Hold time is 5 months. The investor expects 3 rehab draws and does not take the extension.</p>
        <ul>
          <li>90% of purchase plus rehab: 0.90 x $180,000 + $40,000 = $202,000</li>
          <li>70% of ARV: 0.70 x $280,000 = $196,000</li>
          <li>Max loan amount: the lesser of those two figures, so $196,000. The 70% ARV cap is the binding limit.</li>
          <li>Purchase advance at closing: $196,000 minus the $40,000 rehab holdback = $156,000</li>
          <li>Down payment: $180,000 minus $156,000 = $24,000</li>
          <li>Origination: 1% of $196,000 = $1,960 (above the $1,000 minimum)</li>
          <li>Estimated cash needed at closing: $24,000 + $1,960 = $25,960, plus title, insurance, and other closing costs</li>
          <li>Monthly interest-only payment: $196,000 x 0.18 / 12 = $2,940</li>
          <li>Total estimated interest for 5 months: $2,940 x 5 = $14,700. The 60-day minimum does not add extra interest here because the hold is longer than 2 months.</li>
          <li>Rehab draw fees: 3 x $250 = $750</li>
          <li>Extension fee: $0 in this example</li>
          <li>Total estimated financing cost: $1,960 + $14,700 + $750 = $17,410</li>
        </ul>
        <p>Good Life Lending terms used here: up to 90% of purchase price + 100% of rehab costs, capped at 70% ARV; 18% interest-only with 60-day minimum interest; 6-month term; origination 1 point ($1,000 minimum); $250 per rehab draw; optional 90-day extension for 1 point ($1,000 minimum). Soft credit pull only. Business-purpose loans only. We do not offer long-term rental loans.</p>
        <p>See the full term sheet on <a href="/loan-terms-faq">Loan Terms &amp; FAQ</a>, compare <a href="/hard-money-vs-bank-loans-nebraska">hard money vs bank loans</a>, read about BRRRR purchase and rehab on <a href="/nebraska-brrrr-loans">Nebraska BRRRR loans</a>, or start with the <a href="/pre-qualify">60-second check</a>.</p>
      </div>
    </section>

    <section id="faq">
      <div class="container">
        <p class="section-eyebrow">Common Questions</p>
        <h2 class="section-title">Calculator FAQs</h2>
        <div class="faq-list">
{_faq_html(faqs)}
        </div>
      </div>
    </section>

    <section id="cta">
      <div class="container">
        <h2>Want Numbers on a Real Deal?</h2>
        <p>Send the property and your plan. If it works, we'll confirm terms. If it doesn't, we'll tell you why.</p>
        <div class="cta-group">
          <a href="/pre-qualify" class="btn btn-gold">Do You Qualify?</a>
          <a href="{ctx['APPLY_URL']}" class="btn btn-outline" style="color:#fff;border-color:rgba(255,255,255,0.4);">Apply for a Loan</a>
        </div>
      </div>
    </section>
  </main>
  <script>
  (function () {{
    function num(id) {{
      var v = parseFloat(document.getElementById(id).value);
      return isFinite(v) && v > 0 ? v : 0;
    }}
    function money(n) {{
      return n.toLocaleString("en-US", {{ style: "currency", currency: "USD", maximumFractionDigits: 0 }});
    }}
    function calc() {{
      var purchase = num("purchase");
      var rehab = num("rehab");
      var arv = num("arv");
      var months = Math.max(num("hold"), 0);
      var draws = Math.max(parseInt(document.getElementById("draws").value, 10) || 0, 0);
      var extension = document.getElementById("extension").checked;
      var leverageLoan = 0.90 * purchase + rehab;
      var arvCap = 0.70 * arv;
      var loan = Math.min(leverageLoan, arvCap);
      if (loan < 0) loan = 0;
      var arvBinds = arv > 0 && arvCap + 0.5 < leverageLoan;
      var orig = loan > 0 ? Math.max(0.01 * loan, 1000) : 0;
      var monthly = loan * 0.18 / 12;
      var interestMonths = Math.max(months, 2);
      var interest = monthly * interestMonths;
      var drawFees = draws * 250;
      var extFee = extension && loan > 0 ? Math.max(0.01 * loan, 1000) : 0;
      var rehabHoldback = Math.min(rehab, loan);
      var purchaseAdvance = Math.min(Math.max(loan - rehabHoldback, 0), 0.90 * purchase, purchase);
      var cashDown = Math.max(purchase - purchaseAdvance, 0);
      var cashClose = cashDown + orig;
      var total = orig + interest + drawFees + extFee;
      document.getElementById("arv-flag").hidden = !arvBinds;
      document.getElementById("out-loan").textContent = money(loan);
      document.getElementById("out-cash").textContent = money(cashClose);
      document.getElementById("out-orig").textContent = money(orig);
      document.getElementById("out-monthly").textContent = money(monthly);
      document.getElementById("out-interest").textContent = money(interest);
      document.getElementById("out-draws").textContent = money(drawFees);
      document.getElementById("out-ext").textContent = money(extFee);
      document.getElementById("out-total").textContent = money(total);
    }}
    ["purchase", "rehab", "arv", "hold", "draws", "extension"].forEach(function (id) {{
      document.getElementById(id).addEventListener("input", calc);
      document.getElementById(id).addEventListener("change", calc);
    }});
    document.getElementById("loan-calculator").addEventListener("submit", function (e) {{
      e.preventDefault();
      calc();
    }});
    calc();
  }})();
  </script>"""
    write(f"{slug}.html", page(slug, title, desc, body, ld=[
        _org_ld(ctx, f"{D}/{slug}", "Good Life Lending Nebraska hard money loan cost calculator using current business-purpose loan terms."),
        _faq_ld(faqs),
        _crumbs(D, slug, "Hard Money Loan Cost Calculator"),
    ]))


BRRRR_FAQS = [
    ("Does Good Life Lending finance BRRRR deals in Nebraska?",
     "Yes. We finance the buy and rehab phases of a BRRRR project. After the work is done, you refinance the long-term hold with another lender."),
    ("Do you offer the long-term rental loan after a BRRRR rehab?",
     "No. Good Life Lending does not offer long-term rental loans. We also do not offer owner-occupied loans or consumer loans."),
    ("What terms apply to the buy and rehab phase?",
     "Up to 90% of purchase price plus 100% of rehab costs, capped at 70% ARV. Rate is 18%, interest-only, with 60-day minimum interest. Term is 6 months. Soft credit pull only. Funding in as little as 5 days from approval."),
    ("Do you do a hard credit pull on BRRRR loans?",
     "No. We use a soft credit pull only. We still look at credit, along with the cash in the deal and the opportunity."),
]


def brrrr_loans(ctx):
    page, write, D = ctx["page"], ctx["write"], ctx["DOMAIN"]
    slug = "nebraska-brrrr-loans"
    title = "Nebraska BRRRR Loans | Buy and Rehab Financing"
    desc = "Good Life Lending finances the buy and rehab phases of Nebraska BRRRR projects. Up to 90% of purchase plus 100% of rehab, capped at 70% ARV. We do not offer long-term rental loans."
    body = _hero("Nebraska BRRRR Loans",
                 "We fund the buy and rehab phases of a BRRRR project. After the work, you refinance the long-term hold with another lender. We do not offer long-term rental loans.",
                 "Buy and Rehab Financing") + f"""
  <main>
    <section id="answers" class="answer-section">
      <div class="container">
        <p class="section-eyebrow">Direct answers</p>
        <h2 class="section-title">How BRRRR financing works here</h2>
        <div class="answer-grid">
          <article class="answer-card">
            <h3>What we fund</h3>
            <p>The Buy and Rehab phases. Up to 90% of purchase price + 100% of rehab costs, capped at 70% ARV. 6-month term. 18% interest-only. Soft credit pull only.</p>
          </article>
          <article class="answer-card">
            <h3>What we do not fund</h3>
            <p>Good Life Lending does not offer long-term rental loans. We also do not offer owner-occupied loans or consumer loans. The refinance after rehab is with another lender.</p>
          </article>
          <article class="answer-card">
            <h3>Speed and credit</h3>
            <p>Funding in as little as 5 days from approval. Credit check is a soft pull only. Requirements are still decent credit, real cash in the deal, and a solid opportunity.</p>
          </article>
        </div>
      </div>
    </section>

    <section>
      <div class="container prose" style="max-width:820px;">
        <h2 class="section-title">Buy, rehab, then refinance with another lender</h2>
        <p>BRRRR stands for buy, rehab, rent, refinance, repeat. Good Life Lending can finance the first two steps on a Nebraska investment property: the purchase and the rehab. That loan is short-term and business-purpose. It is built to be paid off when you sell or refinance.</p>
        <p>If the plan is to rent the house and hold it, the long-term rental loan comes from another lender after the rehab. We do not offer that loan. Saying that up front saves everyone time.</p>
        <h2>Terms for the buy and rehab phase</h2>
        <ul>
          <li>Leverage: up to 90% of purchase price + 100% of rehab costs, capped at 70% ARV</li>
          <li>Interest rate: 18%, interest-only payments (60-day minimum interest)</li>
          <li>Term: 6 months; 90-day extension available for 1 point ($1,000 minimum)</li>
          <li>Origination fee: 1 point ($1,000 minimum)</li>
          <li>Draw fee: $250 per rehab draw</li>
          <li>Credit check: soft credit pull only</li>
          <li>Closing speed: as little as 5 days from approval to funding</li>
        </ul>
        <p>Every deal is still subject to underwriting. Terms can vary by project. This page is not a commitment to lend.</p>
        <p>Estimate costs on the <a href="/hard-money-loan-calculator">loan cost calculator</a>, read the full <a href="/loan-terms-faq">loan terms</a>, or see town-level projects on <a href="/deal-spotlights">deal spotlights</a>.</p>
      </div>
    </section>

    <section id="faq" style="background:var(--bg-light);">
      <div class="container">
        <p class="section-eyebrow">Common Questions</p>
        <h2 class="section-title">BRRRR loan FAQs</h2>
        <div class="faq-list">
{_faq_html(BRRRR_FAQS)}
        </div>
      </div>
    </section>

    <section id="cta">
      <div class="container">
        <h2>Have a Nebraska BRRRR Deal?</h2>
        <p>Tell us about the purchase and the rehab. If the buy and rehab phase is a fit, we'll move fast.</p>
        <div class="cta-group">
          <a href="{ctx['APPLY_URL']}" class="btn btn-gold">Apply for a Loan</a>
          <a href="/pre-qualify" class="btn btn-outline" style="color:#fff;border-color:rgba(255,255,255,0.4);">Do You Qualify?</a>
        </div>
      </div>
    </section>
  </main>"""
    write(f"{slug}.html", page(slug, title, desc, body, ld=[
        _org_ld(ctx, f"{D}/{slug}", "Good Life Lending finances the buy and rehab phases of Nebraska BRRRR projects and does not offer long-term rental loans."),
        _faq_ld(BRRRR_FAQS),
        _crumbs(D, slug, "Nebraska BRRRR Loans"),
    ]))


GROUND_UP_FAQS = [
    ("Does Good Life Lending fund ground-up construction in Nebraska?",
     "Case by case. We evaluate ground-up construction loans in Nebraska individually. These are business-purpose residential projects, not owner-occupied or consumer construction loans."),
    ("Can land equity count toward the down payment?",
     "Case by case. We consider land equity toward the down payment on ground-up projects case by case."),
    ("Can an experienced builder act as their own general contractor?",
     "Case by case. Experienced builders may act as their own GC case by case."),
    ("Do you do a hard credit pull on construction loans?",
     "No. We use a soft credit pull only. We still look at credit, along with the cash in the deal and the opportunity."),
    ("Do you offer long-term rental loans after construction?",
     "No. Good Life Lending does not offer long-term rental loans, owner-occupied loans, or consumer loans."),
]


def ground_up_loans(ctx):
    page, write, D = ctx["page"], ctx["write"], ctx["DOMAIN"]
    slug = "nebraska-ground-up-construction-loans"
    title = "Nebraska Ground-Up Construction Loans | Good Life Lending"
    desc = "Good Life Lending evaluates Nebraska ground-up construction loans case by case. Land equity toward the down payment and borrower-as-GC are also case by case. Soft credit pull. Business-purpose only."
    body = _hero("Nebraska Ground-Up Construction Loans",
                 "We evaluate ground-up construction loans in Nebraska case by case. Land equity toward the down payment and experienced builders acting as their own GC are also case by case.",
                 "Business-Purpose Construction") + f"""
  <main>
    <section id="answers" class="answer-section">
      <div class="container">
        <p class="section-eyebrow">Direct answers</p>
        <h2 class="section-title">Ground-up construction answers</h2>
        <div class="answer-grid">
          <article class="answer-card">
            <h3>Case by case</h3>
            <p>Good Life Lending evaluates ground-up construction loans in Nebraska case by case. We look at the builder, the budget, the land, and the exit.</p>
          </article>
          <article class="answer-card">
            <h3>Land equity and GC</h3>
            <p>Land equity toward the down payment is considered case by case. Experienced builders may act as their own general contractor case by case.</p>
          </article>
          <article class="answer-card">
            <h3>Purpose and credit</h3>
            <p>Business-purpose residential projects only. Soft credit pull only. We do not offer owner-occupied construction loans, consumer loans, or long-term rental loans.</p>
          </article>
        </div>
      </div>
    </section>

    <section>
      <div class="container prose" style="max-width:820px;">
        <h2 class="section-title">What we review on a ground-up deal</h2>
        <p>Ground-up is not a standard flip file. We look at the lot or land position, the plans and budget, the builder's experience, and how the project gets paid off. Some deals fit. Some do not. We'll tell you which.</p>
        <ul>
          <li>Ground-up construction: considered case by case</li>
          <li>Land equity toward the down payment: considered case by case</li>
          <li>Experienced builders acting as their own GC: considered case by case</li>
          <li>Credit check: soft credit pull only</li>
          <li>Purpose: business-purpose residential investment projects</li>
          <li>Funding speed: as little as 5 days from approval, when the file is ready</li>
        </ul>
        <p>If a construction loan is approved, pricing and structure still follow underwriting. Current investor loan terms, including leverage, rate, fees, and the 6-month term, are on the <a href="/loan-terms-faq">Loan Terms &amp; FAQ</a> page. Construction draws and timelines can differ from a rehab, so we confirm those on the specific project.</p>
        <p>We do not offer long-term rental loans after the build. If you plan to hold the finished property as a rental, that long-term loan comes from another lender.</p>
        <p>Related pages: <a href="/nebraska-brrrr-loans">BRRRR loans</a>, <a href="/hard-money-loan-calculator">loan cost calculator</a>, <a href="/deal-spotlights">deal spotlights</a>, and the <a href="/pre-qualify">60-second check</a>.</p>
      </div>
    </section>

    <section id="faq" style="background:var(--bg-light);">
      <div class="container">
        <p class="section-eyebrow">Common Questions</p>
        <h2 class="section-title">Ground-up construction FAQs</h2>
        <div class="faq-list">
{_faq_html(GROUND_UP_FAQS)}
        </div>
      </div>
    </section>

    <section id="cta">
      <div class="container">
        <h2>Have a Nebraska Build in Mind?</h2>
        <p>Send the land, plans, budget, and your experience. We'll tell you if it's a fit.</p>
        <div class="cta-group">
          <a href="{ctx['APPLY_URL']}" class="btn btn-gold">Apply for a Loan</a>
          <a href="/#contact" class="btn btn-outline" style="color:#fff;border-color:rgba(255,255,255,0.4);">Get a Quote</a>
        </div>
      </div>
    </section>
  </main>"""
    write(f"{slug}.html", page(slug, title, desc, body, ld=[
        _org_ld(ctx, f"{D}/{slug}", "Good Life Lending evaluates Nebraska ground-up construction loans case by case for business-purpose residential projects."),
        _faq_ld(GROUND_UP_FAQS),
        _crumbs(D, slug, "Nebraska Ground-Up Construction Loans"),
    ]))


VS_BANK_FAQS = [
    ("What is the difference between a hard money loan and a bank loan in Nebraska?",
     "A hard money loan is short-term, business-purpose financing built for an investment property that needs work or a fast close. A bank loan is usually longer-term, cheaper, and slower, and it often requires a property in livable condition plus more income paperwork."),
    ("When is a bank loan the better fit?",
     "A traditional bank loan is often the better fit for a long-term hold or rental, a turnkey stabilized property, a slower closing timeline, or an owner-occupied purchase. Good Life Lending does not offer those loans."),
    ("When does a Nebraska hard money loan make more sense?",
     "Hard money can make sense when the house needs rehab, the seller wants a fast close, or the deal is a short-term investment project. The higher cost has to fit the margin. Funding can happen in as little as 5 days from approval."),
    ("What does a Good Life Lending hard money loan cost on a sample Nebraska deal?",
     "On a sample deal with a $180,000 purchase, $40,000 rehab, and $280,000 ARV, the 70% ARV cap limits the loan to $196,000. For a 5-month hold with 3 draws and no extension, estimated financing costs are $1,960 origination, $14,700 interest at 18% interest-only, and $750 in draw fees, for $17,410. The 60-day minimum interest applies if the loan is paid off sooner. Actual deals vary and are subject to underwriting."),
    ("Does Good Life Lending offer long-term rental loans or owner-occupied loans?",
     "No. Good Life Lending does not offer long-term rental loans, owner-occupied loans, or consumer loans. If you refinance and keep the house, that long-term loan comes from another lender."),
    ("Do you do a hard credit pull?",
     "No. We use a soft credit pull only. We still look at credit, along with the cash in the deal and the opportunity."),
]


def vs_bank_loans(ctx):
    page, write, D = ctx["page"], ctx["write"], ctx["DOMAIN"]
    slug = "hard-money-vs-bank-loans-nebraska"
    title = "Hard Money vs Bank Loans in Nebraska | Good Life Lending"
    desc = "Compare Nebraska hard money loans and traditional bank loans: closing speed, rehab draws, property condition, credit, cost, term, and when each option fits."
    rows = [
        ("Closing speed", "Often 25-40+ days, depending on the bank and the file.", "As little as 5 days from approval to funding. Title and appraisal timing can move that a little."),
        ("Rehab draws", "Many banks do not fund a rehab holdback with draws.", "Purchase money funds at closing. Rehab is usually held back and released in draws. Each draw is $250."),
        ("Property condition", "Often needs to be livable or close to it.", "Built for houses that need work, if the after-repair numbers make sense."),
        ("Credit check", "Typically a hard pull, plus income and debt-to-income review.", "Soft credit pull only. Decent credit is still required, along with real cash in the deal and a solid opportunity."),
        ("Interest rate and fees", "Usually a lower rate and a different fee structure. Ask the bank for a written quote.", "18% interest-only, 60-day minimum interest. Origination 1 point ($1,000 minimum). $250 per rehab draw. No junk or hidden underwriting fees."),
        ("Loan term", "Often years, sometimes decades, depending on the product.", "6 months. A 90-day extension is available for 1 point ($1,000 minimum)."),
        ("Exit strategy", "Often a long-term hold, rental, or owner-occupied stay.", "Sell, or refinance with another lender. Good Life Lending does not offer the long-term rental loan."),
        ("Owner-occupied eligibility", "Yes, for consumer mortgages that fit bank rules.", "No. Business-purpose investment loans only. No owner-occupied loans and no consumer loans."),
    ]
    table_rows = "\n".join(
        f"            <tr><td>{H.escape(k)}</td><td>{H.escape(bank)}</td><td>{H.escape(gll)}</td></tr>"
        for k, bank, gll in rows)
    body = _hero("Hard Money vs Bank Loans in Nebraska",
                 "A hard money loan is short-term investor financing. A bank loan is usually cheaper and slower. The right choice depends on the property, the timeline, and whether you plan to live in the house or hold it long term.",
                 "Investor Comparison") + f"""
  <main>
    <section id="answers" class="answer-section">
      <div class="container">
        <p class="section-eyebrow">Direct answers</p>
        <h2 class="section-title">Which loan fits the deal</h2>
        <div class="answer-grid">
          <article class="answer-card">
            <h3>The difference</h3>
            <p>Hard money is short-term, business-purpose financing for an investment property. A bank loan is usually longer-term, lower cost, and slower to close, with more rules on income and property condition.</p>
          </article>
          <article class="answer-card">
            <h3>When hard money can fit</h3>
            <p>A Nebraska investment deal that needs rehab, a fast close, or a short hold. Good Life Lending terms: up to 90% of purchase plus 100% of rehab, capped at 70% ARV. 18% interest-only. 6-month term. Soft credit pull only.</p>
          </article>
          <article class="answer-card">
            <h3>When a bank is the better fit</h3>
            <p>A long-term hold or rental, a turnkey stabilized property, a slower closing timeline, or an owner-occupied purchase. Good Life Lending does not offer those loans.</p>
          </article>
        </div>
        <p class="related-links">See <a href="/loan-terms-faq">loan terms</a>, the <a href="/hard-money-loan-calculator">loan cost calculator</a>, the <a href="/nebraska-fix-and-flip-loan-guide">fix and flip loan guide</a>, <a href="/local-vs-national-hard-money-lender-nebraska">local vs national lenders</a>, <a href="/how-hard-money-rehab-draws-work-nebraska">how rehab draws work</a>, the <a href="/pre-qualify">60-second check</a>, or <a href="/apply">apply for a loan</a>.</p>
      </div>
    </section>

    <section>
      <div class="container">
        <p class="section-eyebrow">Side by side</p>
        <h2 class="section-title">Hard money vs a traditional bank loan</h2>
        <p class="section-lead">This table compares a typical bank process with Good Life Lending's current business-purpose terms. Bank products vary. Ask any lender for a written quote on your deal.</p>
        <div class="compare-wrap">
          <table class="compare-table">
            <thead>
              <tr><th>Topic</th><th>Traditional bank loan</th><th>Good Life Lending hard money</th></tr>
            </thead>
            <tbody>
{table_rows}
            </tbody>
          </table>
        </div>
      </div>
    </section>

    <section style="background:var(--bg-light);">
      <div class="container prose" style="max-width:820px;">
        <h2 class="section-title">When a traditional bank loan is the better fit</h2>
        <p>Hard money is not the right tool for every Nebraska deal. A bank loan is often the better fit when:</p>
        <ul>
          <li><strong>You plan a long-term hold or rental.</strong> A 6-month interest-only loan is built to be paid off. If you want to keep the house for years, a long-term bank or rental loan from another lender is usually the cheaper path.</li>
          <li><strong>The property is turnkey and stabilized.</strong> If the house is already livable and you do not need rehab draws, you may not need to pay for short-term investor financing.</li>
          <li><strong>You can wait on a slower close.</strong> If the seller is fine with 25-40+ days and the file is clean, a bank timeline can work and usually costs less.</li>
          <li><strong>You will live in the house.</strong> Owner-occupied purchases belong with a consumer mortgage lender. Good Life Lending does not make owner-occupied loans or consumer loans.</li>
        </ul>
        <p>If the deal is a short-term investment project, the house needs work, or the close has to happen quickly, hard money can be the tool that matches the job. The margin still has to cover the higher cost.</p>
      </div>
    </section>

    <section>
      <div class="container prose" style="max-width:820px;">
        <p class="section-eyebrow">Worked example</p>
        <h2 class="section-title">Sample Nebraska investor cost, using current terms</h2>
        <p>This example uses a $180,000 purchase, a $40,000 rehab budget, and a $280,000 after-repair value. Hold time is 5 months. The investor expects 3 rehab draws and does not take the extension. These are Good Life Lending terms: 18% interest-only, 1 point origination ($1,000 minimum), 60-day minimum interest, and a $250 draw fee.</p>
        <ul>
          <li>90% of purchase plus rehab: 0.90 x $180,000 + $40,000 = $202,000</li>
          <li>70% of ARV: 0.70 x $280,000 = $196,000</li>
          <li>Max loan amount: the lesser of those two figures, so $196,000. The 70% ARV cap is the binding limit.</li>
          <li>Origination: 1% of $196,000 = $1,960 (above the $1,000 minimum)</li>
          <li>Monthly interest-only payment: $196,000 x 0.18 / 12 = $2,940</li>
          <li>Total estimated interest for 5 months: $2,940 x 5 = $14,700. The 60-day minimum does not add extra interest here because the hold is longer than 2 months.</li>
          <li>Rehab draw fees: 3 x $250 = $750</li>
          <li>Total estimated financing cost: $1,960 + $14,700 + $750 = $17,410</li>
        </ul>
        <p>If the same loan paid off in 30 days, the 60-day minimum would still charge 2 months of interest. Title, insurance, and other closing costs are extra. Every deal is subject to underwriting. This is not a commitment to lend.</p>
        <p>Run your own numbers on the <a href="/hard-money-loan-calculator">loan cost calculator</a>, read the full <a href="/loan-terms-faq">loan terms</a>, or start with the <a href="/pre-qualify">60-second check</a>.</p>
      </div>
    </section>

    <section id="faq" style="background:var(--bg-light);">
      <div class="container">
        <p class="section-eyebrow">Common Questions</p>
        <h2 class="section-title">Hard money vs bank loan FAQs</h2>
        <div class="faq-list">
{_faq_html(VS_BANK_FAQS)}
        </div>
      </div>
    </section>

    <section id="cta">
      <div class="container">
        <h2>Have a Nebraska Investment Deal?</h2>
        <p>Tell us about the property and your plan. If a short-term business-purpose loan is a fit, we'll move fast. If a bank loan is the better path, we'll say so.</p>
        <div class="cta-group">
          <a href="{ctx['APPLY_URL']}" class="btn btn-gold">Apply for a Loan</a>
          <a href="/pre-qualify" class="btn btn-outline" style="color:#fff;border-color:rgba(255,255,255,0.4);">Do You Qualify?</a>
        </div>
      </div>
    </section>
  </main>"""
    write(f"{slug}.html", page(slug, title, desc, body, ld=[
        _org_ld(ctx, f"{D}/{slug}", "Good Life Lending comparison of Nebraska hard money loans and traditional bank loans for real estate investors."),
        _faq_ld(VS_BANK_FAQS),
        _crumbs(D, slug, "Hard Money vs Bank Loans"),
    ]))


LOCAL_VS_NATIONAL_FAQS = [
    ("What is the difference between a local Nebraska hard money lender and a national lender?",
     "A local direct lender underwrites and services loans in one market. A national lender usually covers many states from a central desk. Both can fund a Nebraska investment deal. The practical differences are who makes the decision, how draws are inspected, and how well the lender knows the local resale market."),
    ("Is a local lender always faster than a national lender?",
     "No. Speed depends on the lender, the file, title, and the appraisal or valuation. Good Life Lending can fund in as little as 5 days from approval. Ask any lender for a written timeline on your deal."),
    ("Does Good Life Lending use a hard credit pull?",
     "No. We use a soft credit pull only. Decent credit is still required, along with real cash in the deal and a solid opportunity."),
    ("How do rehab draws work with a local Nebraska lender?",
     "Purchase money funds at closing. Rehab money is usually held back and released in draws as work is completed and verified. Each Good Life Lending rehab draw has a $250 fee. See the rehab draws page for the step-by-step process."),
    ("When might a national hard money lender be the better fit?",
     "A national lender can be the better fit if the property is outside Nebraska, if you need a product we do not offer, or if that lender's written terms on your specific deal fit better. Good Life Lending lends in Nebraska only and does not offer long-term rental loans, owner-occupied loans, or consumer loans."),
    ("Where does Good Life Lending lend?",
     "Lincoln, Omaha, Grand Island, Kearney, Columbus, Norfolk, Beatrice, and statewide Nebraska. We do not lend outside Nebraska right now."),
]


def local_vs_national(ctx):
    page, write, D = ctx["page"], ctx["write"], ctx["DOMAIN"]
    slug = "local-vs-national-hard-money-lender-nebraska"
    title = "Local Nebraska Hard Money Lender vs. National Lenders | Good Life Lending"
    desc = "Compare a local Nebraska hard money lender with national lenders: closing speed, draw inspections, underwriting, credit pull, fees, market knowledge, and who you work with after closing."
    rows = [
        ("Speed to close",
         "Varies by lender and file. Some national programs close quickly. Others route the file through a central desk. Ask for a written timeline.",
         "As little as 5 days from approval to funding. Title and appraisal timing can move that a little."),
        ("Local draw inspections",
         "Often uses a third-party inspector or a remote review. Ask who inspects Nebraska rehabs and how photos or site visits are handled.",
         "Rehab draws are reviewed against the approved scope for Nebraska properties. Work is verified before rehab funds are released."),
        ("Underwriting and decision-making",
         "Often a centralized credit team. The person you first talk to may not be the person who approves the loan.",
         "Direct local underwriting. You talk with the people who review the deal and make the decision."),
        ("Credit check",
         "Varies. Many lenders use a hard pull. Ask before you apply.",
         "Soft credit pull only. Decent credit is still required, along with real cash in the deal and a solid opportunity."),
        ("Fees and terms",
         "Fee sheets vary. Ask for origination, draw fees, extension fees, and any other charges in writing.",
         "18% interest-only, 60-day minimum interest. Origination 1 point ($1,000 minimum). $250 per rehab draw. No junk or hidden underwriting fees."),
        ("Nebraska market knowledge",
         "May cover many states. Local resale demand, older-house repairs, and winter timelines can vary from one Nebraska town to the next.",
         "Funds investment deals in Lincoln, Omaha, Grand Island, Kearney, Columbus, Norfolk, Beatrice, and statewide Nebraska."),
        ("Relationship after closing",
         "Account managers can change. Draw questions may go to a servicing desk.",
         "The same local team handles the loan, draws, and payoff questions through the project."),
        ("Loan purpose",
         "Product menus vary. Some national lenders offer long-term rental loans or other products.",
         "Business-purpose investment loans only. No long-term rental loans, owner-occupied loans, or consumer loans."),
    ]
    table_rows = "\n".join(
        f"            <tr><td>{H.escape(k)}</td><td>{H.escape(nat)}</td><td>{H.escape(gll)}</td></tr>"
        for k, nat, gll in rows)
    body = _hero("Local Nebraska Hard Money Lender vs. National Lenders",
                 "Both a local direct lender and a national hard money lender can fund a Nebraska investment deal. The useful comparison is how the loan is underwritten, inspected, priced, and serviced after closing.",
                 "Investor Comparison") + f"""
  <main>
    <section id="answers" class="answer-section">
      <div class="container">
        <p class="section-eyebrow">Direct answers</p>
        <h2 class="section-title">Local lender or national lender</h2>
        <div class="answer-grid">
          <article class="answer-card">
            <h3>The difference</h3>
            <p>A local direct lender underwrites and services loans in one market. A national lender usually covers many states. Neither model is automatically the right fit. Compare the written terms, the draw process, and who makes the decision.</p>
          </article>
          <article class="answer-card">
            <h3>What to compare</h3>
            <p>Speed to close, how rehab draws are inspected, who underwrites the file, whether the credit check is a hard or soft pull, every fee in writing, and who you call after closing.</p>
          </article>
          <article class="answer-card">
            <h3>Good Life Lending terms</h3>
            <p>Up to 90% of purchase plus 100% of rehab, capped at 70% ARV. 18% interest-only. 6-month term. Soft credit pull only. Business-purpose loans only. Funding in as little as 5 days from approval.</p>
          </article>
        </div>
        <p class="related-links">See <a href="/loan-terms-faq">loan terms</a>, the <a href="/hard-money-loan-calculator">loan cost calculator</a>, <a href="/how-hard-money-rehab-draws-work-nebraska">how rehab draws work</a>, <a href="/hard-money-vs-bank-loans-nebraska">hard money vs bank loans</a>, or <a href="/apply">apply for a loan</a>.</p>
      </div>
    </section>

    <section>
      <div class="container">
        <p class="section-eyebrow">Side by side</p>
        <h2 class="section-title">Local Nebraska lender vs a national hard money lender</h2>
        <p class="section-lead">This table compares common national-lender patterns with Good Life Lending's current Nebraska terms. National programs vary. Ask any lender for a written quote and a written draw process on your deal.</p>
        <div class="compare-wrap">
          <table class="compare-table compare-table-local">
            <thead>
              <tr><th>Topic</th><th>National hard money lender</th><th>Good Life Lending</th></tr>
            </thead>
            <tbody>
{table_rows}
            </tbody>
          </table>
        </div>
      </div>
    </section>

    <section style="background:var(--bg-light);">
      <div class="container prose" style="max-width:820px;">
        <h2 class="section-title">When a national lender may be the better fit</h2>
        <p>A national hard money lender can be the right call in some cases. Consider that path when:</p>
        <ul>
          <li><strong>The property is outside Nebraska.</strong> Good Life Lending lends in Nebraska only.</li>
          <li><strong>You need a product we do not offer.</strong> We do not offer long-term rental loans, owner-occupied loans, or consumer loans. If you keep a BRRRR property as a rental, the long-term refinance is with another lender.</li>
          <li><strong>That lender's written terms fit the deal better.</strong> Compare rate, points, draw fees, leverage, and timeline on the same property. The cheaper or faster written offer is the one to take, as long as the process is clear.</li>
        </ul>
        <p>A local lender can be a better fit when the house is in Nebraska, the close has to move quickly, and you want the same team to handle underwriting, draws, and payoff questions. Either way, get the terms in writing before you commit.</p>
      </div>
    </section>

    <section>
      <div class="container prose" style="max-width:820px;">
        <p class="section-eyebrow">Nebraska context</p>
        <h2 class="section-title">What local market knowledge changes on a rehab</h2>
        <p>Nebraska deals are not all the same. Omaha and Lincoln usually have more buyers and more competition for houses that need work. Smaller towns can have lower purchase prices and fewer buyers, so the after-repair value and timeline need a conservative look. Many value-add houses in established neighborhoods are decades old. Foundations, electrical, plumbing, and sewer lines belong in the budget, along with finishes.</p>
        <p>Winter also changes a rehab. Exterior work, concrete, and roofing slow down in the cold months. That affects holding costs on a 6-month loan. A lender who funds in Lincoln, Omaha, Grand Island, Kearney, Columbus, Norfolk, Beatrice, and other Nebraska towns sees those patterns on real files. That does not replace your own numbers. It does help when you talk through the scope, the draws, and the exit.</p>
        <p>Read <a href="/how-hard-money-rehab-draws-work-nebraska">how hard money rehab draws work in Nebraska</a>, review <a href="/hard-money-lenders-nebraska">Nebraska fix and flip loans</a>, or start with the <a href="/pre-qualify">60-second check</a>.</p>
      </div>
    </section>

    <section id="faq" style="background:var(--bg-light);">
      <div class="container">
        <p class="section-eyebrow">Common Questions</p>
        <h2 class="section-title">Local vs national lender FAQs</h2>
        <div class="faq-list">
{_faq_html(LOCAL_VS_NATIONAL_FAQS)}
        </div>
      </div>
    </section>

    <section id="cta">
      <div class="container">
        <h2>Have a Nebraska Investment Deal?</h2>
        <p>Tell us about the property and your plan. If a short-term business-purpose loan is a fit, we'll move fast. If another lender is the better path, we'll say so.</p>
        <div class="cta-group">
          <a href="{ctx['APPLY_URL']}" class="btn btn-gold">Apply for a Loan</a>
          <a href="/pre-qualify" class="btn btn-outline" style="color:#fff;border-color:rgba(255,255,255,0.4);">Do You Qualify?</a>
        </div>
      </div>
    </section>
  </main>"""
    write(f"{slug}.html", page(slug, title, desc, body, ld=[
        _org_ld(ctx, f"{D}/{slug}", "Good Life Lending comparison of a local Nebraska hard money lender and national hard money lenders for real estate investors."),
        _faq_ld(LOCAL_VS_NATIONAL_FAQS),
        _crumbs(D, slug, "Local vs National Hard Money Lender"),
    ]))


REHAB_DRAW_FAQS = [
    ("How do hard money rehab draws work in Nebraska?",
     "Purchase money funds at closing. Rehab money is usually held back and released in draws as work is completed and verified. With Good Life Lending, each rehab draw has a $250 fee."),
    ("How much of the purchase and rehab can Good Life Lending finance?",
     "Up to 90% of the purchase price plus 100% of rehab costs, capped at 70% of after-repair value."),
    ("What is the draw fee?",
     "$250 per rehab draw."),
    ("What do I submit with a rehab draw request?",
     "Request the draw in the borrower portal. Include the completed scope lines and clear photos of the finished work. Incomplete photos or unfinished line items slow the review."),
    ("How long does a rehab draw take to fund?",
     "Timing depends on a complete request, clear photos, and verification that the work matches the approved scope. We do not publish a guaranteed draw turnaround. Call (402) 770-7950 if you need timing on a live project."),
    ("Does Good Life Lending offer long-term rental loans after the rehab?",
     "No. We can fund the purchase and rehab. If you refinance and keep the house, that long-term loan comes from another lender."),
]


def rehab_draws(ctx):
    page, write, D = ctx["page"], ctx["write"], ctx["DOMAIN"]
    slug = "how-hard-money-rehab-draws-work-nebraska"
    title = "How Hard Money Rehab Draws Work in Nebraska | Good Life Lending"
    desc = "How Good Life Lending rehab draws work in Nebraska: purchase funds at closing, rehab is held back, draws are released after the work is verified, and each draw has a $250 fee."
    body = _hero("How Hard Money Rehab Draws Work in Nebraska",
                 "On a fix and flip or BRRRR purchase and rehab loan, the purchase money funds at closing. The rehab money is usually held back and released in draws as the work gets done and verified.",
                 "Investor Guide") + f"""
  <main>
    <section id="answers" class="answer-section">
      <div class="container">
        <p class="section-eyebrow">Direct answers</p>
        <h2 class="section-title">Rehab funding and draws</h2>
        <div class="answer-grid">
          <article class="answer-card">
            <h3>How the money is split</h3>
            <p>Purchase funds go out at closing. Rehab funds stay in a holdback and come out in draws. Leverage is up to 90% of purchase plus 100% of rehab, capped at 70% ARV.</p>
          </article>
          <article class="answer-card">
            <h3>What a draw is</h3>
            <p>A draw is a request to release part of the rehab holdback after a phase of work is done. Good Life Lending reviews the completed work against the approved scope, then releases the approved amount. Each draw has a $250 fee.</p>
          </article>
          <article class="answer-card">
            <h3>What we need from you</h3>
            <p>A line-by-line scope before closing, then draw requests in the portal with photos of the finished work. Draws move faster when the request matches the scope and the photos are clear.</p>
          </article>
        </div>
        <p class="related-links">See <a href="/loan-terms-faq">loan terms</a>, the <a href="/hard-money-loan-calculator">loan cost calculator</a>, the <a href="/nebraska-fix-and-flip-loan-guide">fix and flip loan guide</a>, <a href="/local-vs-national-hard-money-lender-nebraska">local vs national lenders</a>, or <a href="/portal-login">portal login</a>.</p>
      </div>
    </section>

    <section>
      <div class="container prose" style="max-width:820px;">
        <p class="section-eyebrow">Step by step</p>
        <h2 class="section-title">How rehab draws work with Good Life Lending</h2>
        <ol class="steps-list">
          <li><strong>Agree on the scope and holdback before closing.</strong> Send a line-by-line rehab budget. We use that scope, the purchase price, and the after-repair value to set the loan amount and the rehab holdback.</li>
          <li><strong>Fund the purchase at closing.</strong> Closings run through a title company. Purchase money funds at closing. Rehab money is usually held back.</li>
          <li><strong>Complete a phase of the work.</strong> Finish the line items you plan to request. A draw is for work that is done, not work that is scheduled.</li>
          <li><strong>Request the draw in the portal.</strong> List the completed scope lines and upload clear photos of the finished work.</li>
          <li><strong>We verify the work.</strong> The request is reviewed against the approved scope. For Nebraska properties, that review is handled for the local project. If something is incomplete, we will tell you what is missing.</li>
          <li><strong>Approved rehab funds are released.</strong> Each draw has a $250 fee. Timing depends on a complete request and verification of the work.</li>
          <li><strong>Repeat until the rehab is done, then pay off the loan.</strong> The loan is built to be paid off when you sell or refinance. If you refinance and keep the house, that long-term loan comes from another lender.</li>
        </ol>
        <p>The rest of the process happens online and over the phone. There is no office visit. Borrowers manage draws, documents, and payments in the <a href="/portal-login">borrower portal</a>.</p>
      </div>
    </section>

    <section style="background:var(--bg-light);">
      <div class="container prose" style="max-width:820px;">
        <h2 class="section-title">What borrowers submit</h2>
        <p>Before closing, have these ready:</p>
        <ul>
          <li>The property address and purchase contract, or the price you plan to offer</li>
          <li>A scope of work and rehab budget, broken out line by line</li>
          <li>Your after-repair value estimate, with comparable sales if you have them</li>
          <li>Your exit plan: sell, or refinance with another lender</li>
        </ul>
        <p>With each draw request, submit:</p>
        <ul>
          <li>The scope lines you completed since the last draw</li>
          <li>Clear photos of that finished work</li>
          <li>Any invoices or notes we ask for on that project</li>
        </ul>
        <p>We review the request against the approved scope. Photos should show the work itself, not just the outside of the house. If a line item is only partly done, say so. Partial work can be reviewed, but unfinished items are not treated as complete.</p>
      </div>
    </section>

    <section>
      <div class="container prose" style="max-width:820px;">
        <h2 class="section-title">Inspection and disbursement timeline</h2>
        <p>Rehab funds are released after the completed work is verified. That review looks at whether the requested line items match the approved scope and whether the photos or inspection support the request.</p>
        <p>We do not publish a guaranteed number of days for draw funding. A complete request with clear photos moves faster than a request that is missing line items or pictures. Weather, access to the property, and questions about the scope can also add time. If you have a contractor waiting on funds, request the draw as soon as the phase is done, and call <a href="tel:+14027707950">(402) 770-7950</a> if you need timing on a live project.</p>
        <p>City pages describe our rehab funding as quick draws. That means we treat draw requests as part of the project, not as an afterthought. It is not a promise that every draw funds on the same day.</p>
      </div>
    </section>

    <section style="background:var(--bg-light);">
      <div class="container prose" style="max-width:820px;">
        <p class="section-eyebrow">Worked example</p>
        <h2 class="section-title">Sample Nebraska fix and flip draw schedule</h2>
        <p>This example uses the same sample deal as our loan cost calculator: a $180,000 purchase, a $40,000 rehab budget, and a $280,000 after-repair value. These figures are an illustration, not a quote.</p>
        <ul>
          <li>90% of purchase plus rehab: 0.90 x $180,000 + $40,000 = $202,000</li>
          <li>70% of ARV: 0.70 x $280,000 = $196,000</li>
          <li>Max loan amount: $196,000, because the 70% ARV cap is the binding limit</li>
          <li>Rehab holdback: $40,000</li>
          <li>Purchase advance at closing: $196,000 minus $40,000 = $156,000</li>
          <li>Cash toward purchase: $180,000 minus $156,000 = $24,000, plus origination, title, insurance, and other closing costs</li>
        </ul>
        <p>A sample 3-draw schedule on the $40,000 holdback:</p>
        <ul>
          <li><strong>Draw 1:</strong> Demo, haul-off, and rough plumbing and electrical. Request $12,000. Remaining holdback: $28,000. Draw fee: $250.</li>
          <li><strong>Draw 2:</strong> Windows, HVAC, and drywall. Request $16,000. Remaining holdback: $12,000. Draw fee: $250.</li>
          <li><strong>Draw 3:</strong> Finishes, fixtures, and punch list. Request $12,000. Remaining holdback: $0. Draw fee: $250.</li>
        </ul>
        <p>Total draw fees in this example: 3 x $250 = $750. Your project may use fewer or more draws. Each request still needs completed work and a review. Origination on this sample loan is 1% of $196,000 = $1,960. The loan cost calculator estimates monthly interest on the approved loan amount. Confirm how interest is billed on your loan before you close.</p>
        <p>Run your own numbers on the <a href="/hard-money-loan-calculator">loan cost calculator</a> or read the full <a href="/loan-terms-faq">loan terms</a>.</p>
      </div>
    </section>

    <section>
      <div class="container prose" style="max-width:820px;">
        <h2 class="section-title">Common draw pitfalls</h2>
        <ul>
          <li><strong>Requesting a draw before the work is done.</strong> A draw is for completed line items. Photos of unfinished work slow the review.</li>
          <li><strong>Sending unclear photos.</strong> Show the finished work, not only a wide shot of the room or the outside of the house.</li>
          <li><strong>Changing the scope without telling us.</strong> If the house needs a different repair than the approved budget, talk it through before you spend the holdback on a new item.</li>
          <li><strong>Waiting until cash is gone.</strong> Request the draw when the phase is complete. Contractors often need to be paid on a schedule.</li>
          <li><strong>Forgetting the $250 draw fee.</strong> Build draw fees into the cash plan, along with interest and holding costs.</li>
          <li><strong>Underestimating older houses and winter work.</strong> Foundations, electrical, plumbing, and sewer lines show up on many Nebraska rehabs. Exterior work slows down in cold months.</li>
          <li><strong>Using the holdback for costs outside the rehab.</strong> The rehab holdback is for the approved scope of work.</li>
        </ul>
        <p>If this is your first flip, send the contractor plan and the line-by-line budget with the application. We work with investors on a first or second project when the deal, the credit, and the cash in the deal make sense.</p>
      </div>
    </section>

    <section id="faq" style="background:var(--bg-light);">
      <div class="container">
        <p class="section-eyebrow">Common Questions</p>
        <h2 class="section-title">Rehab draw FAQs</h2>
        <div class="faq-list">
{_faq_html(REHAB_DRAW_FAQS)}
        </div>
      </div>
    </section>

    <section id="cta">
      <div class="container">
        <h2>Have a Nebraska Rehab Project?</h2>
        <p>Tell us about the property, the scope, and your plan. If a short-term business-purpose loan is a fit, we'll walk through the holdback and draws before you commit.</p>
        <div class="cta-group">
          <a href="{ctx['APPLY_URL']}" class="btn btn-gold">Apply for a Loan</a>
          <a href="/pre-qualify" class="btn btn-outline" style="color:#fff;border-color:rgba(255,255,255,0.4);">Do You Qualify?</a>
        </div>
      </div>
    </section>
  </main>"""
    write(f"{slug}.html", page(slug, title, desc, body, ld=[
        _org_ld(ctx, f"{D}/{slug}", "Good Life Lending guide to how hard money rehab draws work on Nebraska investment properties."),
        _faq_ld(REHAB_DRAW_FAQS),
        _crumbs(D, slug, "How Hard Money Rehab Draws Work"),
    ]))


def build_extra(ctx):
    portal_login(ctx)
    guide(ctx)
    recently_funded(ctx)
    loan_terms_faq(ctx)
    deal_spotlights(ctx)
    calculator(ctx)
    brrrr_loans(ctx)
    ground_up_loans(ctx)
    vs_bank_loans(ctx)
    local_vs_national(ctx)
    rehab_draws(ctx)
