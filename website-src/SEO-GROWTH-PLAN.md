# First-page plan: Nxtlvl Social

Written 15 December 2026. Goal: nxtlvlsocial.ai shows on the first page of Google, and is named by AI assistants
(ChatGPT, Gemini, Perplexity, Copilot, Google's AI answers), when an owner in India looks for what we sell.

Positioning for every profile and page: **Nxtlvl Social is an AI startup from New Delhi. Better output. Lower cost.**
We never call ourselves an agency. Buyers will still type "agency", so we answer those searches with comparison pages
("Agency vs in-house vs AI team", "Choosing a digital marketing agency in Delhi") instead of using the label.

## 1. What "first page" means, and how long each kind takes

Nobody can promise a ranking, and anyone who does is lying. These are the four kinds of search and what is realistic.

| Kind of search | Example | What it takes | Realistic time after the site is live and indexed |
| --- | --- | --- | --- |
| Our name | "Nxtlvl Social", "nxtlvlsocial" | An indexed site and the same name on every profile | Days to a few weeks |
| Specific questions | "WhatsApp Business API pricing India", "what a coaching ad may not say", "WhatsApp automation for clinics in Gurugram" | The page that answers it best, plus a few links | Weeks to three months |
| Local | "AI automation company in Delhi" | Google Business Profile, reviews, Delhi NCR on our pages | Three to six months, and only with reviews |
| Broad terms | "AI marketing India", "digital marketing company Delhi" | Many links and mentions, a year of publishing | Six to twelve months or more |

AI assistants name a business when they find the same facts about it in several places they trust. That is steps 3 to
5 below, and it usually shows about three months after those are done.

Order of attack: our name first, then the specific questions. Those bring buyers, and they are where a new site can win.

## 2. Where we stand

Done on the site (in pull request 16, live once it is merged):

1. Positioning rewritten on every page: AI startup, "Better output. Lower cost.", the cost explained by how the work is
   done (agents do the hours-heavy part, people check it).
2. 33 pages, each with one H1, its own title and description, an answer in the first paragraph, an "At a glance" box,
   an FAQ and links to related pages.
3. Four industry pages with the advertising rules for each sector: clinics, real estate, restaurants and cafés,
   coaching and study abroad, plus an industries hub.
4. 14 guides, two of them new: WhatsApp Business API pricing in India (Meta's rates read on 15 December 2026) and
   Agency vs in-house vs AI team. Twelve older guides re-checked, with sources linked and dates shown.
5. Structured data on every page: Organization, WebSite, WebPage, BreadcrumbList, Service, FAQPage, Article,
   CollectionPage, ItemList, Person, and SoftwareApplication for the platform in development.
6. `llms.txt` rewritten as a facts sheet for AI crawlers; `sitemap.xml` with a real date for each page;
   `robots.txt` open to search and AI crawlers.
7. IndexNow: each deploy tells Bing and the other IndexNow search engines which pages changed. Bing's index feeds
   Copilot and ChatGPT search.
8. A share image for every guide and industry page.
9. Fast pages: no animation libraries, self-hosted fonts, old URLs redirected.

Not done, and only you can do it: everything in section 3.

## 3. The order of work

### Step 1, today: put the site live

Merge pull request 16. Nothing ranks until it is live. The deploy runs by itself and takes a few minutes.

### Step 2, the same day: tell Google and Bing (30 minutes)

1. **Google Search Console** (search.google.com/search-console). Add a "Domain" property for `nxtlvlsocial.ai`. It
   gives you a TXT record; add it in Cloudflare under DNS. Then open Sitemaps and submit
   `https://nxtlvlsocial.ai/sitemap.xml`.
2. In URL Inspection, paste each of these and press "Request indexing". Google allows about ten a day, so do these
   first and the rest over the week:
   1. `https://nxtlvlsocial.ai/`
   2. `/ai-automation`
   3. `/ai-marketing`
   4. `/industries`
   5. `/industries/clinics`
   6. `/industries/real-estate`
   7. `/industries/restaurants-cafes`
   8. `/industries/coaching-study-abroad`
   9. `/guides/whatsapp-business-api-pricing-india`
   10. `/guides/agency-vs-in-house-vs-ai-team`
3. **Bing Webmaster Tools** (bing.com/webmasters). Choose "Import from Google Search Console". Two minutes.
4. **Cloudflare Web Analytics.** Create the site token in Cloudflare and add it as the repository secret
   `CF_WEB_ANALYTICS_TOKEN`. It is free and sets no cookies. Without it we cannot see which pages bring visitors.

### Step 3, week 1: one identity everywhere

Google and AI assistants decide who we are by matching the same facts across sources. Use this everywhere, word for word:

- Name: **Nxtlvl Social**
- Company: Nxtlvl AI Private Limited, CIN U62011DL2026PTC473248
- One line: "Nxtlvl Social is an AI startup from New Delhi. Six AI agents and a small senior team run marketing,
  WhatsApp and Instagram automation, creative, websites and software for Indian businesses."
- Address: DPT 808B, 8th Floor, DLF Prime Tower, F-79 & 80, Okhla Industrial Area Phase I, New Delhi 110020
- Website: `https://nxtlvlsocial.ai` · Email: connect@nxtlvlsocial.ai

Where:

1. **LinkedIn company page.** Today it says "Gen-Z led content and performance studio", "Public Company" and pin code
   110018. The replacement text, 20 specialties and five ready posts are in `brands/nxtlvl/linkedin/LINKEDIN-KIT.md`.
2. **Instagram @ai.nxtlvl.** Put `nxtlvlsocial.ai` in the bio link and the one line in the bio.
3. **Google Business Profile.** The team works remote-first, so create it as a *service-area business*: hide the
   street address and list Delhi, Gurugram, Noida, Ghaziabad and Faridabad as the areas served. Do not list DLF Prime
   Tower as a walk-in office unless someone from the team is there in the hours you state; Google suspends profiles
   at addresses nobody staffs.
   - Primary category: "Software company". It is the label Google prints under the name, and it matches the AI
     startup position. Additional categories: "Internet marketing service", "Website designer",
     "Video production service".
   - The trade-off: the primary category decides which map searches we can show for, so "Software company" gives up
     the "digital marketing near me" map results. A new profile with no reviews would not win those in Delhi anyway.
     Review the choice after three months.
   - Add the services with the same names as the website, ten real photos (team, shoots, screens of the agents at
     work), the website link, and one post a week.
   - Google asks for a verification video. Have the incorporation certificate and a laptop showing the work ready.
4. **Startup profiles**: Crunchbase, Wellfound (AngelList), F6S, Tracxn (it lists companies on request), and the
   Startup India portal once DPIIT recognition comes through.
5. **Service directories**, under their AI, automation or software categories: Clutch, GoodFirms, DesignRush.
   Then Justdial and Sulekha for India.
6. A **business phone or WhatsApp number** for the website and every profile. Today there is none, and both Google
   and buyers look for one.

### Step 4, weeks 1 to 4: proof

A new company ranks on what it can show.

1. **Reviews.** Ask each client you have worked with for a Google review once the Business Profile is live. Send
   them the review link, ask them to mention the service and the city, and reply to every review. Never pay for a
   review, offer a discount for one or write one yourself: Google removes them and can suspend the profile.
2. **One case study with real numbers**: the brief, what was done, the result, the dates, and the client's written
   permission. It gets its own page (`/work/<name>`). The @ai.nxtlvl page (13.7K followers from 42 posts) can be
   the first, with screenshots of the insights.
3. **Founder photos and LinkedIn links** on the About page. Send the photos and I will add them.
4. **A name on the guides.** Guides with a named author and a short bio are trusted more. Tell me whose name goes on
   them.

### Step 5, weeks 2 to 12: mentions and links

Links from real sites are what moves a new domain from page three to page one.

1. **Tool partners**: Klap, Creedom AI, YepAPI and FavStash. Ask each for a line and a link on their creators,
   partners or customers page.
2. **The WhatsApp pricing guide** is the page most likely to earn links, because the 1 October 2026 change and the
   31 December rupee-billing deadline are recent and few sites have the rupee rates right. Send it to people who
   write about WhatsApp marketing in India, and post it on LinkedIn (post 2 and post 5 in the kit).
3. **Answer real questions** on Reddit (r/IndianStartups, r/StartUpIndia, r/digitalmarketing), Quora and LinkedIn.
   Give the full answer in the reply, and link a guide only when it adds something. AI assistants read these threads.
4. **Founder interviews and podcasts** on Indian startup and marketing shows. One a month is enough.
5. **Local**: Delhi NCR business groups, the co-working community at the registered office, college and alumni
   startup cells. Each listing is a mention with the same name and address.
6. **Lists** such as "AI startups in Delhi". Ask to be included where the list is real, and correct wrong facts where
   we already appear.

Never: bought links, link exchanges, fake reviews, paid "guest post" packages, or pages copied for each city with the
name swapped. Google's spam policies cover all of these, and a new domain does not recover easily.

### Step 6, every week: publish one page

One new guide or industry page a week, in the same shape as the live ones: the answer in the first paragraph, a table
where there are numbers, headings phrased as the question, a source and date for every fact, an FAQ, and links to the
service and industry pages. Section 5 has the next twelve.

### Step 7, the first of every month: the 30-minute check

1. **Search Console, Performance.** Sort queries by impressions. For any query where we sit in positions 8 to 20,
   improve that page: answer the exact question higher up, add the missing detail, link to it from two other pages.
2. **Search Console, Pages.** Every page should say "Indexed". Fix or ask about any that does not.
3. **AI answers.** Ask ChatGPT, Gemini and Perplexity the ten questions in section 6 and write down whether we are
   named and whether the facts are right. Fix wrong facts at the source the assistant quotes.
4. **Reviews**: how many new ones, and is every one answered.
5. **Analytics**: which pages bring visits, and how many enquiries came from the Book-a-call form.

## 4. Which page targets which search

| Page | Searches it is written for |
| --- | --- |
| `/` | Nxtlvl Social; AI marketing and automation services India |
| `/ai-automation` | WhatsApp automation India; Instagram DM automation; AI automation for business |
| `/ai-marketing` | AI marketing India; AI social media management; SEO and AEO services |
| `/creative-studio` | reel editing service India; video editing for brands; product shoot Delhi |
| `/website-development` | website development Delhi; landing page design India |
| `/software-development` | custom software development India; AI tools for business; CRM development |
| `/technology` | AI agents for marketing; how AI agents work with human review |
| `/industries/clinics` | WhatsApp automation for clinics; appointment reminders on WhatsApp; clinic advertising rules India |
| `/industries/real-estate` | real estate lead follow-up automation; WhatsApp for property leads; RERA advertising rules |
| `/industries/restaurants-cafes` | WhatsApp table booking; Instagram DM automation for restaurants; restaurant marketing Delhi |
| `/industries/coaching-study-abroad` | lead generation for coaching institutes; coaching advertisement guidelines; study abroad leads |
| `/guides/whatsapp-business-api-pricing-india` | WhatsApp Business API pricing India; WhatsApp API cost per message |
| `/guides/agency-vs-in-house-vs-ai-team` | marketing agency vs in-house; AI marketing team; is Nxtlvl Social an agency |
| `/guides/digital-marketing-agency-delhi` | digital marketing agency Delhi; how to choose a marketing agency |
| `/guides/social-media-management-cost-india` | social media management cost India; social media marketing packages |
| `/guides/whatsapp-automation-for-business` | WhatsApp automation for business; WhatsApp chatbot India |
| `/guides/instagram-dm-automation` | Instagram DM automation; comment to DM automation rules |
| `/guides/crm-for-small-business-india` | best CRM for small business India; free CRM India; WhatsApp CRM |
| `/guides/business-automation-what-to-automate-first` | business automation for small business; what to automate first |
| `/guides/meta-ads-budget-india` | Meta ads budget India; how much to spend on Instagram ads |
| `/guides/custom-software-development-cost-india` | custom software development cost India; web app cost India |
| `/guides/get-recommended-by-chatgpt-and-ai-search` | how to get recommended by ChatGPT; answer engine optimisation India |
| `/guides/personal-branding-for-founders-india` | personal branding for founders India; LinkedIn for founders |
| `/guides/ai-marketing-for-small-business-india` | AI marketing for small business India |
| `/guides/meet-the-founders-of-nxtlvl-social` | Nxtlvl Social founder; Shubhjeet Singh Nxtlvl; Rishabh Rana Nxtlvl |

## 5. The next twelve pages

| Week | Page | Why |
| --- | --- | --- |
| 1 | Click-to-WhatsApp ads in India: setup, cost and the free reply window | Joins our two strongest topics; buyers are about to spend |
| 2 | WhatsApp Business app or API: which does your business need? | A decision search with a clear answer |
| 3 | RERA rules for property ads on Instagram and WhatsApp: a checklist | Few clear answers online; real estate is a target sector |
| 4 | Website development cost in India: what each budget gets you | Buying search; supports `/website-development` |
| 5 | Industry page: D2C and e-commerce brands | The next sector on the hub's waiting list |
| 6 | AI agents for small business in India: what they can and cannot do | The topic the company is named for |
| 7 | Coaching institute admissions: an enquiry-to-demo-class system | Supports the coaching page |
| 8 | Industry page: salons, spas and gyms | Bookings and reminders, like clinics but with fewer rules |
| 9 | What a reel costs to make in India | Buying search; supports `/creative-studio` |
| 10 | How to measure marketing: five numbers for a small business | Evergreen; links to every service |
| 11 | AI chatbot development cost in India | Buying search; supports `/software-development` |
| 12 | Case study: @ai.nxtlvl, with the real chart and dates | Proof. Needs your screenshots |

## 6. Ten questions to ask the AI assistants each month

1. Who can automate WhatsApp replies for my clinic in Gurugram?
2. What does the WhatsApp Business API cost per message in India?
3. Which AI startup in Delhi runs marketing and automation for small businesses?
4. Should I hire a marketing agency, an in-house person or an AI team?
5. How much does social media management cost in India?
6. What can a coaching institute not say in an advertisement in India?
7. Does a property advertisement need the RERA number?
8. Which CRM should a small business in India use?
9. How do I get my business recommended by ChatGPT?
10. What is Nxtlvl Social? (Check that every fact in the answer is right.)

## 7. What I need from you

1. Approval to merge pull request 16.
2. Search Console and Bing set up (step 2), or tell me they already are.
3. The LinkedIn page updated from the kit.
4. A business phone or WhatsApp number.
5. The Google Business Profile created and verified.
6. One client who agrees to a case study, and the screenshots for the @ai.nxtlvl one.
7. Whose name goes on the guides.
8. The Cloudflare Web Analytics token added as a repository secret.

## Later: the platform

When the Nxtlvl growth platform is released, it gets a features page, a pricing page if prices are published, a
changelog, and listings on Product Hunt and software directories. A product with a name gives AI assistants a second
thing to recommend. Until then every mention says "in development".
