# Research notes (checked 27 Dec 2026) — facts the course relies on

## Meta (Facebook + Instagram)
- 6 objectives: Awareness, Traffic, Engagement, Leads, App promotion, Sales. Objective is fixed after creation.
- Advantage+ campaign setup is the default for Sales, Leads, App promotion: one flow, an "Advantage+ on" label.
  - Advantage+ campaign budget is on by default; Advantage+ audience (with optional suggestions) is on by default.
  - "Advantage+ shopping campaigns" were renamed "Advantage+ sales campaigns". Existing customer budget cap was removed (Feb 2025).
  - Sources: developers.facebook.com/docs/marketing-api/advantage-campaigns ; jonloomer.com/advantage-plus-campaign/
- Placements (Oct 2026, rolling out gradually):
  - Sales, Leads and App promotion (some reports add Engagement) no longer let you pick placements manually in the ad set; they use Advantage+ placements.
  - Awareness and Traffic keep manual placements.
  - To keep ads out of Audience Network, Marketplace or the right column, use Advertising settings → Placement controls (account level, by objective). Changes can take up to 48h.
  - Messenger Stories placement removed Aug 27, 2026.
  - Sources: relevantaudience.com/meta/meta-placement-controls-alternatives-documented/ ; growth-onomics.com/meta-advantage-plus-placements-2026-changes/ ; markhub24
- Learning phase: Meta's help says about 50 optimization events within 7 days of the last significant edit. Some accounts see a shorter version (10 events / 3 days) in tests. Budget changes, new creative, new optimization goal and audience edits can reset it.
- Click to WhatsApp:
  - Link the WhatsApp Business number to the Facebook Page first (Page settings → WhatsApp / Linked accounts → code).
  - Then in the ad set: Conversion location = Message destinations / Messaging apps → WhatsApp. Ad CTA: Send WhatsApp message.
  - Page, WhatsApp account and ad account should be in the same business portfolio.
- Detailed targeting exclusions were removed. Detailed targeting is now treated more as a signal under Advantage+ audience.
- Instagram Boost (from the app):
  - Needs a professional account (business/creator) and a payment method. Posts published before switching to professional can't be boosted.
  - Goals: More profile visits / More website visits / More messages. Audience: Automatic or create your own. Then budget, duration, payment.

## Google Ads
- Campaign types: Search, Performance Max, Demand Gen, Display, Shopping, Video, App (+ Smart campaigns).
  - "Create a campaign without a goal's guidance" shows all types.
  - Performance Max appears when the objective is Sales, Leads or Local store visits and promotions.
- Video action campaigns were upgraded to Demand Gen (from Jul 2025, finished by Apr 2026). Demand Gen = YouTube (incl. Shorts), Discover, Gmail, with image and video ads.
- AI Max for Search: a set of features you switch on inside a Search campaign (not a campaign type). It expands search terms and text/URL. DSA campaigns auto-upgrade to AI Max by Sep 2026.
- Payments:
  - Prepaid cards are not accepted for automatic payments. Some countries don't offer manual payments.
  - Available methods depend on country + currency; check the payment options tool. Currency can't be changed later.
- Objective "Awareness and consideration" renamed "YouTube reach, views and engagements". "Views" metric renamed "TrueView views" (Oct 2025).

## YouTube
- Formats: skippable in-stream (skip after 5 s), in-feed, non-skippable in-stream, bumper (≤6 s), Shorts, Masthead (reservation).
- Compatible campaigns: Video view campaigns, Video reach campaigns (efficient reach / non-skippable reach / target frequency), Demand Gen, Performance Max, App, Reservations.
- YouTube Studio Promote:
  - Desktop: 3-dot menu of a video, Promote button on the watch page, or Content → Promotions. Android app: 3-dot menu.
  - Goals: audience growth (subscribers), video views, website visits.
  - The video must be public or unlisted and at least 10 s long. Targeting: country, language, age, gender, interests.
  - You set a budget and an end date. A Google Ads account is created behind the scenes.

## X (Twitter) Ads
- ads.x.com → pick country + time zone → Ads Manager → "Create campaign" (top right). A credit/debit card is needed to launch. No minimum spend.
- Objectives (help page): Reach (pay per 1,000 impressions), Video views (CPM/CPV), Pre-roll views (CPV), App installs (app clicks), Engagement, Website traffic (CPM or link clicks).
  - The API also has Followers, App re-engagements, Website conversions; Lead Gen forms exist.
- Structure: Campaign (budget, dates, optional campaign budget optimization) → Ad groups (audience, bid, budget, dates, creatives).
- Targeting:
  - Demographics: location, language, age, gender, device.
  - Audience features: keywords, follower look-alikes, interests, conversation topics, movies & TV, events.
  - Custom audiences.

## LinkedIn
- Campaign Manager. Renamed from Oct 2025: Campaign group → Campaign; Campaign → Ad set; Ad stays Ad.
  - The objective is picked at campaign level; ad sets hold audience, format, bid, budget, schedule.
- Minimums: $10/day; $100 lifetime for a new campaign. Audience at least 300 members; recommended 50K–300K+.
- Accelerate (AI) vs Classic campaigns. Optional LinkedIn Audience Network.
- Objectives: Brand awareness, Engagement, Video views, Website visits, Lead generation, Website conversions, Job applicants, Talent leads.
- Lead Gen Forms need a privacy policy URL. Insight Tag + Conversions API for tracking.

## Egypt
- Advertising services are subject to 14% VAT (Law 3/2022; PwC tax summary).
  - TikTok's help page: 14% VAT unless a valid TRN + UIN is added. Google: same per payment guides.
  - Wording for the course: "طبيعي تلاقي 14% ضريبة على الفاتورة لو مضفتش بيانات تسجيلك الضريبي".
- Cards: you need a card that allows international online payments, within the bank's foreign-currency limit. Some banks' EGP debit/prepaid cards don't work abroad.

## CTRL facts for the sponsor breaks (from ctrlsolutions-eg.com feed, verified by Islam)
- Stats:
  - 10.9M+ EGP sales from our Meta ads
  - 3.0X back for every EGP 1 of ad spend
  - 5,600+ orders from Meta ads
  - 101K+ messaging conversations
  - 64.3M+ Facebook views on the pages we run in 2026
  - 626K+ new followers on those pages in 2026
- Case study, a perfume store's page, 28 days organic: 25.4K new followers (+770%), 4.1M views (93% organic), 320K page visits, 16K+ conversations, 830K best day.
  - Keep brand names away from numbers.
- Portfolio in the app: 54 works (17 websites, 10 apps, 14 systems, 4 own products, 9 studio).
  - iPhone app live: https://apps.apple.com/app/id6850758513
- Founder: Islam Mohamed Abdelaziz. Quote: «إحنا مش بنعمل إعلانات. إحنا بنبني أنظمة بتجيب فلوس.»
- Proof screenshots on the main site: /assets/proof/*.w.webp (laptops, perfume, messages, pages).
