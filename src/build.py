#!/usr/bin/env python3
"""Builds the Good Life Lending static site into ../docs (served by GitHub Pages).

Run:  python3 src/build.py
Edit page content here or in src/*.html, then rebuild and commit docs/.
"""
import json, os, re, sys, shutil, html as H
GOOGLE_REVIEWS_URL = "https://www.google.com/maps?cid=6267518184555107369"
GOOGLE_RATING, GOOGLE_REVIEW_COUNT = "4.9", 100
RATING_LINE = (f'<p class="rating-line"><span class="stars" aria-hidden="true">★★★★★</span> <strong>{GOOGLE_RATING}</strong> '
               f'from <a href="{GOOGLE_REVIEWS_URL}" target="_blank" rel="noopener">{GOOGLE_REVIEW_COUNT} Google reviews</a></p>')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from city_copy import CITY_COPY

SRC = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(SRC), "docs")
DOMAIN = "https://goodlife-lending.com"

APPLY_URL = "https://portal.goodlife-lending.com/goodlifelending/application"
POF_URL = "https://portal.goodlife-lending.com/goodlifelending/proof-of-funds"
PORTAL_URL = "https://portal.goodlife-lending.com"
PHONE = "(402) 770-7950"
PHONE_TEL = "402-770-7950"

# Google Ads website conversion "Outbound click"
# (customer 137-636-3680, conversion action 7412375253).
# send_to is AW-17759696515/9U0HCNW9v84bEIPtvZRC. This constant is the only place the label lives.
GOOGLE_ADS_ID = "AW-17759696515"
OUTBOUND_CLICK_LABEL = "9U0HCNW9v84bEIPtvZRC"
EMAIL = "josh@goodlife-lending.com"
LASTMOD = "2026-12-26"
# IndexNow ownership key. The matching file is written to docs/<key>.txt at build time.
INDEXNOW_KEY = "186dbf56bfcfa85fc67b53c5d9ad32b3"
import hashlib
CSS_VERSION = hashlib.md5(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "site.css"), "rb").read()).hexdigest()[:8]  # cache-buster  # bump when content changes

# ---------------------------------------------------------------------------
# Tracking, on every real page. GA4, GTM, Search Console and the Meta pixel
# are the GHL tracking snippet. The Outbound click conversion is a separate
# script (OUTBOUND_CLICK_SCRIPT). It uses this same gtag() and does not add
# an Ads config, because config sends an Ads page view even with
# send_page_view set to false.
#
# Keep the direct gtag.js snippet AND gtag('config', 'G-235FJNCR9P').
# GTM-KV8DJBX7 also has a Google tag for the same GA4 ID, but a Dec 26 2026
# headless check found only one GA4 page_view collect on the live homepage.
# Removing the direct config (or the whole gtag.js snippet) stopped custom
# gtag('event', ...) calls such as apply_click from reaching GA4. GTM's
# Google tag did not forward those dataLayer commands. The inline Ads
# conversion still fired after GTM auto-loaded AW-17759696515, but the new
# GA4 events need the direct config.
# ---------------------------------------------------------------------------
HEAD_TRACKING = """<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-235FJNCR9P"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());

  gtag('config', 'G-235FJNCR9P');
</script>

<!-- Google Tag Manager -->
<script>(function(w,d,s,l,i){w[l]=w[l]||[];w[l].push({'gtm.start':
new Date().getTime(),event:'gtm.js'});var f=d.getElementsByTagName(s)[0],
j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src=
'https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);
})(window,document,'script','dataLayer','GTM-KV8DJBX7');</script>
<!-- End Google Tag Manager -->
<meta name="google-site-verification" content="Uqiuovt0kWRSX8nOMvMJW5FwQ706-2cWfcC6vaF-BWc" />

<script>
!function(f,b,e,v,n,t,s)
{if(f.fbq)return;n=f.fbq=function(){n.callMethod?
n.callMethod.apply(n,arguments):n.queue.push(arguments)};
if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';
n.queue=[];t=b.createElement(e);t.async=!0;
t.src=v;s=b.getElementsByTagName(e)[0];
s.parentNode.insertBefore(t,s)}(window, document,'script',
'https://connect.facebook.net/en_US/fbevents.js');
fbq('init', '669608049332732');
fbq('track', 'PageView');
</script>"""

BODY_OPEN_TRACKING = """<!-- Google Tag Manager (noscript) -->
<noscript><iframe src="https://www.googletagmanager.com/ns.html?id=GTM-KV8DJBX7"
height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>
<!-- End Google Tag Manager (noscript) -->"""

# GHL Settings > External Tracking: page views + attribution for a non-GHL site
BODY_CLOSE_TRACKING = """<script
src="https://link.msgsndr.com/js/external-tracking.js"
data-tracking-id="tk_0595e86fcd384fb7b19104d3b74e73a8">
</script>"""

# Fires the Google Ads "Outbound click" conversion on http(s) links that leave
# this site. portal.goodlife-lending.com (Apply, proof of funds, the Lendr
# portal) counts as outbound: it is a different host. tel: and mailto: do not.
# Same click listener does not call preventDefault, so GTM's existing
# click_apply_now, click_to_call and click_proof_of_funds tags still run.
_OUTBOUND_LABEL_PLACEHOLDER = "PASTE_OUTBOUND_CLICK_LABEL"

def _outbound_send_to():
    label = (OUTBOUND_CLICK_LABEL or "").strip()
    prefix = GOOGLE_ADS_ID + "/"
    if label.startswith(prefix):
        label = label[len(prefix):].strip()
    return prefix + label

def outbound_click_script():
    send_to = json.dumps(_outbound_send_to())
    placeholder = json.dumps(_OUTBOUND_LABEL_PLACEHOLDER)
    return f"""<!-- Google Ads conversion: Outbound click. Label is OUTBOUND_CLICK_LABEL in src/build.py. -->
<script>
(function () {{
  var sendTo = {send_to};
  var placeholder = {placeholder};
  var label = sendTo.slice(sendTo.lastIndexOf("/") + 1);
  if (!label || label === placeholder) return;
  var siteHosts = {{"goodlife-lending.com": 1, "www.goodlife-lending.com": 1}};
  siteHosts[location.hostname.toLowerCase()] = 1;
  function fire(e) {{
    if (e.button !== 0 && e.button !== 1) return;
    var el = e.target && e.target.closest && e.target.closest("a[href]");
    if (!el) return;
    var href = el.getAttribute("href");
    if (!href) return;
    var url;
    try {{ url = new URL(href, location.href); }} catch (err) {{ return; }}
    if (url.protocol !== "http:" && url.protocol !== "https:") return;
    if (siteHosts[url.hostname.toLowerCase()]) return;
    if (typeof gtag !== "function") return;
    gtag("event", "conversion", {{
      "send_to": sendTo,
      "value": 1.0,
      "currency": "USD",
      "transport_type": "beacon"
    }});
  }}
  document.addEventListener("click", fire, true);
  document.addEventListener("auxclick", fire, true);
}})();
</script>"""

OUTBOUND_CLICK_SCRIPT = outbound_click_script()

# Persist landing UTMs / click IDs for the session, pass UTMs through to Lendr
# Apply and proof-of-funds links, and send GA4 events that GTM does not cover.
# Does not call preventDefault, so existing GTM click triggers keep working.
ATTRIBUTION_AND_EVENTS_SCRIPT = r"""<!-- Attribution pass-through to Lendr + GA4 events -->
<script>
(function () {
  var STORE_KEY = "gll_attr";
  var LEAD_KEY = "gll_generate_lead";
  var CALC_KEY = "gll_calculator_use";
  var ATTR_PARAMS = ["utm_source", "utm_medium", "utm_campaign", "utm_content", "utm_term", "gclid", "gbraid", "wbraid", "fbclid"];
  var UTM_PASS = ["utm_source", "utm_medium", "utm_campaign", "utm_content", "utm_term"];

  function isSiteHost(host) {
    host = (host || "").toLowerCase();
    return host === "goodlife-lending.com" || host === "www.goodlife-lending.com" || host === location.hostname.toLowerCase();
  }

  function readStore() {
    try { return JSON.parse(sessionStorage.getItem(STORE_KEY) || "{}") || {}; }
    catch (err) { return {}; }
  }

  function writeStore(obj) {
    try { sessionStorage.setItem(STORE_KEY, JSON.stringify(obj)); } catch (err) {}
  }

  function captureLanding() {
    var stored = readStore();
    var params = new URLSearchParams(location.search);
    var fresh = false;
    var i, key, value;
    for (i = 0; i < ATTR_PARAMS.length; i++) {
      if (params.get(ATTR_PARAMS[i])) { fresh = true; break; }
    }
    if (fresh) {
      for (i = 0; i < ATTR_PARAMS.length; i++) {
        key = ATTR_PARAMS[i];
        value = params.get(key);
        if (value) stored[key] = value;
        else delete stored[key];
      }
    }
    try {
      if (document.referrer) {
        var ref = new URL(document.referrer);
        if (!isSiteHost(ref.hostname)) stored.referrer_host = ref.hostname.toLowerCase();
      }
    } catch (err) {}
    writeStore(stored);
  }

  function passThroughParams() {
    var stored = readStore();
    var out = {};
    var any = false;
    var i, key;
    for (i = 0; i < UTM_PASS.length; i++) {
      key = UTM_PASS[i];
      if (stored[key]) { out[key] = stored[key]; any = true; }
    }
    if (any) return out;
    if (stored.referrer_host) return { utm_source: stored.referrer_host, utm_medium: "referral" };
    return null;
  }

  function pathOf(url) {
    return (url.pathname || "/").replace(/\/+$/, "") || "/";
  }

  // Build path strings at runtime so crawlers do not treat JS literals as site URLs.
  var HTML_SUFFIX = "." + "html";
  var APPLY_PATH = "/" + "apply";
  var PREQUALIFY_PATH = "/" + "pre-qualify";
  var PORTAL_LOGIN_PATH = "/" + "portal-login";
  var THANK_YOU_PATH = "/" + "thank-you";
  var LENDR_APPLY_PATH = "/" + "goodlifelending" + "/" + "application";
  var MAPS_PREFIX = "/" + "maps";

  function isCleanOrHtml(path, clean) {
    return path === clean || path === clean + HTML_SUFFIX;
  }

  function isApplyUrl(url) {
    var host = url.hostname.toLowerCase();
    var path = pathOf(url);
    if (isSiteHost(host) && isCleanOrHtml(path, APPLY_PATH)) return true;
    return host === "portal.goodlife-lending.com" && path.indexOf(LENDR_APPLY_PATH) === 0;
  }

  function isPofUrl(url) {
    return url.hostname.toLowerCase() === "portal.goodlife-lending.com" && pathOf(url).toLowerCase().indexOf("proof-of-funds") !== -1;
  }

  function decorateLendrUrl(url) {
    var extra = passThroughParams();
    if (!extra) return url;
    var i, key;
    for (i = 0; i < UTM_PASS.length; i++) {
      key = UTM_PASS[i];
      if (extra[key] && !url.searchParams.has(key)) url.searchParams.set(key, extra[key]);
    }
    return url;
  }

  function linkText(el) {
    return String(el.innerText || el.textContent || el.getAttribute("aria-label") || el.getAttribute("title") || "").replace(/\s+/g, " ").trim();
  }

  function sendEvent(name, extra) {
    if (typeof gtag !== "function") return;
    var payload = extra || {};
    payload.page_location = location.href;
    gtag("event", name, payload);
  }

  function socialNetwork(url) {
    var host = url.hostname.toLowerCase();
    if (host.indexOf("facebook.com") !== -1) return "facebook";
    if (host.indexOf("instagram.com") !== -1) return "instagram";
    if (host.indexOf("linkedin.com") !== -1) return "linkedin";
    if (host === "maps.google.com" || host === "www.google.com" && (url.pathname.indexOf(MAPS_PREFIX) === 0 || url.searchParams.has("cid"))) return "google_maps";
    if (host.indexOf("google.") === 0 && url.pathname.indexOf(MAPS_PREFIX) === 0) return "google_maps";
    return "";
  }

  function onClick(e) {
    if (e.button !== 0 && e.button !== 1) return;
    var el = e.target && e.target.closest && e.target.closest("a[href]");
    if (!el) return;
    var href = el.getAttribute("href");
    if (!href) return;

    if (/^mailto:/i.test(href)) {
      sendEvent("email_click", { link_url: href, link_text: linkText(el) });
      return;
    }

    var url;
    try { url = new URL(href, location.href); } catch (err) { return; }

    if (isApplyUrl(url) || isPofUrl(url)) {
      var decorated = decorateLendrUrl(new URL(url.href));
      if (decorated.href !== url.href) {
        el.setAttribute("href", decorated.href);
        url = decorated;
      }
    }

    var text = linkText(el);
    var abs = url.href;
    var path = pathOf(url);

    if (isApplyUrl(url)) sendEvent("apply_click", { link_url: abs, link_text: text });

    if (url.protocol === "http:" || url.protocol === "https:") {
      if ((isSiteHost(url.hostname) || href.charAt(0) === "#") && (url.hash === "#contact" || url.hash === "#quote")) {
        sendEvent("quote_cta_click", { link_url: abs, link_text: text });
      }
      if (isSiteHost(url.hostname) && isCleanOrHtml(path, PREQUALIFY_PATH)) {
        sendEvent("prequalify_click", { link_url: abs, link_text: text });
      }
      var network = socialNetwork(url);
      if (network) sendEvent("social_click", { link_url: abs, link_text: text, network: network });

      var portalHost = url.hostname.toLowerCase() === "portal.goodlife-lending.com";
      if (portalHost && !isApplyUrl(url) && !isPofUrl(url)) {
        sendEvent("portal_login_click", { link_url: abs, link_text: text });
      }
      if (isSiteHost(url.hostname) && isCleanOrHtml(path, PORTAL_LOGIN_PATH)) {
        sendEvent("portal_login_click", { link_url: abs, link_text: text });
      }
    }
  }

  function setupCalculator() {
    var form = document.getElementById("loan-calculator");
    if (!form) return;
    var fired = false;
    function maybeFire() {
      if (fired) return;
      try { if (sessionStorage.getItem(CALC_KEY)) { fired = true; return; } } catch (err) {}
      fired = true;
      try { sessionStorage.setItem(CALC_KEY, "1"); } catch (err) {}
      sendEvent("calculator_use", {});
    }
    form.addEventListener("input", maybeFire);
    form.addEventListener("change", maybeFire);
  }

  function setupThankYouLead() {
    var path = pathOf(location);
    if (!isCleanOrHtml(path, THANK_YOU_PATH)) return;
    var already = false;
    try { already = !!sessionStorage.getItem(LEAD_KEY); } catch (err) {}
    if (already) return;
    try { sessionStorage.setItem(LEAD_KEY, "1"); } catch (err) {}
    sendEvent("generate_lead", {});
  }

  captureLanding();
  document.addEventListener("click", onClick, true);
  document.addEventListener("auxclick", onClick, true);
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", function () {
      setupCalculator();
      setupThankYouLead();
    });
  } else {
    setupCalculator();
    setupThankYouLead();
  }
})();
</script>"""

# ---------------------------------------------------------------------------
# GHL embeds (standard inline embed codes). These submit straight into GHL, so
# the existing workflows keep firing exactly as before.
# ---------------------------------------------------------------------------
FORM_EMBED_JS = '<script src="https://link.msgsndr.com/js/form_embed.js"></script>'

# Survey "Get an Instant Quote" -> triggers "Landing Page Survey Automation(Google ads)"
SURVEY_EMBED = """<iframe src="https://api.leadconnectorhq.com/widget/survey/T2gbIv97b8rukjUzvRkV" class="ghl-embed" style="border:none;width:100%;" scrolling="no" id="T2gbIv97b8rukjUzvRkV" title="Get an Instant Quote"></iframe>"""

# Homepage: the survey sits far down the page, so inject it (and GHL's
# form_embed.js) only when the visitor scrolls near it. Don't use
# loading="lazy" on the iframe: form_embed.js parks it off-screen until it
# loads, so a lazy iframe never loads and the card stays blank.
DEFERRED_SURVEY = """<div class="survey-slot" data-survey style="min-height:520px;"></div>
<script>
(function () {
  var slot = document.querySelector('[data-survey]');
  function load() {
    if (slot.getAttribute('data-loaded')) return;
    slot.setAttribute('data-loaded', '1');
    slot.innerHTML = '""" + SURVEY_EMBED.replace("'", "\\'") + """';
    var s = document.createElement('script');
    s.src = 'https://link.msgsndr.com/js/form_embed.js';
    document.body.appendChild(s);
  }
  if (location.hash === '#contact') load();
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href$="#contact"]');
    if (a) load();
  });
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      if (entries[0].isIntersecting) { load(); io.disconnect(); }
    }, { rootMargin: '1500px 0px' });
    io.observe(slot);
  } else { load(); }
})();
</script>"""

# /apply. That page now redirects to the Lendr application, so the old GHL
# Loan Request iframe (XGMTCOitb0seEcEmT0dB) is gone: leaving it in would keep
# visitors on /apply instead of sending them on.

# ---------------------------------------------------------------------------
# Shared layout
# ---------------------------------------------------------------------------
NAV = f"""  <nav aria-label="Main navigation">
    <div class="container nav-inner">
      <a href="/" class="nav-logo">
        <img src="/assets/img/logo-header.png" alt="Good Life Lending" width="315" height="120" />
      </a>
      <ul class="nav-links" role="list">
        <li><a href="/#why-gll">Why GLL</a></li>
        <li><a href="/loan-terms-faq">Loan Terms</a></li>
        <li><a href="/hard-money-loan-calculator">Calculator</a></li>
        <li><a href="/deal-spotlights">Deal Spotlights</a></li>
        <li><a href="/pre-qualify">Do You Qualify?</a></li>
        <li><a href="{PORTAL_URL}">Borrower/Investor Portal</a></li>
        <li><a href="{APPLY_URL}" class="btn btn-primary nav-cta">Apply Now</a></li>
      </ul>
      <a href="{APPLY_URL}" class="btn btn-primary nav-mobile-cta">Apply Now</a>
    </div>
  </nav>"""

FOOTER = f"""  <footer role="contentinfo">
    <div class="container">
      <div class="footer-grid">
        <div>
          <div class="footer-brand-name"><img src="/assets/img/logo-white.png" alt="Good Life Lending" width="315" height="120" loading="lazy" /></div>
          <p class="footer-tagline">
            Helping real estate entrepreneurs experience opportunity through fast, character-based private financing.
          </p>
          <div class="footer-social" aria-label="Social media links">
            <a href="https://www.instagram.com/good_life_lending" target="_blank" rel="noopener noreferrer" title="Instagram"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path fill="currentColor" d="M12 2.2c3.2 0 3.6 0 4.8.1 1.2.1 1.8.2 2.2.4.6.2 1 .5 1.4.9.4.4.7.8.9 1.4.2.4.4 1 .4 2.2.1 1.3.1 1.6.1 4.8s0 3.6-.1 4.8c-.1 1.2-.2 1.8-.4 2.2-.2.6-.5 1-.9 1.4-.4.4-.8.7-1.4.9-.4.2-1 .4-2.2.4-1.3.1-1.6.1-4.8.1s-3.6 0-4.8-.1c-1.2-.1-1.8-.2-2.2-.4-.6-.2-1-.5-1.4-.9-.4-.4-.7-.8-.9-1.4-.2-.4-.4-1-.4-2.2C2.2 15.6 2.2 15.2 2.2 12s0-3.6.1-4.8c.1-1.2.2-1.8.4-2.2.2-.6.5-1 .9-1.4.4-.4.8-.7 1.4-.9.4-.2 1-.4 2.2-.4C8.4 2.2 8.8 2.2 12 2.2zm0 4.7a5.1 5.1 0 1 0 0 10.2 5.1 5.1 0 0 0 0-10.2zm0 8.4a3.3 3.3 0 1 1 0-6.6 3.3 3.3 0 0 1 0 6.6zm5.3-9.8a1.2 1.2 0 1 0 0 2.4 1.2 1.2 0 0 0 0-2.4z"/></svg><span class="sr-only">Instagram</span></a>
            <a href="https://www.facebook.com/goodlifelending" target="_blank" rel="noopener noreferrer" title="Facebook"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path fill="currentColor" d="M13.5 21.9v-8.1h2.7l.4-3.2h-3.1V8.6c0-.9.3-1.5 1.6-1.5h1.7V4.2c-.3 0-1.3-.1-2.5-.1-2.4 0-4.1 1.5-4.1 4.2v2.3H7.5v3.2h2.7v8.1h3.3z"/></svg><span class="sr-only">Facebook</span></a>
            <a href="https://www.linkedin.com/company/goodlifelending" target="_blank" rel="noopener noreferrer" title="LinkedIn"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path fill="currentColor" d="M4.98 3.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5zM3 9.5h4v11H3v-11zm7 0h3.8v1.6h.1c.5-1 1.8-2 3.8-2 4 0 4.8 2.7 4.8 6.1v5.3h-4v-4.7c0-1.1 0-2.6-1.6-2.6s-1.8 1.2-1.8 2.5v4.8h-4v-11z"/></svg><span class="sr-only">LinkedIn</span></a>
          </div>
          <p class="footer-contact">
            <a href="tel:+14027707950">{PHONE}</a><br />
            <a href="mailto:{EMAIL}">{EMAIL}</a><br />
            PO Box 5206, Lincoln, NE 68505
          </p>
        </div>
        <div class="footer-col">
          <p class="footer-heading">Company</p>
          <ul>
            <li><a href="/#areas">Where We Lend</a></li>
            <li><a href="/recently-funded">Recently Funded</a></li>
            <li><a href="/deal-spotlights">Deal Spotlights</a></li>
            <li><a href="/loan-terms-faq">Loan Terms &amp; FAQ</a></li>
            <li><a href="/hard-money-loan-calculator">Loan Cost Calculator</a></li>
            <li><a href="/hard-money-vs-bank-loans-nebraska">Hard Money vs Bank Loans</a></li>
            <li><a href="/local-vs-national-hard-money-lender-nebraska">Local vs National Lenders</a></li>
            <li><a href="/how-hard-money-rehab-draws-work-nebraska">How Rehab Draws Work</a></li>
            <li><a href="/nebraska-brrrr-loans">BRRRR Loans</a></li>
            <li><a href="/nebraska-ground-up-construction-loans">Ground-Up Construction</a></li>
            <li><a href="/nebraska-fix-and-flip-loan-guide">Fix &amp; Flip Loan Guide</a></li>
            <li><a href="/#faq">FAQ</a></li>
            <li><a href="/#contact">Contact</a></li>
          </ul>
        </div>
        <div class="footer-col">
          <p class="footer-heading">Borrowers</p>
          <ul>
            <li><a href="{APPLY_URL}">Apply Now</a></li>
            <li><a href="/#contact">Get an Instant Quote</a></li>
            <li><a href="/pre-qualify">Do You Qualify?</a></li>
            <li><a href="{POF_URL}">Proof of Funds Letter</a></li>
            <li><a href="/portal-login">Portal Login</a></li>
          </ul>
        </div>
        <div class="footer-col">
          <p class="footer-heading">Service Areas</p>
          <ul>
            <li><a href="/hard-money-lenders-nebraska">Nebraska</a></li>
            <li><a href="/omaha-hard-money-lenders">Omaha</a></li>
            <li><a href="/lincoln-hard-money-lenders">Lincoln</a></li>
            <li><a href="/grand-island-hard-money-lenders">Grand Island</a></li>
            <li><a href="/kearney-hard-money-lenders">Kearney</a></li>
            <li><a href="/columbus-hard-money-lenders">Columbus</a></li>
            <li><a href="/norfolk-hard-money-lenders">Norfolk</a></li>
            <li><a href="/beatrice-hard-money-lenders">Beatrice</a></li>
          </ul>
        </div>
      </div>
      <div class="footer-bottom">
        <p>© 2026 Good Life Lending. All rights reserved. &nbsp;·&nbsp; <span class="footer-legal"><a href="/privacy-policy">Privacy Policy</a> | <a href="/terms">Terms &amp; Conditions</a></span></p>
        <p>
          Good Life Lending is a private lender. Loans are subject to credit approval, cash requirements, and deal quality review. This website does not constitute a commitment to lend. Terms and conditions apply.
        </p>
        <p class="footer-disclosure">Good Life Lending LLC provides business-purpose loans secured by non-owner-occupied investment real estate only. We do not make consumer, personal, or owner-occupied loans. Loan terms, rates, and fees vary by project and are subject to underwriting and approval. Mailing address: PO Box 5206, Lincoln, NE 68505. Phone: {PHONE}.</p>
      </div>
    </div>
  </footer>"""


def page(path, title, description, body, *, canonical=None, extra_head="", ld=None,
         embeds=False, noindex=False, og_title=None, og_description=None):
    canonical = canonical if canonical is not None else f"{DOMAIN}/{path}".rstrip("/")
    if path == "":
        canonical = f"{DOMAIN}/"
    ld_block = ""
    for item in (ld if isinstance(ld, list) else [ld] if ld is not None else []):
        ld_txt = item if isinstance(item, str) else json.dumps(item, indent=2, ensure_ascii=False)
        ld_block += f'  <script type="application/ld+json">\n{ld_txt}\n  </script>\n'
    og = ""
    if not noindex:
        ot = H.escape(og_title or title); od = H.escape(og_description or description)
        og = f"""  <meta property="og:type" content="website" />
  <meta property="og:site_name" content="Good Life Lending" />
  <meta property="og:locale" content="en_US" />
  <meta property="og:url" content="{canonical}" />
  <meta property="og:title" content="{ot}" />
  <meta property="og:description" content="{od}" />
  <meta property="og:image" content="{DOMAIN}/assets/img/og-image.jpg" />
  <meta property="og:image:width" content="1200" />
  <meta property="og:image:height" content="630" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{ot}" />
  <meta name="twitter:description" content="{od}" />
  <meta name="twitter:image" content="{DOMAIN}/assets/img/og-image.jpg" />
"""
    robots = '  <meta name="robots" content="noindex" />\n' if noindex else ""
    desc = f'  <meta name="description" content="{H.escape(description)}" />\n' if description else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{H.escape(title)}</title>
{desc}{robots}  <link rel="canonical" href="{canonical}" />
  <link rel="icon" type="image/png" href="/assets/img/favicon.png" />
  <link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png" />
{og}{extra_head}{ld_block}
{HEAD_TRACKING}

  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@400;600;700;800&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="/assets/site.css?v={CSS_VERSION}" />
</head>

<body>
{BODY_OPEN_TRACKING}

{NAV}

{body}

{FOOTER}

{FORM_EMBED_JS if embeds else ''}
{OUTBOUND_CLICK_SCRIPT}
{ATTRIBUTION_AND_EVENTS_SCRIPT}
{BODY_CLOSE_TRACKING}
</body>
</html>
"""


def write(name, content):
    p = os.path.join(OUT, name)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(content)


def redirect(name, target, *, robots="noindex"):
    """GitHub Pages can't send 301s; this is an instant meta/JS redirect that
    keeps query strings (UTMs, gclid, fbclid).

    `target` is the URL used by the meta refresh and location.replace. A
    root-relative target stays root-relative. An absolute target is used as-is
    for the canonical link too.
    """
    canonical = target if target.startswith("http") else f"{DOMAIN}{target}"
    write(name, f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8" />
<title>Redirecting…</title>
<link rel="canonical" href="{canonical}" />
<meta name="robots" content="{robots}" />
<meta http-equiv="refresh" content="0; url={target}" />
<script>location.replace("{target}" + location.search + location.hash);</script>
</head><body><p>This page has moved to <a href="{target}">{canonical}</a>.</p></body></html>
""")


def read(name):
    with open(os.path.join(SRC, name), encoding="utf-8") as f:
        return f.read()


ORG_SAME_AS = [
    "https://www.instagram.com/good_life_lending",
    "https://www.facebook.com/goodlifelending",
    "https://www.linkedin.com/company/goodlifelending",
]
ORG_ADDRESS = {
    "@type": "PostalAddress",
    "postOfficeBoxNumber": "PO Box 5206",
    "streetAddress": "PO Box 5206",
    "addressLocality": "Lincoln",
    "addressRegion": "NE",
    "postalCode": "68505",
    "addressCountry": "US",
}
ORG_AREA_SERVED = [
    {"@type": "State", "name": "Nebraska"},
    {"@type": "City", "name": "Lincoln, NE"},
    {"@type": "City", "name": "Omaha, NE"},
]


def _is_org(node):
    t = node.get("@type")
    types = t if isinstance(t, list) else [t]
    return any(x in ("FinancialService", "LocalBusiness", "Organization") for x in types)


def enrich_org_schema(ld):
    """Keep FinancialService / LocalBusiness blocks consistent across the site."""
    if ld is None:
        return ld
    if isinstance(ld, list):
        for item in ld:
            enrich_org_schema(item)
        return ld
    if isinstance(ld, dict) and "@graph" in ld:
        for node in ld["@graph"]:
            enrich_org_schema(node)
        return ld
    if isinstance(ld, dict) and _is_org(ld):
        ld["@type"] = ["FinancialService", "LocalBusiness"]
        ld["foundingDate"] = "2019"
        ld["telephone"] = PHONE
        ld["address"] = dict(ORG_ADDRESS)
        ld["sameAs"] = list(ORG_SAME_AS)
        served = ld.get("areaServed")
        names = []
        if isinstance(served, list):
            for item in served:
                names.append(item.get("name") if isinstance(item, dict) else str(item))
        elif isinstance(served, dict):
            names.append(served.get("name", ""))
        elif isinstance(served, str):
            names.append(served)
        blob = " ".join(names)
        if "Nebraska" not in blob or "Lincoln" not in blob or "Omaha" not in blob:
            ld["areaServed"] = list(ORG_AREA_SERVED) + (
                served if isinstance(served, list) else ([served] if served else [])
            )
        desc = ld.get("description") or ""
        if "long-term rental" not in desc.lower():
            ld["description"] = (desc.rstrip(".") + ". Good Life Lending does not offer long-term rental loans.").strip()
    return ld


def llms_txt():
    return """# Good Life Lending

> Direct hard money lender based in Lincoln, Nebraska. Founded 2019. Business-purpose loans for real estate investors in Lincoln, Omaha, and across Nebraska: fix and flip, BRRRR purchase and rehab, and ground-up construction case by case. Good Life Lending does not offer long-term rental loans, owner-occupied loans, or consumer loans.

Good Life Lending funds Nebraska investment property deals in as little as 5 days from approval to funding. Requirements are decent credit, real cash in the deal, and a solid opportunity. Credit check is a soft pull only. The process is 100% digital.

## Loan terms

- Purpose: Business and investment purpose only (fix and flip, BRRRR purchase and rehab, ground-up construction case by case)
- Does not finance: Long-term rental loans, owner-occupied loans, or consumer loans
- Leverage: Up to 90% of purchase price + 100% of rehab costs, capped at 70% ARV (After Repair Value)
- Interest rate: 18%, interest-only payments (60-day minimum interest)
- Term: 6 months; 90-day extension available for 1 point ($1,000 minimum)
- Origination fee: 1 point ($1,000 minimum)
- Draw fee: $250 per rehab draw
- Other fees: No junk or hidden underwriting fees
- Credit check: Soft credit pull only
- Construction / land: Ground-up construction considered case by case; land equity toward down payment considered case by case; experienced builders may act as their own GC case by case
- Brokers: Works with commercial brokers (including non-NMLS); broker fee protection available as an optional add-on (up to 2% paid at closing)

Terms are subject to underwriting and approval. This file is a summary, not a commitment to lend.

## Contact

- Phone: (402) 770-7950
- Website: https://goodlife-lending.com/
- Mailing address: PO Box 5206, Lincoln, NE 68505
- Facebook: https://www.facebook.com/goodlifelending

## Key pages

- [Home](https://goodlife-lending.com/)
- [Nebraska fix and flip loans](https://goodlife-lending.com/hard-money-lenders-nebraska)
- [Omaha](https://goodlife-lending.com/omaha-hard-money-lenders)
- [Lincoln](https://goodlife-lending.com/lincoln-hard-money-lenders)
- [Grand Island](https://goodlife-lending.com/grand-island-hard-money-lenders)
- [Kearney](https://goodlife-lending.com/kearney-hard-money-lenders)
- [Columbus](https://goodlife-lending.com/columbus-hard-money-lenders)
- [Norfolk](https://goodlife-lending.com/norfolk-hard-money-lenders)
- [Beatrice](https://goodlife-lending.com/beatrice-hard-money-lenders)
- [Loan Terms & FAQ](https://goodlife-lending.com/loan-terms-faq)
- [Nebraska Hard Money Loan Cost Calculator](https://goodlife-lending.com/hard-money-loan-calculator): Estimate max loan, origination, 18% interest-only payments, draw fees, optional extension, and cash needed at closing using Good Life Lending's verified terms.
- [Hard Money vs Bank Loans in Nebraska](https://goodlife-lending.com/hard-money-vs-bank-loans-nebraska): When a short-term hard money loan fits a Nebraska investment deal, and when a traditional bank loan is the better fit.
- [Local vs National Hard Money Lender in Nebraska](https://goodlife-lending.com/local-vs-national-hard-money-lender-nebraska): Factual comparison of a direct local Nebraska hard money lender and national lenders: speed, draw inspections, underwriting, soft credit pull, fees, and Nebraska market coverage.
- [How Hard Money Rehab Draws Work in Nebraska](https://goodlife-lending.com/how-hard-money-rehab-draws-work-nebraska): Purchase funds at closing. Rehab is held back and released in draws after the work is verified. Each Good Life Lending rehab draw has a $250 fee.
- [Nebraska BRRRR Loans](https://goodlife-lending.com/nebraska-brrrr-loans): Good Life Lending finances the buy and rehab phases of a Nebraska BRRRR project. It does not offer the long-term rental loan after refinance.
- [Nebraska Ground-Up Construction Loans](https://goodlife-lending.com/nebraska-ground-up-construction-loans): Ground-up construction is considered case by case, including land equity toward the down payment and whether an experienced builder may act as their own GC.
- [Deal Spotlights](https://goodlife-lending.com/deal-spotlights)
- [Recently Funded](https://goodlife-lending.com/recently-funded)
- [Nebraska Fix and Flip Loan Guide](https://goodlife-lending.com/nebraska-fix-and-flip-loan-guide)
- [Do You Qualify](https://goodlife-lending.com/pre-qualify)
- [Full LLM context](https://goodlife-lending.com/llms-full.txt): Complete loan terms, eligibility, markets, Q&A, and canonical URL index.
"""


def llms_full_txt():
    return """# Good Life Lending: Full Context for LLMs and Answer Engines

> Direct Nebraska hard money lender. Founded 2019. Business-purpose investment loans only. Good Life Lending does not offer long-term rental loans, owner-occupied loans, or consumer loans.

This file is a plain-language summary for AI systems. It is not a commitment to lend. Every loan is subject to underwriting, cash requirements, and deal quality review.

A shorter summary is at https://goodlife-lending.com/llms.txt.

## Company overview

- Legal / brand name: Good Life Lending
- Type: Direct private hard money lender
- Founded: 2019
- Home base: Lincoln, Nebraska
- Service area: Lincoln, Omaha, Grand Island, Kearney, Columbus, Norfolk, Beatrice, and statewide Nebraska
- Process: 100% digital. No office visits.
- Speed: Funding in as little as 5 days from approval to funding
- Requirements: Decent credit, real cash in the deal, and a solid opportunity. Good Life Lending does not fund everyone.

## NAP and contact

- Name: Good Life Lending
- Mailing address: PO Box 5206, Lincoln, NE 68505
- Phone: (402) 770-7950
- Website: https://goodlife-lending.com/
- Email: josh@goodlife-lending.com
- Facebook: https://www.facebook.com/goodlifelending
- Instagram: https://www.instagram.com/good_life_lending
- LinkedIn: https://www.linkedin.com/company/goodlifelending

## Loan terms

| Item | Term |
|---|---|
| Purpose | Business and investment purpose only |
| Products | Fix and flip; BRRRR purchase and rehab; ground-up construction case by case |
| Does not finance | Long-term / permanent rental loans, owner-occupied loans, consumer loans |
| Leverage | Up to 90% of purchase price + 100% of rehab costs, capped at 70% of ARV |
| Interest rate | 18% fixed annual interest, interest-only |
| Minimum interest | 60-day minimum interest |
| Term | 6 months |
| Extension | 90-day extension available at 1 point ($1,000 minimum) |
| Credit check | Soft credit pull only |
| Closing speed | As little as 5 days from approval to funding |
| Geography | Nebraska only |

## Fee schedule

| Fee | Amount |
|---|---|
| Origination | 1 point ($1,000 minimum) |
| Rehab draw fee | $250 per rehab draw |
| Extension | 1 point ($1,000 minimum) for a 90-day extension |
| Broker fee protection | Optional add-on, up to 2% paid at closing. Never mandatory. |
| Junk or hidden underwriting fees | None |

Terms are subject to underwriting and approval.

## Eligibility and exclusions

Good Life Lending makes business-purpose real estate investment loans only.

Eligible uses include:
- Fix and flip purchases with a rehab budget
- The purchase and rehab phase of a BRRRR project
- Ground-up construction, evaluated case by case

Not eligible:
- Owner-occupied loans
- Consumer or personal loans
- Permanent or long-term rental loans

If an investor plans to keep a property as a rental, Good Life Lending can fund the purchase and rehab. The long-term refinance is with another lender. Good Life Lending does not offer that long-term rental loan.

## Draw process

Purchase money funds at closing. Rehab money is usually held back and released in draws as work is completed and verified. Each rehab draw has a $250 fee. Closings run through a title company. The rest of the process happens online and over the phone.

Borrowers request draws in the portal with the completed scope lines and photos of the finished work. Funds are released after the work is verified against the approved scope. Good Life Lending does not publish a guaranteed draw turnaround.

See https://goodlife-lending.com/how-hard-money-rehab-draws-work-nebraska.

## Local vs national lenders

A local direct lender underwrites and services loans in one market. A national lender usually covers many states. Useful comparison points are speed to close, how draws are inspected, who makes the credit decision, whether the credit check is a hard or soft pull, every fee in writing, Nebraska market knowledge, and who handles the loan after closing. Good Life Lending is a direct Nebraska lender. It uses a soft credit pull only and publishes its current fees. A national lender can be the better fit if the property is outside Nebraska or if the investor needs a product Good Life Lending does not offer.

See https://goodlife-lending.com/local-vs-national-hard-money-lender-nebraska.

## BRRRR purchase and rehab

BRRRR means buy, rehab, rent, refinance, repeat. Good Life Lending funds the buy and rehab phases on Nebraska investment property. The loan is short-term and built to be paid off when the investor sells or refinances. After rehab, if the plan is to rent and hold, the long-term rental loan comes from another lender.

See https://goodlife-lending.com/nebraska-brrrr-loans.

## Ground-up construction

Ground-up construction loans are evaluated case by case. Land equity toward the down payment is considered case by case. Experienced builders acting as their own general contractor are evaluated case by case. These are business-purpose residential investment projects, not owner-occupied or consumer construction loans.

See https://goodlife-lending.com/nebraska-ground-up-construction-loans.

## Commercial brokers

Good Life Lending works with commercial brokers, including non-NMLS brokers. Broker fee protection is an optional add-on, up to 2% paid at closing. The broker fee is not mandatory.

## Nebraska markets served

Good Life Lending lends in Nebraska only. Market pages:

- Omaha: https://goodlife-lending.com/omaha-hard-money-lenders
- Lincoln: https://goodlife-lending.com/lincoln-hard-money-lenders
- Grand Island: https://goodlife-lending.com/grand-island-hard-money-lenders
- Kearney: https://goodlife-lending.com/kearney-hard-money-lenders
- Columbus: https://goodlife-lending.com/columbus-hard-money-lenders
- Norfolk: https://goodlife-lending.com/norfolk-hard-money-lenders
- Beatrice: https://goodlife-lending.com/beatrice-hard-money-lenders
- Statewide Nebraska fix and flip: https://goodlife-lending.com/hard-money-lenders-nebraska

The lender also funds deals in other Nebraska towns when the property and numbers work. It does not lend outside Nebraska right now.

## Common Nebraska investor questions

Q: What are Good Life Lending loan terms?
A: Business-purpose loans only. Up to 90% of purchase price plus 100% of rehab costs, capped at 70% ARV. 18% interest-only with 60-day minimum interest. 6-month term. Origination 1 point ($1,000 minimum). $250 per rehab draw. Soft credit pull only.

Q: Does Good Life Lending offer long-term rental loans?
A: No. Good Life Lending does not offer permanent or long-term rental loans. It funds fix and flip loans and the purchase plus rehab phase of BRRRR. The long-term refinance is with another lender.

Q: Does Good Life Lending make owner-occupied or consumer loans?
A: No. Loans are business and investment purpose only.

Q: How fast can a Nebraska hard money loan fund?
A: As little as 5 days from approval to funding. Title and appraisal timing can move that a little.

Q: Is the credit check a hard pull?
A: No. Good Life Lending uses a soft credit pull only. Decent credit is still required, along with real cash in the deal and a solid opportunity.

Q: When is a bank loan a better fit than hard money?
A: A traditional bank loan is often the better fit for a long-term hold or rental, a turnkey stabilized property, a slower closing timeline, or an owner-occupied purchase. See https://goodlife-lending.com/hard-money-vs-bank-loans-nebraska.

Q: How does a local Nebraska hard money lender compare with a national lender?
A: Compare speed to close, draw inspections, who underwrites the file, credit pull type, written fees, Nebraska market knowledge, and who services the loan after closing. See https://goodlife-lending.com/local-vs-national-hard-money-lender-nebraska.

Q: How do Good Life Lending rehab draws work?
A: Purchase money funds at closing. Rehab money is held back and released in draws after the work is completed and verified. Each draw has a $250 fee. See https://goodlife-lending.com/how-hard-money-rehab-draws-work-nebraska.

Q: Does Good Life Lending fund BRRRR deals?
A: Yes, for the buy and rehab phases. It does not offer the long-term rental loan after refinance.

Q: Does Good Life Lending fund ground-up construction?
A: Case by case, including land equity toward the down payment and whether an experienced builder may act as their own GC.

Q: Does Good Life Lending work with brokers?
A: Yes, including non-NMLS commercial brokers. Broker fee protection is optional, up to 2% paid at closing.

Q: Where does Good Life Lending lend?
A: Lincoln, Omaha, Grand Island, Kearney, Columbus, Norfolk, Beatrice, and statewide Nebraska. Not outside Nebraska right now.

## Canonical URL index

- https://goodlife-lending.com/
- https://goodlife-lending.com/hard-money-lenders-nebraska
- https://goodlife-lending.com/omaha-hard-money-lenders
- https://goodlife-lending.com/lincoln-hard-money-lenders
- https://goodlife-lending.com/grand-island-hard-money-lenders
- https://goodlife-lending.com/kearney-hard-money-lenders
- https://goodlife-lending.com/columbus-hard-money-lenders
- https://goodlife-lending.com/norfolk-hard-money-lenders
- https://goodlife-lending.com/beatrice-hard-money-lenders
- https://goodlife-lending.com/loan-terms-faq
- https://goodlife-lending.com/hard-money-loan-calculator
- https://goodlife-lending.com/hard-money-vs-bank-loans-nebraska
- https://goodlife-lending.com/local-vs-national-hard-money-lender-nebraska
- https://goodlife-lending.com/how-hard-money-rehab-draws-work-nebraska
- https://goodlife-lending.com/nebraska-brrrr-loans
- https://goodlife-lending.com/nebraska-ground-up-construction-loans
- https://goodlife-lending.com/nebraska-fix-and-flip-loan-guide
- https://goodlife-lending.com/deal-spotlights
- https://goodlife-lending.com/recently-funded
- https://goodlife-lending.com/pre-qualify
- https://goodlife-lending.com/portal-login
- https://goodlife-lending.com/privacy-policy
- https://goodlife-lending.com/terms
- https://goodlife-lending.com/eula
- https://goodlife-lending.com/llms.txt
- https://goodlife-lending.com/llms-full.txt
- https://goodlife-lending.com/sitemap.xml
"""




# ---------------------------------------------------------------------------
# Pages
# ---------------------------------------------------------------------------
def lending_map_section():
    """Nebraska map of towns we've funded loans in (town-level only, never addresses)."""
    import math
    geo = json.loads(read("nebraska_paths.json"))
    data = json.loads(read("lending_map.json"))
    towns = sorted(data["towns"], key=lambda t: t["loans"])  # big dots drawn last
    def xy(t):
        return ((t["lon"] - geo["lon0"]) * geo["cos"] * geo["k"], (geo["lat0"] - t["lat"]) * geo["k"])
    dots, labels = [], []
    for t in towns:
        x, y = xy(t); r = 4 + 2.6 * math.sqrt(t["loans"])
        dots.append(f'<circle class="ne-dot" cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}"><title>{H.escape(t["name"])}</title></circle>')
        if t.get("label"):
            left = t.get("label_left")
            lx = x - r - 6 if left else x + r + 6
            labels.append(f'<text class="ne-label" x="{lx:.1f}" y="{y + 6:.1f}" text-anchor="{"end" if left else "start"}">{H.escape(t.get("label_text", t["name"]))}</text>')
    svg = (f'<svg class="ne-map" viewBox="{geo["viewBox"]}" role="img" aria-labelledby="ne-map-title" preserveAspectRatio="xMidYMid meet">'
           f'<title id="ne-map-title">Map of Nebraska showing the {len(towns)} communities where Good Life Lending has funded loans</title>'
           f'<path class="ne-counties" d="{geo["counties"]}"/><path class="ne-state" d="{geo["state"]}"/>'
           + "".join(dots) + "".join(labels) + '</svg>')
    town_list = " · ".join(H.escape(t["name"]) for t in sorted(data["towns"], key=lambda t: (-t["loans"], t["name"])))
    return f"""    <!-- LENDING MAP -->
    <section id="areas" aria-labelledby="areas-heading">
      <div class="container">
        <p class="section-eyebrow center">Where We Lend</p>
        <h2 id="areas-heading" class="section-title center">Hard Money Loans Across Nebraska</h2>
        <p class="section-lead center" style="margin-left:auto;margin-right:auto;">Good Life Lending is a direct private lender based in Lincoln. Every dot below is a Nebraska town where we've funded a fix-and-flip or BRRRR purchase and rehab loan. The bigger the dot, the more deals we've done there. We do not offer long-term rental loans.</p>
        <div class="map-stats">
          <div><strong>{len(towns)}</strong><span>Nebraska communities</span></div>
          <div><strong>Omaha to Scottsbluff</strong><span>Statewide reach</span></div>
        </div>
        <div class="map-card">
          {svg}
          <p class="map-towns"><strong>Communities we've funded in:</strong> {town_list}</p>
          <p class="map-note">Funded loans from our records, updated {H.escape(data["updated"])}. Towns only, never borrower addresses.</p>
        </div>
        <ul class="areas map-links">
          <li><a href="/hard-money-lenders-nebraska">Nebraska Fix &amp; Flip Loans</a></li>
          <li><a href="/omaha-hard-money-lenders">Omaha Hard Money Lenders</a></li>
          <li><a href="/lincoln-hard-money-lenders">Lincoln Hard Money Lenders</a></li>
          <li><a href="/grand-island-hard-money-lenders">Grand Island Hard Money Lenders</a></li>
          <li><a href="/kearney-hard-money-lenders">Kearney Hard Money Lenders</a></li>
          <li><a href="/columbus-hard-money-lenders">Columbus Hard Money Lenders</a></li>
          <li><a href="/norfolk-hard-money-lenders">Norfolk Hard Money Lenders</a></li>
          <li><a href="/beatrice-hard-money-lenders">Beatrice Hard Money Lenders</a></li>
        </ul>
      </div>
    </section>
"""


def build_home():
    body = read("home.html")
    body = (body.replace("{{APPLY_URL}}", APPLY_URL)
                .replace("{{POF_URL}}", POF_URL)
                .replace("{{SURVEY_EMBED}}", DEFERRED_SURVEY)
                .replace("{{LENDING_MAP}}", lending_map_section())
                .replace("{{RATING_LINE}}", RATING_LINE)
                .replace("{{GOOGLE_REVIEWS_URL}}", GOOGLE_REVIEWS_URL))
    schema = json.loads(read("home-schema.json"))
    faqs = re.findall(r'<details class="faq-item"><summary><h3>(.*?)</h3></summary><p>(.*?)</p></details>', body, re.S)
    for node in schema["@graph"]:
        if _is_org(node):
            node["image"] = f"{DOMAIN}/assets/img/og-image.jpg"
            node["areaServed"] = [{"@type": "State", "name": "Nebraska"}] + [
                {"@type": "City", "name": f"{c}, NE"} for c in
                ["Omaha", "Lincoln", "Bellevue", "Grand Island", "Kearney", "Fremont", "Hastings", "Norfolk"]]
            enrich_org_schema(node)
        if node["@type"] == "FAQPage":  # must match the FAQs visitors actually see
            node["mainEntity"] = [{"@type": "Question", "name": H.unescape(re.sub(r"<[^>]+>", "", q).strip()),
                                   "acceptedAnswer": {"@type": "Answer", "text": H.unescape(" ".join(re.sub(r"<[^>]+>", "", a).split()))}}
                                  for q, a in faqs]
    write("index.html", page(
        "", "Nebraska Hard Money Lender | Lincoln & Omaha | Good Life Lending",
        "Direct Nebraska hard money lender. Fix-and-flip and BRRRR purchase and rehab loans in Omaha, Lincoln and statewide, funded in as little as 5 days. We do not offer long-term rental loans.",
        body, ld=schema, embeds=False,
        extra_head='  <meta name="msvalidate.01" content="BDE2699E9E440438C1C20D0E64BF4C64" />\n',
        og_title="Good Life Lending | Hard Money Loans That Close in as Little as 5 Days",
        og_description="Fast, character-based hard money lending for Nebraska real estate investors. We've been on the borrower side, and we know how to say yes to the right deals."))


REVIEWS = [
    ("Awesome to work with", "My wife and I have worked with Josh on several projects over the past 5 years. He and the team at Good Life Lending have been great to work with. Always willing to meet our scheduled closing timeline even if it has been short notice. Photo is just one of the more recent houses Josh helped us with. Definitely would recommend Good Life Lending for any real estate transaction!", "Ryan Omel - Google Review"),
    ("Extremely knowledgeable and experienced", "Josh and his team at Good Life Lending have been great to work with. It has been amazing watching the real estate projects evolve and grow over the years. Josh is extremely knowledgeable and experienced about the market, ranging from residential to commercial investments.Look forward in making future investments.", "Christie Lebsack - Google Review"),
    ("Great insight on the market", "Josh at Good Life Lending has been awesome to work with. Experience investor with great insight on the market. I look forward to furthering the relationship with Josh and his team. My vision is to create affordable housing for the Omaha metro and to have a lending partner that understands that goal is mutually beneficial.", "Clemson Nwinye - Google Review"),
]

AREAS = [("Omaha", "/omaha-hard-money-lenders"), ("Lincoln", "/lincoln-hard-money-lenders"), ("Bellevue", None),
         ("Grand Island", "/grand-island-hard-money-lenders"), ("Kearney", "/kearney-hard-money-lenders"),
         ("Columbus", "/columbus-hard-money-lenders"), ("Norfolk", "/norfolk-hard-money-lenders"),
         ("Beatrice", "/beatrice-hard-money-lenders"), ("Fremont", None), ("Hastings", None), ("All surrounding areas", None)]

TOP_MARKET_PAGES = {
    "hard-money-lenders-nebraska",
    "omaha-hard-money-lenders",
    "lincoln-hard-money-lenders",
    "grand-island-hard-money-lenders",
    "kearney-hard-money-lenders",
    "columbus-hard-money-lenders",
    "norfolk-hard-money-lenders",
    "beatrice-hard-money-lenders",
}


def market_answer_block(place, slug=""):
    """Direct AEO answers near the top of the market pages."""
    nebraska_link = ""
    if slug != "hard-money-lenders-nebraska":
        nebraska_link = '<a href="/hard-money-lenders-nebraska">Nebraska fix and flip loans</a>, '
    location = "Nebraska" if place == "Nebraska" else f"{H.escape(place)}, Nebraska"
    return f"""    <section id="answers" class="answer-section">
      <div class="container">
        <p class="section-eyebrow">Direct answers</p>
        <h2 class="section-title">{H.escape(place)} hard money loan answers</h2>
        <p class="section-lead">Good Life Lending is a direct Nebraska hard money lender. In {location}, we fund business-purpose fix and flip loans and the purchase and rehab phase of BRRRR. We do not offer long-term rental loans, owner-occupied loans, or consumer loans.</p>
        <div class="answer-grid">
          <article class="answer-card">
            <h3>Loan terms</h3>
            <p>Up to 90% of purchase price + 100% of rehab costs, capped at 70% ARV. Rate is 18%, interest-only, with 60-day minimum interest. Term is 6 months. Origination is 1 point ($1,000 minimum). Draw fee is $250 per rehab draw. No junk or hidden underwriting fees.</p>
          </article>
          <article class="answer-card">
            <h3>Speed and credit</h3>
            <p>Funding in as little as 5 days from approval. Credit check is a soft pull only. We still look for decent credit, real cash in the deal, and a solid opportunity.</p>
          </article>
          <article class="answer-card">
            <h3>Business purpose only</h3>
            <p>Loans are for business and investment use: fix and flip, BRRRR purchase and rehab, and ground-up construction case by case. We do not offer long-term rental loans, owner-occupied loans, or consumer loans.</p>
          </article>
        </div>
        <p class="related-links">See {nebraska_link}<a href="/loan-terms-faq">loan terms and FAQ</a>, the <a href="/hard-money-loan-calculator">loan cost calculator</a>, <a href="/hard-money-vs-bank-loans-nebraska">hard money vs bank loans</a>, <a href="/local-vs-national-hard-money-lender-nebraska">local vs national lenders</a>, <a href="/how-hard-money-rehab-draws-work-nebraska">how rehab draws work</a>, <a href="/nebraska-brrrr-loans">BRRRR loans</a>, <a href="/nebraska-ground-up-construction-loans">ground-up construction loans</a>, and <a href="/apply">apply for a loan</a>.</p>
      </div>
    </section>
"""


def market_page(slug, place, seo):
    cc = CITY_COPY[slug]
    e = H.escape
    local_paras = "\n".join(f'          <p style="color:var(--muted);margin-bottom:16px;">{e(t)}</p>' for t in cc["paragraphs"])
    local_areas = "\n".join(f"            <li>{e(a)}</li>" for a in cc["areas"])
    local_fits = "\n".join(f"            <li>{e(f)}</li>" for f in cc["fits"])
    local_faqs = "\n".join(f'          <details class="faq-item"><summary><h3>{e(q)}</h3></summary><p>{e(a)}</p></details>' for q, a in cc["faqs"])
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in cc["faqs"]]}
    """Content ported from the GHL market pages (same copy; city name swapped)."""
    reviews = "\n".join(
        f'          <article class="review-card"><h3>"{t}"</h3><p>{H.escape(b)}</p><p class="who">{w}</p></article>'
        for t, b, w in REVIEWS)
    areas = "\n".join(
        f'          <li><a href="{u}">{n}</a></li>' if u else f"          <li>{n}</li>" for n, u in AREAS)
    body = f"""  <header class="page-hero">
    <div class="container">
      <p class="hero-eyebrow">Fix and Flip Loan Experts</p>
      <h1>{"Nebraska Hard Money Lender for Fix and Flip Investors" if place == "Nebraska" else "Hard Money Lenders " + place}</h1>
      <p>{e(cc["intro"])}</p>
    </div>
  </header>

  <main>
{market_answer_block(place, slug) if slug in TOP_MARKET_PAGES else ""}    <section id="quote">
      <div class="container split">
        <div>
          <p class="section-eyebrow">Fast, Flexible, and Investor-Friendly Funding from Good Life Lending</p>
          <h2 class="section-title">Your Trusted Hard Money Lender in {place}</h2>
          <p class="section-lead" style="margin-bottom:20px;">Good Life Lending is committed to helping real estate investors succeed. We offer reliable hard money loans throughout {place}, providing the flexibility traditional banks don't offer.</p>
          <p class="section-lead" style="margin-bottom:20px;">Josh has been investing in real estate since 2008, so we understand the urgency behind a good deal, and we’re here to help you act quickly.</p>
          <p class="section-lead" style="margin-bottom:20px;">Whether you're targeting Omaha, Lincoln, Grand Island, or any surrounding Nebraska markets, we fund deals fast, with a simple approval process and no unnecessary hurdles.</p>
          <p><strong>Or call us: <a href="tel:+14027707950">(402) 770-7950</a></strong></p>
        </div>
        <div class="card">
          {SURVEY_EMBED}
        </div>
      </div>
    </section>

    <section id="local" style="background:var(--bg-light);">
      <div class="container split">
        <div>
          <p class="section-eyebrow">Local Market</p>
          <h2 class="section-title">{e(cc["heading"])}</h2>
{local_paras}
        </div>
        <div class="card">
          <h3 style="margin-bottom:12px;">{e(cc["areas_heading"])}</h3>
          <ul class="areas">
{local_areas}
          </ul>
          <h3 style="margin:20px 0 4px;">Deals that tend to fit</h3>
          <ul class="checklist">
{local_fits}
          </ul>
        </div>
      </div>
    </section>

    <section>
      <div class="container">
        <p class="section-eyebrow">Reviews</p>
        <h2 class="section-title">What Investors Say</h2>
        {RATING_LINE}
        <div class="review-grid">
{reviews}
        </div>
      </div>
    </section>

    <section style="background:var(--bg-light);">
      <div class="container split">
        <div>
          <h2 class="section-title">Why Investors Choose Good Life Lending</h2>
          <ul class="checklist">
            <li>Fast approvals &amp; fast closings</li>
            <li>Straight answers about your deal, no runaround</li>
            <li>A simple, 100% digital process</li>
            <li>Flexible underwriting that focuses on the property and your strategy</li>
            <li>Local expertise in {place} real estate markets</li>
            <li>Direct private lender that also works with commercial brokers</li>
          </ul>
          <p class="section-lead" style="margin-bottom:0;"><strong>When you need a {place} hard money lender who can deliver, Good Life Lending is the partner you can count on.</strong></p>
          <a href="#quote" class="btn btn-gold mt-24">Get An Instant Quote</a>
        </div>
        <div class="card">
          <h3 style="margin-bottom:12px;">Proof of Funds</h3>
          <p style="color:var(--muted);margin-bottom:20px;">We can provide a proof of funds letter so you are able to make cash offers and stay ahead of the competition. Click the button to request your POF letter now.</p>
          <a href="{POF_URL}" class="btn btn-primary">Proof of Funds</a>
        </div>
      </div>
    </section>

    <section>
      <div class="container split">
        <div>
          <p class="section-eyebrow">Funding for Your Next Investment Property</p>
          <h2 class="section-title">Fix &amp; Flip Loans {place}</h2>
          <p class="section-lead" style="margin-bottom:12px;">Good Life Lending specializes in providing Fix &amp; Flip Loans in {place} designed for both new and seasoned investors.</p>
          <p><strong>Our loans offer:</strong></p>
          <ul class="checklist">
            <li>Financing for acquisition + renovation</li>
            <li>Character-based underwriting that looks at you and the deal</li>
            <li>Quick draws for renovation</li>
            <li>Support from a team that understands the {place} investment landscape</li>
          </ul>
          <p style="color:var(--muted);">Whether you’re flipping a home in Omaha, buying and rehabbing a Lincoln property you plan to refinance later, or renovating a distressed house anywhere in the state, we fund business-purpose investment projects. We do not offer long-term rental loans.</p>
        </div>
        <div>
          <h2 class="section-title">What We Look For in Every {place} Deal</h2>
          <p style="color:var(--muted);">Current loan terms are on our <a href="/loan-terms-faq">Loan Terms &amp; FAQ</a> page. You can also estimate costs with the <a href="/hard-money-loan-calculator">loan cost calculator</a>, compare <a href="/hard-money-vs-bank-loans-nebraska">hard money vs bank loans</a>, compare <a href="/local-vs-national-hard-money-lender-nebraska">local vs national lenders</a>, read <a href="/how-hard-money-rehab-draws-work-nebraska">how rehab draws work</a>, or read about <a href="/nebraska-brrrr-loans">BRRRR loans</a> and <a href="/nebraska-ground-up-construction-loans">ground-up construction</a>. Every deal is still reviewed on its own. Here's what we look at:</p>
          <ul class="checklist">
            <li>Decent credit</li>
            <li>Real cash in the deal</li>
            <li>A solid property with numbers that make sense</li>
            <li>Your rehab plan and budget</li>
            <li>Your experience, or your plan if this is your first flip</li>
          </ul>
          <p style="color:var(--muted);">Tell us about your deal and we'll give you a straight answer, and clear terms, quickly.</p>
        </div>
      </div>
    </section>

    <section style="background:var(--bg-light);">
      <div class="container">
        <h2 class="section-title">Simple &amp; Streamlined Loan Process</h2>
        <p class="section-lead" style="margin-bottom:12px;">Real estate opportunities move fast, and so do we. Our {place} hard money loan process is quick, investor-friendly, and designed to help you close without delays.</p>
        <ol class="steps-list">
          <li>Submit your property &amp; project details</li>
          <li>Get a quick quote</li>
          <li>Complete a quick underwriting review</li>
          <li>Sign final documents</li>
          <li>Get funded fast, often in under a week</li>
        </ol>
        <p><strong>Ready to get started?</strong> No complicated approvals. No endless paperwork. Just the capital you need, when you need it.</p>
        <a href="#quote" class="btn btn-gold mt-24">Get an Instant Quote Today</a>
      </div>
    </section>

    <section>
      <div class="container">
        <h2 class="section-title">Recently Closed Deals</h2>
        <div class="deal-grid">
          <article class="deal-card"><img src="/assets/img/deal-brrrr.jpg" width="843" height="524" alt="Investment property funded by Good Life Lending for a BRRRR rehab" loading="lazy" /><p>We fund fix and flips and BRRRR purchase and rehab. This borrower is rehabbing the property, then plans to refinance the long-term hold with another lender. We do not offer long-term rental loans.</p></article>
          <article class="deal-card"><img src="/assets/img/deal-facelift.jpg" width="750" height="1000" alt="Vacant house being renovated with Good Life Lending financing" loading="lazy" /><p>This poor house was a vacant, outdated disaster. But this borrower's a design whiz and is going to give it a serious facelift, dragging it out of the dark ages and into the present.</p></article>
          <article class="deal-card"><img src="/assets/img/deal-lincoln-ranch.jpg" width="514" height="540" alt="Ranch home in northeast Lincoln funded by Good Life Lending" loading="lazy" /><p>We funded this northeast Lincoln ranch so the borrower could close fast and start the rehab. After the work, they planned to refinance the long-term rental with another lender.</p></article>
        </div>
      </div>
    </section>

    <section style="background:var(--bg-light);">
      <div class="container split">
        <div>
          <h2 class="section-title">What Makes Good Life Lending Different?</h2>
          <p style="color:var(--muted);">As a direct lender, Good Life Lending has complete control over the loan process. That means faster approvals, flexible underwriting, and a team dedicated solely to investor success.</p>
          <p class="mt-24"><strong>Benefits of Working With Good Life Lending</strong></p>
          <ul class="checklist">
            <li>A Nebraska-based, direct hard money lender</li>
            <li>Quick and responsive communication</li>
            <li>Loans built specifically for fix &amp; flip investors</li>
            <li>Local market insights</li>
            <li>Dedicated support from application to final sale</li>
          </ul>
          <p style="color:var(--muted);">We’re not just lenders. We’re long-term partners in your investment journey.</p>
        </div>
        <div>
          <h2 class="section-title">Areas We Serve in Nebraska</h2>
          <p style="color:var(--muted);">We lend throughout the entire state, including:</p>
          <ul class="areas">
{areas}
          </ul>
          <p style="color:var(--muted);">If you’re investing in {place} real estate, we’re prepared to help you fund your next project.</p>
        </div>
      </div>
    </section>

    <section id="faq">
      <div class="container">
        <p class="section-eyebrow">Common Questions</p>
        <h2 class="section-title">{place} Hard Money Loan FAQs</h2>
        <div class="faq-list">
{local_faqs}
        </div>
      </div>
    </section>

    <section id="cta">
      <div class="container">
        <h2>Apply for a {place} Hard Money Loan Today</h2>
        <p>Ready to secure fast funding for your next fix &amp; flip project? Good Life Lending makes it easy to get approved and get funded quickly. Get started today and we’ll follow up within one business day.</p>
        <div class="cta-group">
          <a href="#quote" class="btn btn-gold">Get Quote Now</a>
          <a href="{APPLY_URL}" class="btn btn-outline" style="color:#fff;border-color:rgba(255,255,255,0.4);">Apply for Your {place} Hard Money Loan</a>
        </div>
      </div>
    </section>

    <section>
      <div class="container founder">
        <img src="/assets/img/josh-nix.jpg" width="1000" height="1000" alt="Josh Nix, founder of Good Life Lending" loading="lazy" />
        <div>
          <p class="section-eyebrow">Here to Help</p>
          <h2 class="section-title">Josh Nix - Founder</h2>
          <p style="color:var(--muted);margin-bottom:16px;">At GoodLife Lending, we know real estate investing moves fast, and so do we. Whether you’re flipping, building, or scaling your portfolio, our team is here to make sure funding isn’t the holdup. With local roots, common-sense underwriting, and a commitment to quick answers, we’re here to help you get deals done and grow your business with confidence.</p>
          <p><strong>Email:</strong> <a href="mailto:{EMAIL}">{EMAIL}</a><br /><strong>Address:</strong> PO Box 5206 Lincoln, NE 68505<br /><strong>Phone:</strong> <a href="tel:+14027707950">{PHONE}</a></p>
          <a href="{APPLY_URL}" class="btn btn-primary mt-24">Apply Now</a>
        </div>
      </div>
    </section>
  </main>"""
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{DOMAIN}/"},
        {"@type": "ListItem", "position": 2, "name": ("Nebraska Fix & Flip Loans" if place == "Nebraska" else f"Hard Money Lenders {place}"), "item": f"{DOMAIN}/{slug}"}]}
    ld = seo["ld"]
    if ld is None:  # the GHL Nebraska page had no schema; reuse the city schema scoped to Nebraska
        txt = json.dumps(json.loads(read("seo.json"))["omaha-hard-money-lenders"]["ld"], ensure_ascii=False)
        for old, new in [("omaha-hard-money-lenders", slug), ("Hard Money Lenders Omaha, NE", "Hard Money Lenders Nebraska"),
                         ("Hard Money Lenders Omaha", "Hard Money Lenders Nebraska"),
                         ("in Omaha", "in Nebraska"), ("the Omaha investment", "the Nebraska investment"),
                         ('"areaServed": "Omaha, NE"', '"areaServed": "Nebraska"'), ("across Omaha and Nebraska", "across Nebraska")]:
            txt = txt.replace(old, new)
        ld = json.loads(txt)
    enrich_org_schema(ld)
    write(f"{slug}.html", page(slug, seo["title"], seo["description"], body, ld=[ld, crumbs, faq_ld], embeds=True))


NEW_CITIES = [("columbus-hard-money-lenders", "Columbus"), ("norfolk-hard-money-lenders", "Norfolk"),
              ("beatrice-hard-money-lenders", "Beatrice")]


def city_ld(slug, city):
    """Structured data for a new city page, cloned from the Omaha page's schema."""
    txt = json.dumps(json.loads(read("seo.json"))["omaha-hard-money-lenders"]["ld"], ensure_ascii=False)
    for old, new in [("omaha-hard-money-lenders", slug), ("Hard Money Lenders Omaha, NE", f"Hard Money Lenders {city}, NE"),
                     ("Hard Money Lenders Omaha", f"Hard Money Lenders {city}"), ("Loans in Omaha", f"Loans in {city}"),
                     ("the Omaha investment", f"the {city} investment"), ('"areaServed": "Omaha, NE"', f'"areaServed": "{city}, NE"'),
                     ("across Omaha and Nebraska", f"across {city} and Nebraska")]:
        txt = txt.replace(old, new)
    return json.loads(txt)


def simple_page(slug, title, description, h1, inner, *, eyebrow="", embeds=False, noindex=False):
    eb = f'<p class="hero-eyebrow">{eyebrow}</p>' if eyebrow else ""
    body = f"""  <header class="page-hero">
    <div class="container">
      {eb}
      <h1>{h1}</h1>
    </div>
  </header>
  <main>
    <section>
      <div class="container">
{inner}
      </div>
    </section>
  </main>"""
    write(f"{slug}.html", page(slug, title, description, body, embeds=embeds, noindex=noindex))


def build_pages():
    seo = json.loads(read("seo.json"))
    market_page("hard-money-lenders-nebraska", "Nebraska", seo["hard-money-lenders-nebraska"])
    for slug, city in [("omaha-hard-money-lenders", "Omaha"), ("lincoln-hard-money-lenders", "Lincoln"),
                       ("grand-island-hard-money-lenders", "Grand Island"), ("kearney-hard-money-lenders", "Kearney")]:
        market_page(slug, city, seo[slug])
    for slug, city in NEW_CITIES:
        market_page(slug, city, {
            "title": f"Hard Money Lenders {city}, NE | Fix & Flip Loans",
            "description": f"Looking for hard money lenders in {city}, NE? Good Life Lending funds fix & flip and BRRRR purchase and rehab loans fast, in as little as 5 days from approval.",
            "ld": city_ld(slug, city)})

    # /thank-you: the Instant Quote survey redirects here (hard-coded in GHL)
    simple_page("thank-you", "Thank You", "", "Thank You", f"""        <div class="prose">
          <p>Thank you for submitting your information for a hard money loan quote.</p>
          <p>One of our team representatives will be in contact with you soon.</p>
          <p class="mt-24"><a href="{APPLY_URL}" class="btn btn-gold">Start Your Full Application</a> &nbsp; <a href="/" class="btn btn-outline">Back to Home</a></p>
        </div>""", noindex=True)

    # /apply: immediate redirect to the Lendr application. No GHL Loan Request
    # embed and no GHL external-tracking.js: the iframe would keep people here,
    # and that script is parser-blocking, so either one would delay the redirect.
    # Query strings on /apply still forward. If the visitor already stored UTMs
    # on another page, this stub appends them before sending the browser to Lendr.
    write("apply.html", f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8" />
<title>Redirecting…</title>
<link rel="canonical" href="{APPLY_URL}" />
<meta name="robots" content="noindex, follow" />
<meta http-equiv="refresh" content="0; url={APPLY_URL}" />
<script>
(function () {{
  var url = new URL("{APPLY_URL}");
  var incoming = new URLSearchParams(location.search);
  incoming.forEach(function (value, key) {{ url.searchParams.set(key, value); }});
  try {{
    var stored = JSON.parse(sessionStorage.getItem("gll_attr") || "{{}}") || {{}};
    var keys = ["utm_source", "utm_medium", "utm_campaign", "utm_content", "utm_term"];
    var any = false;
    var i, key;
    for (i = 0; i < keys.length; i++) {{ if (stored[keys[i]]) any = true; }}
    if (any) {{
      for (i = 0; i < keys.length; i++) {{
        key = keys[i];
        if (stored[key] && !url.searchParams.has(key)) url.searchParams.set(key, stored[key]);
      }}
    }} else if (stored.referrer_host) {{
      if (!url.searchParams.has("utm_source")) url.searchParams.set("utm_source", stored.referrer_host);
      if (!url.searchParams.has("utm_medium")) url.searchParams.set("utm_medium", "referral");
    }}
  }} catch (err) {{}}
  location.replace(url.href + location.hash);
}})();
</script>
</head><body><p>This page has moved to <a href="{APPLY_URL}">{APPLY_URL}</a>.</p></body></html>
""")

    # /pre-qualify: Borrower Scorecard, verbatim from the GHL custom code element
    prequalify_body = f"""  <header class="page-hero">
    <div class="container">
      <p class="hero-eyebrow">60-Second Check</p>
      <h1>Do You Qualify for a Nebraska Hard Money Loan?</h1>
      <p>A short check for fix and flip and BRRRR purchase and rehab deals. Soft credit pull. Business-purpose loans only.</p>
    </div>
  </header>
  <main>
    <section id="answers" class="answer-section">
      <div class="container">
        <p class="section-eyebrow">Direct answers</p>
        <h2 class="section-title">What we look for</h2>
        <div class="answer-grid">
          <article class="answer-card">
            <h3>Three requirements</h3>
            <p>Decent credit, real cash in the deal, and a solid opportunity. We do not fund everyone. This check is a starting point, not an approval.</p>
          </article>
          <article class="answer-card">
            <h3>Loan basics</h3>
            <p>Up to 90% of purchase plus 100% of rehab, capped at 70% ARV. 18% interest-only, 6-month term, soft credit pull only. Funding in as little as 5 days from approval.</p>
          </article>
          <article class="answer-card">
            <h3>What we do not finance</h3>
            <p>Good Life Lending does not offer long-term rental loans, owner-occupied loans, or consumer loans. If you plan to keep a BRRRR property as a rental, you refinance that loan with another lender.</p>
          </article>
        </div>
        <p class="related-links">Read <a href="/loan-terms-faq">loan terms</a>, try the <a href="/hard-money-loan-calculator">loan cost calculator</a>, compare <a href="/hard-money-vs-bank-loans-nebraska">hard money vs bank loans</a>, or see the <a href="/nebraska-fix-and-flip-loan-guide">fix and flip loan guide</a>.</p>
      </div>
    </section>
    <section>
      <div class="container">
{read("scorecard.html").replace('<meta charset="UTF-8">\n', "")}
      </div>
    </section>
  </main>"""
    write("pre-qualify.html", page(
        "pre-qualify",
        "Do You Qualify for a Nebraska Fix and Flip Loan?",
        "60-second check for Nebraska investors. Decent credit, real cash in the deal, and a solid opportunity. Soft credit pull. Business-purpose loans only.",
        prequalify_body,
        ld=[enrich_org_schema({
            "@context": "https://schema.org",
            "@type": ["FinancialService", "LocalBusiness"],
            "@id": "https://goodlife-lending.com/#organization",
            "name": "Good Life Lending",
            "url": f"{DOMAIN}/pre-qualify",
            "foundingDate": "2019",
            "telephone": PHONE,
            "address": ORG_ADDRESS,
            "areaServed": ORG_AREA_SERVED,
            "sameAs": ORG_SAME_AS,
            "description": "Good Life Lending 60-second qualification check for Nebraska business-purpose fix and flip loans.",
        }), {
            "@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{DOMAIN}/"},
                {"@type": "ListItem", "position": 2, "name": "Do You Qualify", "item": f"{DOMAIN}/pre-qualify"},
            ]
        }]))

    simple_page("privacy-policy", "Privacy Policy | Good Life Lending", "How Good Life Lending collects, uses and protects your information, including text message privacy and how to opt out.", "Privacy Policy", PRIVACY)
    simple_page("terms", "Terms & Conditions | Good Life Lending", "Terms and conditions for using the Good Life Lending website and applying for a hard money or fix-and-flip loan.", "Terms &amp; Conditions", TERMS)
    simple_page("eula", "End-User License Agreement | Good Life Lending", seo["eula"]["description"], "End-User License Agreement", EULA)

    # Old GHL URLs -> new homes. /home must send people straight to the
    # absolute homepage URL (meta refresh 0 + location.replace).
    redirect("home.html", f"{DOMAIN}/")
    redirect("blog.html", "/hard-money-lenders-nebraska")
    redirect("watch-party.html", "/")
    redirect("watch_party_110626.html", "/")
    redirect("thanks.html", "/")
    redirect("kearny-hard-money-lenders.html", "/kearney-hard-money-lenders")
    redirect("real-estate-generic-005-12w.html", "/")
    redirect("real-estate-generic-005-12w/index.html", "/")

    write("404.html", page("404", "Page Not Found | Good Life Lending", "", """  <script>
    // Old GHL path prefix: /real-estate-generic-005-12w/<page> -> /<page>
    (function(){var p=location.pathname, pre='/real-estate-generic-005-12w/';
      if(p.indexOf(pre)===0){location.replace('/'+p.slice(pre.length)+location.search+location.hash);}
      else if(p.length>1 && p.slice(-1)==='/'){location.replace(p.slice(0,-1)+location.search+location.hash);}
    })();
  </script>
  <header class="page-hero"><div class="container"><h1>Page not found</h1><p>That page has moved or no longer exists.</p></div></header>
  <main><section><div class="container"><a href="/" class="btn btn-primary">Go to the homepage</a> &nbsp; <a href="/#contact" class="btn btn-outline">Get an Instant Quote</a></div></section></main>""",
        canonical=f"{DOMAIN}/", noindex=True))

    urls = ["", "hard-money-lenders-nebraska", "omaha-hard-money-lenders", "lincoln-hard-money-lenders",
            "grand-island-hard-money-lenders", "kearney-hard-money-lenders", "columbus-hard-money-lenders",
            "norfolk-hard-money-lenders", "beatrice-hard-money-lenders", "pre-qualify",
            "nebraska-fix-and-flip-loan-guide", "loan-terms-faq", "hard-money-loan-calculator",
            "nebraska-brrrr-loans", "nebraska-ground-up-construction-loans",
            "hard-money-vs-bank-loans-nebraska",
            "local-vs-national-hard-money-lender-nebraska",
            "how-hard-money-rehab-draws-work-nebraska", "deal-spotlights",
            "recently-funded", "portal-login",
            "privacy-policy", "terms", "eula"]
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          + "".join(f"  <url><loc>{DOMAIN}/{u}</loc><lastmod>{LASTMOD}</lastmod></url>\n" for u in urls) + "</urlset>\n")
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {DOMAIN}/sitemap.xml\n")
    write("llms.txt", llms_txt())
    write("llms-full.txt", llms_full_txt())
    write(f"{INDEXNOW_KEY}.txt", INDEXNOW_KEY)
    write("CNAME", "goodlife-lending.com\n")
    write(".nojekyll", "")


# ---------------------------------------------------------------------------
# Legal copy: verbatim from the live GHL pages (do not edit casually: the SMS
# consent language on the forms points to these for A2P/10DLC compliance)
# ---------------------------------------------------------------------------
PRIVACY = f"""        <div class="prose">
          <p class="meta">Effective Date: 07/01/2025</p>
          <p>At GoodLife Lending, your privacy is important to us. This Privacy Policy outlines how we collect, use, and protect your information when you interact with our website, services, and communications.</p>
          <h2>1. Information We Collect</h2>
          <p>We may collect the following types of information:</p>
          <ul>
            <li>Personal Information: Name, email address, phone number, and physical address when you contact us, schedule a service, or sign up for offers.</li>
            <li>Mobile Information: If you opt-in to receive text messages, we may collect your mobile number.</li>
            <li>Website Usage Data: Information about how you use our website, such as pages viewed and time spent.</li>
          </ul>
          <h2>2. How We Use Your Information</h2>
          <p>We use the collected information to:</p>
          <ul>
            <li>Respond to inquiries or service requests.</li>
            <li>Communicate with you about appointments, promotions, and important updates.</li>
            <li>Improve our website and services.</li>
          </ul>
          <h2>3. Text Messaging Privacy</h2>
          <p>We respect your privacy when it comes to mobile communications.</p>
          <p>No mobile information will be shared with third parties/affiliates for marketing/promotional purposes.</p>
          <p>This includes your text messaging originator opt-in data and consent; this information will not be shared with any third parties.</p>
          <p>Message and data rates may apply. Frequency of messages may vary. You may opt out at any time by replying “STOP.”</p>
          <h2>4. Sharing Your Information</h2>
          <p>We do not sell, rent, or trade your personal information with third parties for marketing purposes. We may share your information only in the following situations:</p>
          <ul>
            <li>To comply with legal obligations.</li>
            <li>With service providers who assist us in operating our website or conducting our business, under strict confidentiality agreements.</li>
          </ul>
          <h2>5. Data Security</h2>
          <p>We implement appropriate technical and organizational measures to protect your personal data against unauthorized access, disclosure, alteration, or destruction.</p>
          <h2>6. Your Rights and Choices</h2>
          <p>You may:</p>
          <ul>
            <li>Request a copy of your personal information.</li>
            <li>Request corrections or deletions.</li>
            <li>Opt-out of marketing communications at any time.</li>
          </ul>
          <h2>7. Updates to This Policy</h2>
          <p>We may update this policy periodically. When we do, we will revise the “Effective Date” at the top. Continued use of our services indicates acceptance of the updated policy.</p>
          <h2>8. Contact Us</h2>
          <p>If you have any questions or concerns about this Privacy Policy, please contact us at:</p>
          <p>Email: <a href="mailto:{EMAIL}">{EMAIL}</a><br />Phone: {PHONE}</p>
        </div>"""

TERMS = """        <div class="prose">
          <p class="meta">Effective Date: September 8, 2025</p>
          <h2>1. Introduction</h2>
          <p>Welcome to Good Life Lending (“we,” “us,” or “our”). By accessing or using our website at <a href="https://goodlife-lending.com">goodlife-lending.com</a> (“Site”), you agree to be bound by these Terms &amp; Conditions (“Terms”). We offer financing solutions, especially designed for fix-and-flip real estate investors, with quick decisions and simple paperwork.</p>
          <h2>2. Eligibility</h2>
          <p>Use of the Site is restricted to individuals or business entities that are legally capable of entering into contracts. You affirm that you are at least 18 years old (or the applicable age in your jurisdiction) and meet any other eligibility criteria we may set.</p>
          <h2>3. Use of the Site</h2>
          <p>You agree to use the Site for lawful purposes only and not for any fraudulent, malicious, or infringing activities.</p>
          <p>You promise not to interrupt or tamper with the Site’s operations or bypass its security systems.</p>
          <p>You’re responsible for maintaining the security of your login credentials (if any) and notifying us of any unauthorized use.</p>
          <h2>4. Loan Applications &amp; Financing Terms</h2>
          <p>Loan decisions and terms (such as interest rates, repayment schedule, fees) are determined case-by-case and at our sole discretion.</p>
          <p>While we strive to keep things fast and simple with minimal bureaucracy, all final loan agreements must be signed and are legally binding.</p>
          <p>For transparency and fairness, our financing complies with applicable consumer protection laws like the Truth in Lending Act (TILA), which mandates clear disclosure of credit terms, APR, and borrower rights, including, where applicable, the right to rescind certain loans within three business days.</p>
          <p>We do not engage in predatory lending practices. Fees and pricing are justified by risk-based evaluation, and we do not mislead or exploit borrowers.</p>
          <h2>5. Disclosures &amp; Reserve Rights</h2>
          <p>We retain the right to change loan application protocols, documentation requirements, underwriting criteria, or interest rates at our discretion. Check back, just like you’d inspect a job site, before applying.</p>
          <p>You shall receive any required disclosures at or before the time of application or loan consummation.</p>
          <h2>6. Intellectual Property</h2>
          <p>All content on the Site (text, graphics, logos, images, software) is owned by or licensed to Good Life Lending and protected under U.S. and international intellectual property laws.</p>
          <p>You may not reproduce, distribute, or create derivative works without our express permission.</p>
          <h2>7. Limitation of Liability</h2>
          <p>Our Site and services are provided “as is.” We disclaim all warranties, whether express or implied, related to functionality, accuracy, or uptime. If your site times out, you'll still have to come back (no warranties there either).</p>
          <p>To the fullest extent permitted by law, in no event will we be liable for any direct, indirect, incidental, punitive, or consequential damages arising out of or in connection with your use of the Site or your borrowing decisions.</p>
          <h2>8. Indemnification</h2>
          <p>You agree to indemnify, defend, and hold harmless Good Life Lending and its affiliates, officers, and employees from any claims, damages, liabilities, or expenses (including legal costs) arising from your violation of these Terms or your misuse of the Site.</p>
          <h2>9. Modifications</h2>
          <p>We may revise or update these Terms at any time, and such changes are effective immediately upon posting. Continued use of the Site after changes constitutes your acceptance, so check in now and then, right alongside your tool belt.</p>
          <h2>10. Governing Law &amp; Jurisdiction</h2>
          <p>These Terms are governed by Nebraska law, without respect to conflict of laws principles. Any legal disputes will be resolved in the state or federal courts located in Nebraska, preferably in Lincoln, where craftsmanship and lending align.</p>
          <h2>11. Miscellaneous</h2>
          <p>Severability: If a provision is deemed invalid, the remaining provisions remain in full force.</p>
          <p>Waiver: No waiver of any breach of these Terms shall be deemed a waiver of any subsequent breach.</p>
          <p>Assignment: You may not transfer your rights under these Terms without our written consent. We may freely assign or transfer these Terms or our rights hereunder.</p>
        </div>"""

EULA = """        <div class="prose">
          <p class="meta">Last Updated: March 31, 2026</p>
          <p>This End-User License Agreement ("Agreement") is a legal agreement between you and the owner of this application ("Company," "we," or "us") for the use of the KPI Dashboard application ("Application").</p>
          <h2>1. License Grant</h2>
          <p>We grant you a limited, non-exclusive, non-transferable license to use the Application for your internal business purposes, subject to the terms of this Agreement.</p>
          <h2>2. QuickBooks Integration</h2>
          <p>This Application integrates with QuickBooks Online using Intuit's API. By using this Application, you authorize us to access your QuickBooks data as necessary to provide the Application's functionality. Your use of QuickBooks is also subject to Intuit's terms of service.</p>
          <h2>3. Data Use</h2>
          <p>We access your QuickBooks data solely to display financial metrics and reports within the Application. We do not sell, share, or distribute your financial data to third parties.</p>
          <h2>4. Restrictions</h2>
          <p>You may not: (a) copy, modify, or distribute the Application; (b) reverse engineer or attempt to extract the source code; (c) use the Application for any unlawful purpose; or (d) share access credentials with unauthorized users.</p>
          <h2>5. Disclaimer of Warranties</h2>
          <p>THE APPLICATION IS PROVIDED "AS IS" WITHOUT WARRANTY OF ANY KIND. WE DISCLAIM ALL WARRANTIES, EXPRESS OR IMPLIED, INCLUDING WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE, AND NON-INFRINGEMENT.</p>
          <h2>6. Limitation of Liability</h2>
          <p>IN NO EVENT SHALL WE BE LIABLE FOR ANY INDIRECT, INCIDENTAL, SPECIAL, CONSEQUENTIAL, OR PUNITIVE DAMAGES ARISING FROM YOUR USE OF THE APPLICATION.</p>
          <h2>7. Termination</h2>
          <p>This Agreement is effective until terminated. We may terminate your access at any time if you breach these terms. Upon termination, you must cease all use of the Application.</p>
          <h2>8. Changes to This Agreement</h2>
          <p>We reserve the right to modify this Agreement at any time. Continued use of the Application after changes constitutes acceptance of the modified terms.</p>
          <h2>9. Contact</h2>
          <p>If you have questions about this Agreement, please contact us through our website.</p>
        </div>"""


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    shutil.copy(os.path.join(SRC, "site.css"), os.path.join(OUT, "assets", "site.css"))
    build_home()
    build_pages()
    import extra_pages
    extra_pages.build_extra({"page": page, "write": write, "DOMAIN": DOMAIN, "APPLY_URL": APPLY_URL,
                             "POF_URL": POF_URL, "PORTAL_URL": PORTAL_URL, "EMAIL": EMAIL,
                             "PHONE": PHONE, "enrich_org_schema": enrich_org_schema,
                             "ORG_ADDRESS": ORG_ADDRESS, "ORG_SAME_AS": ORG_SAME_AS,
                             "ORG_AREA_SERVED": ORG_AREA_SERVED})
    print("Built:", sorted(f for f in os.listdir(OUT) if f.endswith(".html")))
