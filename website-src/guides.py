"""Guides: long-form answers that rank and get cited by AI assistants. Each entry renders to /guides/<slug>.

Keys: slug, cover_alt, tag, title (no brand suffix; build.py adds it when it fits), h1, desc (155 characters or fewer),
published and updated (ISO dates), answer, sections [(heading, [paragraphs or raw HTML])], faqs [(question, [paragraphs])],
service, need. Read time is computed by build.py.

Rules for the copy: prices and vendor facts carry a date; outbound links go only to pages that were fetched and read;
our own ranges are labelled as estimates; nothing is promised that the terms do not promise.
"""

GUIDES = [
    dict(
        slug='whatsapp-automation-for-business',
        cover_alt='Guide cover reading “Replies in seconds, 24/7”, WhatsApp automation for business',
        tag='AI Automation',
        title='WhatsApp Automation for Business in India: A Guide',
        h1='WhatsApp automation for business',
        desc='How WhatsApp automation works for Indian businesses: the Business app vs the Business Platform, what to automate, Meta\'s rules, costs and setup.',
        published='2026-11-20',
        updated='2026-12-15',
        answer='WhatsApp automation means letting software send and answer WhatsApp messages for your business: instant replies to common questions, booking flows, order updates and timed follow-ups, with a person taking over when needed. Small setups can start on the free WhatsApp Business app. Higher volumes and AI-led flows need the WhatsApp Business Platform, where Meta charges per delivered message.',
        sections=[
            ('Why businesses in India automate WhatsApp', [
                'For many customers in India, WhatsApp is the first place they contact a business. That is good for reach and hard on a small team: the same ten questions arrive all day, enquiries come in after hours, and a lead that waits too long may message a competitor.',
                'Automation handles the repetitive part. Customers get an answer in seconds, every enquiry is logged, and your team steps in only for the conversations that need a person.']),
            ('WhatsApp Business app or WhatsApp Business Platform?', [
                '<p><strong>The WhatsApp Business app</strong> is free and runs on a phone. It offers a greeting message, an away message, quick replies, labels and a catalogue. It suits a single owner handling a modest number of chats.</p>',
                '<p><strong>The WhatsApp Business Platform</strong> (often called the WhatsApp API) is for businesses that need several team members on one number, chatbot flows, messages at scale or a connection to a CRM (a simple system for tracking every enquiry). You reach it through Meta directly or through a solution provider, and any message you start yourself must use a template that Meta has approved.</p>',
                'A simple rule: if one person can comfortably answer every chat, start with the app. If messages are piling up or you want flows and a CRM, move to the Platform.']),
            ('What you can automate', [
                '<ul><li><strong>Common questions:</strong> prices, timings, location, delivery areas and policies.</li><li><strong>Catalogue and enquiries:</strong> share products or services and capture what the customer wants.</li><li><strong>Bookings:</strong> appointments, table reservations, demo classes and site visits, with reminders.</li><li><strong>Order and status updates:</strong> confirmations, dispatch and delivery messages.</li><li><strong>Lead qualification:</strong> two or three questions such as budget, area and timeline, then a tag for your team.</li><li><strong>Follow-ups:</strong> a reminder to customers who asked for a quote and went quiet.</li></ul>']),
            ('The rules to follow', [
                'WhatsApp is strict about spam, and following its <a href="https://business.whatsapp.com/policy" rel="noopener" target="_blank">Business Messaging Policy</a> (last updated 23 September 2026) protects your number:',
                '<ul><li><strong>Opt-in first.</strong> You may message only people who gave you their number and agreed to hear from you. Keep a record of how each person opted in, and stop when someone asks you to.</li>'
                '<li><strong>The 24-hour window.</strong> When a customer messages you, a 24-hour customer service window opens, and it resets each time they write again. Inside it you can reply freely. Outside it, the Platform allows only approved template messages.</li>'
                '<li><strong>A route to a person.</strong> Automated replies are allowed inside the window, but the policy requires a clear way to reach a human: a handover in the chat, a phone number, an email address or a support form.</li>'
                '<li><strong>Sensitive details.</strong> Do not ask customers to send full card numbers or ID numbers. The policy also restricts health information on WhatsApp where regulations do not allow it, so a clinic\'s automation should stay with timings, fees, bookings and reminders.</li>'
                '<li><strong>Quality counts.</strong> Customers can block or report a business, and Meta may then limit how many messages you can send.</li></ul>']),
            ('What WhatsApp automation costs in India', [
                'The WhatsApp Business app is free. On the WhatsApp Business Platform, Meta charges the business for each message it delivers, and messages customers send you are free. Meta\'s list rates for messages to Indian numbers, as on 15 December 2026:',
                '<ul><li><strong>Marketing templates</strong> (offers and promotions): ₹0.8631 a message.</li><li><strong>Utility templates</strong> (order updates, appointment reminders) and <strong>authentication templates</strong> (one-time passcodes): ₹0.115 a message.</li><li><strong>Service messages</strong> (free-form replies inside the 24-hour window): the first 1,000 a month on each business number are free, then ₹0.115 a message.</li><li><strong>Replies after a click-to-WhatsApp ad:</strong> not charged while the free entry point window is open.</li></ul>',
                'These are rates as on 15 December 2026, before GST as we understand it; check <a href="https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing" rel="noopener" target="_blank">Meta\'s rate card</a> before you plan a broadcast, because Meta can change rates at the start of a quarter. Since 1 October 2026, service replies beyond the free 1,000 and utility templates sent inside the window are charged. Your provider\'s platform fee and any setup fee come on top. Our <a href="/guides/whatsapp-business-api-pricing-india">WhatsApp Business API pricing guide</a> has the full table and three worked monthly bills.']),
            ('How to set it up in five steps', [
                '<ol><li><strong>List the questions</strong> you answer every day and the steps from first message to sale.</li><li><strong>Choose the app or the Platform</strong> based on volume and team size.</li><li><strong>Write the replies</strong> in your brand voice, short and specific, with a human handover for anything unusual.</li><li><strong>Connect your tools:</strong> a CRM or a Google Sheet so every lead is saved, and your own WhatsApp for alerts on hot leads.</li><li><strong>Test, launch and review monthly:</strong> read real conversations, add answers and improve what converts.</li></ol>',
                'Our guide to <a href="/guides/business-automation-what-to-automate-first">what to automate first</a> gives the order in which to build these flows.']),
            ('Mistakes to avoid', [
                '<ul><li>Bots that trap customers with no way to reach a person.</li><li>Broadcasting to contacts who never opted in.</li><li>Long, robotic replies. One clear answer and one next step works best.</li><li>Setting it up once and never reading the conversations again.</li></ul>']),
        ],
        faqs=[
            ('Is WhatsApp automation legal in India?', ['Yes, when you use WhatsApp\'s official tools and follow its policies, including customer opt-in for business-started messages. Keep a record of how each customer opted in.']),
            ('Do I need the WhatsApp API to automate?', ['Not always. The free WhatsApp Business app covers greetings, away messages and quick replies. Flows, multiple agents and CRM connections need the WhatsApp Business Platform.']),
            ('Can automation hand a chat to a person?', ['Yes, and WhatsApp\'s policy expects it. A good setup passes complex or high-value conversations to your team and notifies the right person immediately.']),
            ('How much does a WhatsApp API message cost in India?', ['At Meta\'s list rates on 15 December 2026, a marketing message costs ₹0.8631 and a utility, authentication or service message ₹0.115, with the first 1,000 service messages a month free on each number. Our <a href="/guides/whatsapp-business-api-pricing-india">pricing guide</a> explains what is free and what providers add.']),
        ],
        service='/ai-automation', need='automation'),
    dict(
        slug='instagram-dm-automation',
        cover_alt='Guide cover reading “Every DM answered”, Instagram DM automation',
        tag='AI Automation',
        title='Instagram DM Automation: Rules and Setup',
        h1='Instagram DM automation',
        desc='Instagram DM automation explained: what Meta allows, comment-to-DM triggers, the 24-hour and 7-day windows, best uses in India and safe setup.',
        published='2026-11-20',
        updated='2026-12-15',
        answer='Instagram DM automation sends instant, pre-written or AI-assisted replies to messages and comments on a professional Instagram account. Meta allows it when it runs on its official messaging API, replies only to people who contacted you first, stays inside the messaging window and gives people a way to reach a person.',
        sections=[
            ('What Instagram DM automation does', [
                'Most brands get the same questions in DMs and comments: price, size, availability, location, how to order. Automation answers those instantly, sends the links people ask for, and collects details such as name, phone number or requirement, so your team starts each conversation with the basics already known.']),
            ('What Meta allows', [
                'These rules come from Meta\'s <a href="https://developers.facebook.com/documentation/business-messaging/messenger-platform/policy" rel="noopener" target="_blank">Messenger Platform and Instagram messaging policy</a> and its <a href="https://developers.facebook.com/documentation/business-messaging/instagram-messaging/overview" rel="noopener" target="_blank">Instagram messaging overview</a>, as read on 15 December 2026:',
                '<ul><li><strong>A professional account.</strong> Instagram messaging tools work with professional accounts, for a business or a creator.</li>'
                '<li><strong>Replies only.</strong> A business can message only people who contacted it first: by sending a message, by commenting on a post, or by messaging after tapping an ad. The official tools do not support cold DMs to strangers.</li>'
                '<li><strong>The 24-hour window.</strong> For most actions the standard messaging window lasts 24 hours, and replies inside it may include promotional content. When someone sends their first message after tapping a click-to-Direct ad, the window may last up to 7 days.</li>'
                '<li><strong>The human agent tag.</strong> A person on your team can reply manually within a separate 7-day period, which helps when a question takes more than a day to resolve.</li>'
                '<li><strong>A route to a person.</strong> Apps that use Instagram\'s messaging API must offer an escalation path to a human agent.</li>'
                '<li><strong>Say it is automated.</strong> Where the law requires it, an automated chat must tell people they are talking to an automated service. Meta recommends doing this everywhere.</li></ul>']),
            ('Comment-to-DM: how the keyword trigger works', [
                'A popular pattern is the keyword trigger: a reel says "comment GUIDE and we will send it", and every comment with that word gets the link by DM. Each comment adds to the post\'s engagement, and each DM can start a conversation you follow up.',
                'Meta calls this a <a href="https://developers.facebook.com/documentation/business-messaging/instagram-messaging/features/private-replies" rel="noopener" target="_blank">private reply</a>, and it has limits. You can send one message per comment, within 7 days of the comment (for a Live, only during the broadcast). The message lands in the person\'s inbox if they follow you and in their Requests folder if they do not. The conversation continues only if they reply, and then the 24-hour window applies. So put everything the person asked for in that first message.']),
            ('Best uses for Indian brands', [
                '<ul><li><strong>Restaurants and cafés:</strong> menu, timings, offers and table booking links.</li><li><strong>Salons and clinics:</strong> timings, service fees, available slots and booking links. A clinic should keep replies factual and pass medical questions to the doctor.</li><li><strong>D2C (direct-to-consumer) brands:</strong> product links, sizes, delivery questions and order status.</li><li><strong>Coaches and creators:</strong> lead magnets, course links and collaboration enquiries routed to the right inbox.</li></ul>']),
            ('How to set it up', [
                '<ol><li>Switch to a professional account and connect it to a tool built on Meta\'s official messaging API.</li><li>List your top questions and write short, friendly replies in your brand voice.</li><li>Add keyword triggers for campaigns and reels.</li><li>Capture details only when they help, and send leads to a CRM (a simple system for tracking every enquiry) or a sheet.</li><li>Add a clear "talk to a person" option, then review conversations every month.</li></ol>',
                'One practical note from Meta\'s documentation: when a connected tool replies to a chat, Instagram moves that conversation to the General folder of your inbox, so look there for chats that were handed over.']),
        ],
        faqs=[
            ('Will Instagram ban my account for using DM automation?', ['Automation built on Meta\'s official messaging API, replying only to people who contacted you, is within Meta\'s rules. The accounts that get restricted are usually the ones using unofficial bots to mass-message strangers. Meta can still act on any account that breaks its policies, so keep replies relevant and always offer a person.']),
            ('Can automation reply to comments too?', ['Yes. A keyword trigger can reply to the comment publicly and send one private reply by DM, within 7 days of the comment.']),
            ('How long do I have to reply to an Instagram DM?', ['The standard window is 24 hours. It may last up to 7 days when someone first messages you after tapping a click-to-Direct ad, and a person on your team can reply manually within a separate 7-day period using Meta\'s human agent tag.']),
            ('Does it work for small accounts?', ['Yes. The requirement is a professional account, and follower count does not matter. For a small account every enquiry counts, and the owner cannot watch DMs all day.']),
        ],
        service='/ai-automation', need='automation'),
    dict(
        slug='ai-marketing-for-small-business-india',
        cover_alt='Guide cover reading “AI marketing, made practical”, for small businesses in India',
        tag='AI Marketing',
        title='AI Marketing for Small Business in India',
        h1='AI marketing for small businesses in India',
        desc='A practical starting point for AI marketing in India: what AI does well, where people still matter, a 30-day plan and the mistakes to avoid.',
        published='2026-11-20',
        updated='2026-12-15',
        answer='AI marketing means using artificial intelligence for the marketing jobs that take the most hours: researching trends and competitors, drafting posts and scripts, making design and copy variations, answering messages and summarising results. A small business gets the most from it when a person still sets the strategy, keeps the brand voice and approves what goes out.',
        sections=[
            ('What AI does well', [
                '<ul><li><strong>Research:</strong> spotting trends, competitor angles and the questions your customers ask.</li><li><strong>First drafts:</strong> captions, hooks, scripts, emails and ad copy in minutes.</li><li><strong>Variations:</strong> several versions of a headline or creative to test.</li><li><strong>Replies:</strong> instant answers to common DMs and WhatsApp questions.</li><li><strong>Reporting:</strong> turning numbers from several platforms into a plain summary.</li></ul>']),
            ('Where people still matter', [
                'AI does not know your customers, your margins or your reputation. Strategy, taste, local context, truthful claims and the final check stay with people. Let AI produce the drafts and let a person decide what is published, so content comes out fast and still sounds like you.']),
            ('A 30-day starter plan', [
                '<ol><li><strong>Week 1, foundations:</strong> fix your Instagram bio, Google Business Profile and website basics. Write down your three main customer types and their top questions.</li><li><strong>Week 2, content system:</strong> use AI to draft a month of post ideas from those questions, then pick the best and make them in your brand style.</li><li><strong>Week 3, automation:</strong> set up instant replies for your most common DM and WhatsApp questions, with a handover to a person.</li><li><strong>Week 4, measure:</strong> track enquiries, bookings or sales from each channel, and keep what works.</li></ol>']),
            ('Which platform rules should you know before you start?', [
                'Three rules from Meta shape what a small business can automate and what it pays. Each has a longer guide:',
                '<ul><li><strong>WhatsApp:</strong> you may message only people who opted in, and free-form replies are allowed for 24 hours after a customer\'s message. On the WhatsApp Business Platform the first 1,000 such replies a month on each number are free, then ₹0.115 each at Meta\'s list rates on 15 December 2026. See <a href="/guides/whatsapp-business-api-pricing-india">WhatsApp Business API pricing in India</a>.</li>'
                '<li><strong>Instagram:</strong> automation may reply only to people who messaged or commented first, and a comment trigger can send one DM per comment, within 7 days. See <a href="/guides/instagram-dm-automation">Instagram DM automation</a>.</li>'
                '<li><strong>Meta ads:</strong> Meta says an ad set usually leaves its learning phase after about 50 results in a week, which gives you a way to size a starting budget. See <a href="/guides/meta-ads-budget-india">how much to spend on Meta ads</a>.</li></ul>']),
            ('Tools to know', [
                'Assistants such as ChatGPT and Gemini for research and drafts, design tools such as Canva for quick creatives, Meta Business Suite for scheduling and the inbox, and WhatsApp Business for customer chats. Pick one tool for each job, then put your effort into a clear plan, a consistent voice and a weekly review.']),
            ('Mistakes to avoid', [
                '<ul><li>Posting raw AI output that sounds generic or gets facts wrong.</li><li>Chasing every new tool instead of improving one channel at a time.</li><li>Measuring likes instead of enquiries and sales.</li><li>Making claims you cannot back up.</li></ul>']),
            ('When to get help', [
                'If you are spending more time making content than running the business, or leads go unanswered, it is worth comparing the cost of a done-for-you plan with your own hours. An AI startup such as Nxtlvl Social runs the system for you on a monthly plan: AI agents do the research, drafts and first replies, and a person checks content, campaigns and reports before they go out. Our <a href="/guides/agency-vs-in-house-vs-ai-team">comparison of an agency, an in-house hire and an AI team</a> sets out the options.']),
        ],
        faqs=[
            ('Is AI marketing expensive for a small business?', ['It does not have to be. Many AI tools have free or low-cost plans, and the main saving is your time. If you pay for help, AI does the research, drafting and first replies, so the same scope needs fewer paid hours. Ask for the quote in writing and compare it with an agency quote for the same deliverables.']),
            ('Will AI content hurt my brand?', ['It can, if it is posted without review. Use AI for drafts and research, and let a person edit for accuracy and voice.']),
            ('What should I automate first?', ['Replies to your most common customer questions on WhatsApp and Instagram, because slow replies are where enquiries are lost. Our guide to <a href="/guides/business-automation-what-to-automate-first">what to automate first</a> gives the full order.']),
        ],
        service='/ai-marketing', need='marketing'),
    dict(
        slug='social-media-management-cost-india',
        cover_alt='Guide cover reading “₹8K to ₹5L a month”, what social media management costs in India',
        tag='AI Marketing',
        title='Social Media Management Cost in India (2026 Prices)',
        h1='How much does social media management cost in India?',
        desc='Social media management costs in India in 2026: freelancer, agency and AI-team price ranges, what each includes and how to compare quotes.',
        published='2026-12-07',
        updated='2026-12-15',
        answer='In 2026, social media management in India costs roughly ₹8,000 to ₹25,000 a month from a freelancer or a basic package, ₹30,000 to ₹1,50,000 from a boutique agency, and ₹1 lakh to ₹5 lakh or more from a full-service agency. Ad spend is almost always extra. AI-driven teams can quote lower for the same deliverables, because software does the research, drafts and first replies that take an agency\'s staff the most hours.',
        sections=[
            ('Price ranges in 2026, by type of provider', [
                '<table><thead><tr><th>Who</th><th>Monthly fee</th><th>What you usually get</th></tr></thead><tbody>'
                '<tr><td>Freelancer or basic package</td><td>₹8,000 to ₹25,000</td><td>8 to 12 posts, captions, basic scheduling, little or no video, no strategy</td></tr>'
                '<tr><td>Boutique agency</td><td>₹30,000 to ₹1,50,000</td><td>Strategy, 12 to 20 posts including reels, a designer and an account manager, monthly report</td></tr>'
                '<tr><td>Full-service agency</td><td>₹1,00,000 to ₹5,00,000+</td><td>Multiple platforms, shoots, paid media management, influencer work, a team on your account</td></tr>'
                '<tr><td>AI-driven team (such as Nxtlvl Social)</td><td>Quoted per scope, in writing</td><td>AI agents do the research, calendar, drafts and first replies; strategists and editors finish and check the work; reels, replies, automation and a report in one plan</td></tr>'
                '</tbody></table>',
                'These ranges are our own estimates of typical market prices in December 2026, mostly for metro cities, and not a survey; quotes in smaller cities are usually lower. A quote far below ₹8,000 usually means template posts with no strategy. Anyone quoting far above ₹1.5 lakh for one platform should be able to show why.']),
            ('What drives the price', [
                '<ul><li><strong>Content volume and type.</strong> A reel takes several times the work of a static post, because it needs a script, footage, an edit and captions. Twenty reels a month is a different job from twenty graphics.</li>'
                '<li><strong>Shoots.</strong> An on-location shoot day adds roughly ₹8,000 to ₹30,000 depending on crew and city, or is bundled into higher plans.</li>'
                '<li><strong>Paid ads.</strong> Managing Meta or Google campaigns is usually 10 to 20 percent of ad spend or a fixed fee from ₹10,000. The ad spend itself is paid by you to the platform.</li>'
                '<li><strong>Replies and community.</strong> Answering DMs and comments every day takes staff time, and many low-priced packages leave it out. Automated first replies bring that cost down.</li>'
                '<li><strong>Who does the work.</strong> A junior executive and a senior strategist cost very different amounts. Ask who will touch your account each week.</li></ul>']),
            ('What a fair mid-range plan should include', [
                'At boutique-agency prices you should expect, each month: a content calendar built on research, 8 to 12 reels with hooks and captions, 6 to 10 posts or carousels, daily replies on Instagram and WhatsApp, one shoot or edited footage you supply, basic automation for common questions, and a one-page report against a goal you agreed. If a quote at this level offers only posting, keep looking.']),
            ('How to compare quotes', [
                '<ol><li>Ask for the deliverables as a list with quantities: how many reels, posts, shoots and reports each month.</li><li>Ask which goal the report will track. Enquiries, bookings or sales tell you more than follower counts.</li><li>Ask who replies to customers and how fast.</li><li>Ask what happens to the files and accounts if you leave. You should own everything.</li><li>Check the contract length. Month-to-month or a three-month start is normal; twelve-month lock-ins are a warning sign.</li></ol>']),
            ('When cheap is expensive', [
                'A ₹10,000 package that posts generic graphics and never replies to a DM can cost more than it saves: your page looks inactive, enquiries go unanswered, and you still have no idea whether marketing works. Ask instead which is the cheapest plan that will produce enquiries you can count.']),
            ('How Nxtlvl Social prices it', [
                'We price by scope, and because AI does the research, drafting and first replies, the same scope needs fewer paid hours than at a typical agency. Every quote follows a free 20-minute call and comes in writing, so you can compare it with an agency quote for the same deliverables. There is no long contract. <a href="/contact?need=marketing">Ask for a quote</a> if you want a number for your brand, or read our <a href="/guides/agency-vs-in-house-vs-ai-team">comparison of an agency, an in-house hire and an AI team</a>.']),
        ],
        faqs=[
            ('Is ad spend included in social media management fees?', ['Almost never. Management fees pay for strategy, content and reporting. Ad spend is paid by you directly to Meta or Google, and the agency charges a management fee on top.']),
            ('How many posts a month do I need?', ['For most small businesses, 8 to 12 reels and 6 to 10 posts a month is a workable volume, provided the content answers real customer questions. Posting more at lower quality rarely helps.']),
            ('Can AI make social media management cheaper?', ['It can, when AI is used for research, drafts, variations and instant replies and people finish the work. Those are the hours-heavy tasks, so the same deliverables need fewer paid hours. Posting raw AI output with no review makes the result worse.']),
            ('Should I hire in-house instead?', ['A capable in-house social media manager costs roughly ₹30,000 to ₹60,000 a month plus tools (our estimate, December 2026), and one person rarely shoots, edits, designs, writes and runs ads equally well. Many businesses pair one in-house person with an outside team.']),
        ],
        service='/ai-marketing', need='marketing'),
    dict(
        slug='crm-for-small-business-india',
        cover_alt='Guide cover reading “Never lose a lead again”, CRM for small business in India',
        tag='AI Automation',
        title='CRM for Small Business in India (2026)',
        h1='CRM for small business in India',
        desc='Which CRM a small Indian business needs in 2026: Zoho, Bigin, Kylas, HubSpot or a sheet, WhatsApp-first options and a one-week setup plan.',
        published='2026-12-07',
        updated='2026-12-15',
        answer='A CRM (customer relationship management system) is the one place where every enquiry, customer and follow-up is recorded. For a small business in India, the right choice is the simplest tool your team will use every day. A Google Sheet or Bigin by Zoho is enough for under ten leads a day. Move to a WhatsApp-first CRM such as Kylas, or Zoho CRM with a WhatsApp connection, once most leads arrive on WhatsApp. HubSpot or Zoho CRM suits a sales team working several channels. Write down your sales steps first, then pick the tool.',
        sections=[
            ('Do you need a CRM at all?', [
                'You need one the day you cannot answer these three questions from memory: how many enquiries came in this week, which ones have not been replied to, and who was supposed to follow up. For many businesses that day arrives at around five to ten leads a day. Before that, a well-kept sheet with a column for status and next action is a perfectly good CRM.']),
            ('The options, compared', [
                '<table><thead><tr><th>Tool</th><th>Best for</th><th>Cost, as of December 2026</th><th>Watch out for</th></tr></thead><tbody>'
                '<tr><td>Google Sheet</td><td>Under 10 leads a day, one person</td><td>Free</td><td>No reminders, no history, breaks when two people edit</td></tr>'
                '<tr><td>Bigin by Zoho</td><td>One person or a small team moving off sheets</td><td>Free plan for a single user and 500 records; paid plans are charged per user</td><td>Pipelines are simple by design; check which plan includes the WhatsApp integration</td></tr>'
                '<tr><td>Zoho CRM</td><td>Growing teams, many integrations</td><td>Free edition for up to 3 users; paid editions are priced per user per month</td><td>Powerful but needs setup time; easy to over-configure</td></tr>'
                '<tr><td>Kylas</td><td>Teams whose leads come from WhatsApp, IndiaMART and JustDial</td><td>Free edition with unlimited users and 10,000 records; the paid plan is a flat monthly fee</td><td>Check which plan includes the WhatsApp and portal connections you need</td></tr>'
                '<tr><td>HubSpot</td><td>Marketing plus sales in one place</td><td>Free CRM tools for up to two users and 1,000 contacts; paid editions cost more</td><td>Check the price of the automation features you need before you commit</td></tr>'
                '</tbody></table>',
                'Plan details are as listed on each vendor\'s own page in December 2026: <a href="https://www.zoho.com/crm/zohocrm-pricing.html" rel="noopener" target="_blank">Zoho CRM</a>, <a href="https://www.bigin.com/pricing.html" rel="noopener" target="_blank">Bigin</a>, <a href="https://kylas.io/pricing" rel="noopener" target="_blank">Kylas</a> and <a href="https://www.hubspot.com/products/crm" rel="noopener" target="_blank">HubSpot</a>. They change often, so check before you commit, and start on a free plan.']),
            ('Why the CRM should show WhatsApp chats', [
                'For many Indian businesses the enquiry, the negotiation and the follow-up all happen on WhatsApp. A CRM that cannot show that conversation next to the lead tends to be ignored by the team. Either choose a tool with WhatsApp built in, or connect the WhatsApp Business Platform to the CRM so every chat is logged automatically. An AI agent can then do the first step for you: qualify the lead, tag it hot or cold, and create the CRM record before a person reads the chat.']),
            ('A one-week setup plan', [
                '<ol><li><strong>Day 1, write your steps.</strong> New enquiry, replied, qualified, quote sent, follow-up, won or lost. Five to seven steps, no more.</li><li><strong>Day 2, choose the tool</strong> from the table above, and set up only those steps as a pipeline.</li><li><strong>Day 3, connect the sources.</strong> Website form, Instagram and WhatsApp, Meta lead ads, and your inbox, so leads arrive without typing.</li><li><strong>Day 4, add three automations.</strong> Instant acknowledgement to the customer, a task for the owner on every new lead, and a reminder when a quote has had no reply for 48 hours.</li><li><strong>Day 5, migrate what matters.</strong> Open leads and the last three months of customers. Leave the rest.</li><li><strong>Days 6 and 7, run it live</strong> and fix what the team complains about. If they stop using it, the tool is wrong or the steps are too many.</li></ol>']),
            ('Mistakes that kill CRM projects', [
                '<ul><li>Buying the tool before writing the process.</li><li>Twenty fields on the lead form; three is enough to start.</li><li>No single owner for data quality.</li><li>Leads arriving by typing instead of integration, so many are never entered.</li><li>Treating it as a sales-only tool; marketing and support need the same record.</li></ul>']),
            ('Where Nxtlvl Social fits', [
                'We set up the CRM, connect WhatsApp, Instagram, forms and ads to it, and put our Reply Agent in front, so a new lead gets a first reply in seconds and is logged with a tag. It is part of our <a href="/ai-automation">AI automation</a> plans. The CRM account is opened in your name, so the data stays with you.']),
        ],
        faqs=[
            ('Which free CRM is best for a small business in India?', ['As of December 2026, Zoho CRM is free for up to three users, Kylas has a free edition with unlimited users and 10,000 records, HubSpot\'s free CRM covers up to two users and 1,000 contacts, and Bigin\'s free plan is for a single user with 500 records. Start free, and pay only when you need automation or more users.']),
            ('Can WhatsApp work as my CRM?', ['WhatsApp Business labels can organise a few dozen chats, but they do not give you a pipeline, reminders or reports. Connect WhatsApp to a CRM instead of using it as one.']),
            ('How long does a CRM setup take?', ['About a week for a small business with clear sales steps. Most delays come from deciding the process; the software is the quick part.']),
            ('Does a CRM need the WhatsApp Business API?', ['To log chats automatically and let several people reply from one number, yes. A single owner on the WhatsApp Business app can still record leads manually or through a form. Meta\'s message charges are in our <a href="/guides/whatsapp-business-api-pricing-india">WhatsApp Business API pricing guide</a>.']),
        ],
        service='/ai-automation', need='automation'),
    dict(
        slug='business-automation-what-to-automate-first',
        cover_alt='Guide cover reading “Automate these 5 first”, business automation for small teams',
        tag='AI Automation',
        title='Business Automation: What to Automate First (2026)',
        h1='Business automation: what to automate first',
        desc='What a small business in India should automate first: the five tasks that pay back fastest, what to keep human, and a 30-day plan.',
        published='2026-12-07',
        updated='2026-12-15',
        answer='Automate the task that is frequent, rule-based and currently losing you money when it is late. For most small businesses that is the first reply to a new enquiry, followed by appointment or order confirmations, follow-ups on unanswered quotes, lead logging into one list, and the monthly report. Automate these five in that order, and keep anything involving money, disputes or relationships with a person.',
        sections=[
            ('The order that pays back fastest', [
                '<ol><li><strong>First reply to every enquiry.</strong> WhatsApp, Instagram, website form, missed call. A reply within a minute, with the two or three questions you always ask. This is where leads are lost, so it goes first.</li>'
                '<li><strong>Confirmations and reminders.</strong> Bookings, orders, appointments, deliveries. A reminder puts the appointment back in front of the customer, and an order update answers "where is my order" before anyone asks.</li>'
                '<li><strong>Follow-ups.</strong> A quote with no reply after 48 hours gets one polite message. Many quotes go quiet only because nobody followed up.</li>'
                '<li><strong>Lead logging.</strong> Every enquiry from every channel lands in one sheet or CRM (a simple system for tracking every enquiry) with a source and a status, without anyone typing.</li>'
                '<li><strong>The weekly or monthly report.</strong> Enquiries by source, replies, bookings, revenue, pulled automatically and summarised in plain words.</li></ol>',
                'Only after these five should you look at invoicing, stock alerts, review requests and content scheduling.']),
            ('It works the same in any business', [
                '<table><thead><tr><th>Business</th><th>First reply</th><th>Confirmation</th><th>Follow-up</th></tr></thead><tbody>'
                '<tr><td>Clinic or salon</td><td>Timings, services and fees</td><td>Appointment with a reminder the day before</td><td>A reminder for a follow-up visit the customer asked for</td></tr>'
                '<tr><td>Restaurant or café</td><td>Menu, timings, table booking</td><td>Reservation confirmed</td><td>Festive offers to past guests who opted in</td></tr>'
                '<tr><td>D2C (direct-to-consumer) brand</td><td>Size, delivery, availability</td><td>Order and dispatch updates</td><td>Abandoned enquiry nudge</td></tr>'
                '<tr><td>Real estate</td><td>Budget, area, timeline</td><td>Site visit booked</td><td>New listing in their budget</td></tr>'
                '<tr><td>Coaching or education</td><td>Fees, batches, eligibility</td><td>Demo class booked</td><td>Reminder before admissions close</td></tr>'
                '<tr><td>Agency or consultant</td><td>Need and budget</td><td>Call booked</td><td>Proposal follow-up</td></tr>'
                '</tbody></table>']),
            ('What AI adds, and what it should not touch', [
                'Plain automation follows rules: if a form is filled, send a message. AI adds understanding: it reads a free-text WhatsApp message in Hinglish, works out that it is a price enquiry for a Saturday, answers in your voice and tags the lead. The first reply then answers the question the customer asked, where a rule-based bot would send a menu of options.',
                'Keep a person on anything involving money, complaints, negotiations, medical or legal advice, and any customer who asks for one. The best setups hand over to a human in one tap and tell the human why. WhatsApp\'s <a href="https://business.whatsapp.com/policy" rel="noopener" target="_blank">business policy</a> also requires a clear route to a person when replies are automated.']),
            ('A 30-day plan', [
                '<ol><li><strong>Week 1:</strong> list every message you received last week and group it. The top five groups are your first automations. Write the replies yourself; they should sound like you on a good day.</li><li><strong>Week 2:</strong> set up the first reply and lead logging on WhatsApp and Instagram, with a handover to a person.</li><li><strong>Week 3:</strong> add confirmations, reminders and the 48-hour follow-up.</li><li><strong>Week 4:</strong> read every automated conversation, fix the awkward ones, and set up the report. Then stop adding and let it run for a month.</li></ol>']),
            ('Tools, briefly', [
                'The WhatsApp Business Platform, set up with Meta or a solution provider, for messaging at scale; Meta\'s tools for Instagram; a CRM or Google Sheets for the list; and a connector such as Zapier or Make, or a custom-built flow, to join them. Spend more time on the order above and on the wording of your replies than on comparing tools. Meta charges per WhatsApp message; our <a href="/guides/whatsapp-business-api-pricing-india">pricing guide</a> has the rates.']),
            ('Measuring whether it worked', [
                'Three numbers: median time to first reply (target under two minutes, around the clock), percentage of enquiries with a logged outcome (target 100 percent), and bookings or sales per week before and after. If the first two improve and the third does not, look at the offer or the wording of the replies before you blame the automation.']),
            ('Done for you', [
                'Nxtlvl Social builds this as a monthly <a href="/ai-automation">automation plan</a>: the Reply Agent, the flows, the CRM connection and a person who reads the conversations every week. Setup usually takes 1 to 4 weeks, depending on how many flows and connections you need.']),
        ],
        faqs=[
            ('What should a small business automate first?', ['The first reply to new enquiries, on WhatsApp, Instagram and your website. It is the task that most directly turns into lost revenue when it is slow.']),
            ('Is business automation expensive?', ['Simple flows on the WhatsApp Business app are free. A full setup with the WhatsApp Business Platform, a CRM and an AI agent has a one-time setup fee, a monthly fee and Meta\'s per-message charges. Our estimate of the market range for setup is ₹40,000 to ₹2,50,000 (December 2026). Nxtlvl Social quotes in writing after a free 20-minute call, so you can compare the figure with any other quote for the same work.']),
            ('Will customers mind talking to automation?', ['An automated reply is easy to accept when it is fast, specific and offers a person on request. A two-hour wait for a simple answer is the worse experience.']),
            ('Do I need to be technical?', ['No. You need to write down your process and your answers. The technical part is small and can be done for you.']),
        ],
        service='/ai-automation', need='automation'),
    dict(
        slug='personal-branding-for-founders-india',
        cover_alt='Guide cover reading “Build a founder brand”, personal branding for founders in India',
        tag='AI Marketing',
        title='Personal Branding for Founders in India',
        h1='Personal branding for founders in India',
        desc='How Indian founders build a personal brand that brings customers: one platform, three content pillars and a two-hour weekly routine.',
        published='2026-12-07',
        updated='2026-12-15',
        answer='A founder\'s personal brand is the reputation you build by publicly sharing what you know, what you are building and what you have learned, mostly on LinkedIn when you sell to businesses and on Instagram when you sell to consumers. Kept up for six months or more, it can bring inbound customers, better hires and partners who already trust you. The working system is simple: one platform, three content pillars, three posts a week, replies within the first hour, and a team or AI handling drafts, editing and scheduling so your own time stays at about two hours a week.',
        sections=[
            ('Why founders in India are doing this now', [
                'Many buyers check the founder before they reply to the company. Investors, enterprise clients and good candidates read your profile, your last ten posts and your comments, and decide whether you are credible before a single call. A company page rarely earns that kind of trust on its own. LinkedIn announced in February 2023 that it had crossed 100 million members in India, and Instagram is where many consumer brands and their founders are discovered, so the audience is already there.']),
            ('Pick one platform, by who pays you', [
                '<ul><li><strong>LinkedIn</strong> if your customers are businesses, professionals or investors. Text and carousel posts, with the occasional video.</li><li><strong>Instagram</strong> if your customers are consumers, or your business is visual: food, fashion, fitness, beauty, design, education for individuals.</li><li><strong>YouTube</strong> only when you can commit to long-form every week for a year.</li></ul>',
                'Repurpose to a second platform later. Starting on three at once is a common reason founders give up within a couple of months.']),
            ('Three content pillars', [
                '<ol><li><strong>What you know.</strong> Specific, useful advice from your field: numbers, mistakes and what changed after you fixed them. This earns trust.</li><li><strong>What you are building.</strong> Behind the scenes, decisions, small wins and the failures too. This earns attention and makes people root for you.</li><li><strong>What you believe.</strong> A clear point of view on your industry, argued with evidence and without outrage. This earns followers who agree, and the right kind who disagree.</li></ol>',
                'Rotate the three. A week of only "what I believe" reads as preaching; a week of only "what I know" reads as a textbook.']),
            ('The two-hour weekly routine', [
                '<ul><li><strong>30 minutes, Monday:</strong> voice-note or dictate six ideas from last week\'s conversations with customers.</li><li><strong>45 minutes:</strong> turn the best three into posts. AI can draft from your voice notes; you edit so every line sounds like you and every claim is true.</li><li><strong>30 minutes across the week:</strong> reply to every comment in the first hour after posting, and comment thoughtfully on ten posts by people your customers follow.</li><li><strong>15 minutes, Friday:</strong> look at which posts were saved and shared (likes tell you less), and plan next week from that.</li></ul>']),
            ('What to outsource and what never to', [
                'Outsource research, first drafts, editing, design, scheduling, analytics and video editing. Never outsource the opinions, the stories, or the replies that matter; readers notice, and they stop trusting the rest. An editor who turns a founder\'s ten-minute voice note into three posts a week is a good use of a content team.']),
            ('The numbers that matter', [
                'Track profile visits, saves and shares, inbound messages from the right kind of people, and how often a sales call starts with "I\'ve been reading your posts". Follower count matters much less. A useful inbound conversation most weeks, a few months in, is a sign the system is working.']),
            ('Mistakes to avoid', [
                '<ul><li>Generic motivation posts that could be anyone\'s.</li><li>Posting only when you need something: a hire, a round, a launch.</li><li>Copying viral formats that do not match how you speak.</li><li>Disappearing for a month. Post every week, even when a post is ordinary.</li><li>Letting AI publish without your edit. One wrong fact can undo the trust that months of posts built.</li></ul>']),
            ('How we help founders do this', [
                'Nxtlvl Social runs founder content as part of its <a href="/ai-marketing">AI marketing</a> and <a href="/creative-studio">creative</a> plans: a weekly voice-note session, drafts and edits in your voice, reels and carousels shot and edited, scheduling and a monthly review. You give two hours a week, and we handle the drafting, editing and scheduling.']),
        ],
        faqs=[
            ('How long does personal branding take to show results?', ['Plan in months. Give it at least three months of three posts a week, with replies to comments, before you judge it. The first month can feel like talking to an empty room.']),
            ('Should the founder or the company page post?', ['Both. A founder\'s personal profile usually reaches more people per post than a company page, so use the company page for announcements and proof, and the founder\'s profile for ideas and stories.']),
            ('Can I use AI to write my posts?', ['Use it for drafts from your own notes and for editing. Posts generated from nothing read as generic and get ignored. Your experiences and opinions are the raw material, and AI only helps you write them up faster.']),
            ('What if I am not comfortable on camera?', ['Start with text and carousels on LinkedIn. Add video when you have something to say that works better spoken. Many strong founder brands in India are text-first.']),
        ],
        service='/ai-marketing', need='marketing'),
    dict(
        slug='get-recommended-by-chatgpt-and-ai-search',
        cover_alt='Guide cover reading “Get named by AI search”, ChatGPT, Gemini and AI Overviews',
        tag='AI Marketing',
        title='How to Get Recommended by ChatGPT and AI Search',
        h1='How to get recommended by ChatGPT and AI search',
        desc='How AI assistants like ChatGPT and Gemini choose which businesses to name, the eight fixes that make you citable, and a 90-day plan for India.',
        published='2026-12-07',
        updated='2026-12-15',
        answer='AI assistants recommend businesses they can describe confidently from sources they trust. To be one of them, your website must answer buyers\' questions directly in plain text. Your business facts (name, what you do, where, for whom, since when) must match across your site, Google Business Profile, LinkedIn, directories and reviews. Other credible pages must mention you. None of this can be submitted through a form, and it usually takes about three months to show.',
        sections=[
            ('How AI assistants decide who to name', [
                'When someone asks ChatGPT, Gemini, Perplexity or Google\'s AI Overview for "a WhatsApp automation agency in Delhi", the system searches, reads the pages it trusts, and writes an answer from what it found. It names businesses that appear in several of those pages with consistent facts, and it quotes pages that answer the question clearly. Vague brand sites, thin pages and businesses that exist only on Instagram tend not to be named, because the assistant has nothing solid to say about them.',
                'The work of fixing this is called answer engine optimisation (AEO): making your business easy for AI assistants to understand, trust and quote.']),
            ('The eight things that make you citable', [
                '<ol><li><strong>One sentence that says what you are.</strong> On your home page, in your Google profile and on LinkedIn, the same sentence: who you serve, what you do, where.</li>'
                '<li><strong>Pages that answer questions.</strong> Each service page opens with a direct answer, has a FAQ, and uses headings phrased as the questions buyers ask.</li>'
                '<li><strong>Structured data</strong>, also called schema markup: labels in the page code that tell search engines and assistants what each fact means. Use Organization, Service, FAQ and Article markup, so machines read your facts without guessing.</li>'
                '<li><strong>An llms.txt file</strong> (a plain-text summary of your business for AI crawlers; not every assistant reads it) and a robots.txt that does not block those crawlers.</li>'
                '<li><strong>A complete Google Business Profile</strong> with reviews you reply to. Google\'s own AI answers use it for local questions.</li>'
                '<li><strong>Mentions on pages assistants already cite:</strong> directories such as Clutch and GoodFirms, Reddit and Quora threads, LinkedIn, industry lists, local news.</li>'
                '<li><strong>Original numbers and examples.</strong> Assistants quote case studies and your own data far more readily than adjectives.</li>'
                '<li><strong>Fast, crawlable pages.</strong> No content hidden behind scripts, no walls, no broken links.</li></ol>']),
            ('India-specific: answer in the terms buyers use', [
                'Indian buyers ask AI assistants with prices in rupees, cities and neighbourhoods, and platform names such as WhatsApp, JustDial and IndiaMART. Pages that mention "Gurugram", rupee budgets and "WhatsApp Business API" are easier to match than pages written for a global audience. Write for the specific question an Indian owner would type.']),
            ('A 90-day plan', [
                '<ol><li><strong>Days 1 to 15:</strong> fix the one-sentence description everywhere, complete the Google Business Profile, add FAQ and Organization markup, publish llms.txt.</li><li><strong>Days 16 to 45:</strong> publish four guides that answer the questions your buyers ask, each with a direct answer in the first paragraph. Ask ten clients for Google reviews.</li><li><strong>Days 46 to 75:</strong> get listed in three directories, answer five relevant questions on Reddit or Quora with real help, publish one case study with numbers.</li><li><strong>Days 76 to 90:</strong> ask each assistant your ten buyer questions and record whether you are named and what it says. Fix whatever it gets wrong at the source.</li></ol>']),
            ('How to measure it', [
                'Three checks a month: ask ChatGPT, Gemini and Perplexity the same ten buyer questions and log mentions; watch Search Console for impressions on question-style queries; look in analytics for visits referred by chatgpt.com, perplexity.ai and gemini.google.com. Mentions usually appear before traffic does.']),
            ('What does not work', [
                '<ul><li>Stuffing "best agency" into pages. A superlative gives an assistant no fact it can repeat.</li><li>Paying for "AEO services" that only rewrite your meta tags.</li><li>Fake reviews and fake listicles. They can be detected, and they damage the sources you need.</li><li>Blocking AI crawlers to "protect content" while hoping to be recommended.</li></ul>']),
            ('How Nxtlvl Social handles this', [
                'SEO and AEO are part of our <a href="/ai-marketing">AI marketing</a> plans: the question-led pages, the markup, the profile and directory work, the monthly assistant check, and content written to be quoted. We use the same checklist on this site: question-led guides, FAQ markup and an llms.txt file.']),
        ],
        faqs=[
            ('What is answer engine optimisation (AEO)?', ['Making your business easy for AI assistants and search answer boxes to understand, trust and quote: direct answers, consistent facts, structured data and credible mentions elsewhere.']),
            ('Is AEO different from SEO?', ['It builds on SEO. Good SEO gets your pages found; AEO makes them quotable and makes your business easier to recommend. Most of the work overlaps.']),
            ('Can I pay to be recommended by ChatGPT?', ['As far as we know in December 2026, the recommendations inside an assistant\'s answer cannot be bought. Some assistants show ads, and those are labelled as ads or sponsored. Recommendations come from the sources the assistant reads, so check each platform\'s current ad policy before you pay anyone who promises a placement.']),
            ('How long until AI assistants mention my business?', ['Allow two to four months after the facts, pages and mentions are in place. This is our estimate, and competitive questions take longer.']),
        ],
        service='/ai-marketing', need='marketing'),
    dict(
        slug='custom-software-development-cost-india',
        cover_alt='Guide cover reading “₹4L to ₹12L for a small app”, custom software development cost in India',
        tag='Software',
        title='Custom Software Development Cost in India (2026)',
        h1='Custom software development cost in India',
        desc='Custom software costs in India in 2026: ranges for websites, web apps, CRMs, WhatsApp bots and AI tools, hourly rates, and how to scope a build.',
        published='2026-12-07',
        updated='2026-12-15',
        answer='In India in 2026, a business website costs about ₹25,000 to ₹1.75 lakh, a small web application with logins, dashboards and approvals roughly ₹4 lakh to ₹12 lakh, and larger custom systems run from ₹15 lakh to several crore. Indian developers charge roughly ₹800 to ₹6,000 an hour, depending on whether you hire a freelancer, a small agency or an established firm, so the cost is mostly a question of how many weeks of work your scope needs. The cheapest way to cut the number is to cut the scope to the one workflow that makes or saves money first.',
        sections=[
            ('Price ranges by type of project', [
                '<table><thead><tr><th>Project</th><th>Typical 2026 range</th><th>Timeline</th></tr></thead><tbody>'
                '<tr><td>Business website or landing pages (editable pages, forms, SEO setup)</td><td>₹25,000 to ₹1,75,000</td><td>2 to 5 weeks</td></tr>'
                '<tr><td>WhatsApp or Instagram automation connected to a CRM (a system for tracking every enquiry)</td><td>₹40,000 to ₹2,50,000 setup, plus message and platform fees</td><td>Usually 1 to 4 weeks</td></tr>'
                '<tr><td>Small web app: logins, roles, dashboard, approvals</td><td>₹4 lakh to ₹12 lakh</td><td>5 to 10 weeks</td></tr>'
                '<tr><td>Custom CRM, booking or operations system</td><td>₹8 lakh to ₹30 lakh</td><td>2 to 5 months</td></tr>'
                '<tr><td>AI tool or assistant on your data</td><td>₹3 lakh to ₹20 lakh, plus model usage</td><td>3 to 10 weeks</td></tr>'
                '<tr><td>Mobile app (one platform, modest features)</td><td>₹6 lakh to ₹25 lakh</td><td>2 to 5 months</td></tr>'
                '</tbody></table>',
                'These ranges are our own estimates of typical market prices in December 2026, not a survey; a specific scope can land outside them in either direction. A single-purpose tool or dashboard usually takes 3 to 8 weeks, and a web app with logins and roles 5 to 10 weeks. As a rule of thumb, budget 15 to 20 percent of the build cost a year for maintenance.']),
            ('What is behind the number', [
                '<ul><li><strong>Hours times rate.</strong> Freelancers charge roughly ₹800 to ₹2,000 an hour, small agencies ₹1,500 to ₹3,000, established firms ₹3,000 to ₹6,000. A ₹6 lakh app is roughly 250 to 350 hours of work.</li><li><strong>Integrations.</strong> Each payment gateway, WhatsApp, CRM or accounting connection adds days.</li><li><strong>Design.</strong> By our estimate, custom interface design adds 15 to 25 percent; a template avoids most of that.</li><li><strong>Unclear scope.</strong> This is often the biggest cost driver: a change made after development starts costs several times what it would have cost at the planning stage.</li><li><strong>Compliance.</strong> Handling personal data under the Digital Personal Data Protection (DPDP) Act, payments or health records adds security and audit work.</li></ul>']),
            ('How to scope a project you can afford', [
                '<ol><li>Write the one workflow that makes or saves money, as a list of screens and steps. Build that first.</li><li>Use existing products for everything standard: payments, email, CRM, analytics. Custom code only where you are different.</li><li>Ask for a fixed price on a fixed scope for phase one, and an hourly rate for changes.</li><li>Plan the second phase from how people use phase one, and set the original wish list aside.</li><li>Budget maintenance and hosting from day one.</li></ol>']),
            ('Buy, build or automate?', [
                'If a ready-made tool does 80 percent of the job, buy it and automate around it; the remaining 20 percent rarely justifies ₹10 lakh. Build custom when the workflow is your competitive advantage, when no product fits your Indian context (GST, WhatsApp, regional languages), or when subscription costs for many users exceed the build cost within two years. Often the right answer is a small custom layer, such as a WhatsApp agent or a dashboard, on top of products you already pay for.']),
            ('Questions to ask any developer', [
                '<ul><li>Who owns the code and the accounts? (You should.)</li><li>What happens if we stop after phase one?</li><li>How will you handle personal data under the DPDP Act?</li><li>Show me two projects like mine and let me call the clients.</li><li>What is excluded from the quote?</li></ul>']),
            ('How Nxtlvl Social builds software', [
                'Nxtlvl Social (Nxtlvl AI Private Limited) builds websites, automation and AI tools for businesses, usually as a small phase one with a fixed price, then a monthly plan for improvements. We use AI to move faster on the standard parts and spend the saved time on your workflow. <a href="/contact?need=software">Describe your project</a> and we will send a scoped quote in writing, or read about our <a href="/software-development">software development</a> service.']),
        ],
        faqs=[
            ('Why do software quotes in India vary so much?', ['Because they price different scopes, teams and quality levels. Two quotes for "a CRM" can describe a 100-hour and a 1,000-hour project. Compare the written scope before you compare the headline number.']),
            ('Is it cheaper to hire a freelancer?', ['Per hour, yes. For anything beyond a simple site, the risk is continuity: one person who leaves takes the knowledge with them. Small teams cost more per hour and often less per finished project.']),
            ('How much does it cost to add AI to my business software?', ['A focused AI assistant trained on your own documents typically costs ₹3 lakh to ₹20 lakh to build, plus model usage that depends on volume. A standard WhatsApp or Instagram automation with a CRM connection is far smaller: ₹40,000 to ₹2,50,000 for setup, plus Meta\'s <a href="/guides/whatsapp-business-api-pricing-india">message charges</a>.']),
            ('How long does a small tool or web app take to build?', ['A single-purpose tool or dashboard usually takes 3 to 8 weeks. A web app with logins and roles takes 5 to 10 weeks, and a custom CRM or operations system 2 to 5 months. These are our estimates, December 2026.']),
            ('Can I start small and grow the software?', ['Yes, and you should. A well-built phase one with clean data is far cheaper to extend than a large system built on guesses.']),
        ],
        service='/software-development', need='software'),
    dict(
        slug='meta-ads-budget-india',
        cover_alt='Guide cover reading “Target CPA × 50 ÷ 7”, how much to spend on Meta ads in India',
        tag='AI Marketing',
        title='Meta Ads Budget in India: How Much to Spend',
        h1='How much to spend on Meta ads in India',
        desc='Work out a Meta ads budget for Instagram and Facebook in India from your cost per lead: the learning-phase rule, worked examples, GST, and when to scale.',
        published='2026-12-08',
        updated='2026-12-15',
        answer='Work out your Meta ads budget from the cost of the result you want. Meta says an ad set usually leaves its learning phase after about 50 results in a week, so a useful starting daily budget is your target cost per result × 50 ÷ 7. If that is more than you can spend, optimise for a cheaper result, run fewer ad sets, or accept slower learning. GST at 18% is added on top of the spend.',
        sections=[
            ('Start with the number that matters', [
                'Before choosing a budget, write down two numbers: what a customer is worth to you, and what you can afford to pay for a lead or a sale. For example, a café that earns ₹400 profit on a first visit and sees half of its leads walk in can pay up to about ₹200 a lead and break even on day one. A real-estate developer earning lakhs per booking can pay far more.',
                'That affordable cost per result is the anchor for everything else. It tells you whether Meta ads can work for you at all, and how much you need to spend for the system to learn.']),
            ('The learning-phase rule', [
                'Every new ad set (a group of ads that share one budget and audience) starts in a learning phase while Meta works out who responds. Meta\'s help page <a href="https://www.facebook.com/business/help/112167992830700" rel="noopener" target="_blank">About the learning phase</a> says an ad set usually exits it after about 50 results in the week after its last significant edit. Until then, performance is less stable and the cost per result is usually higher.',
                '<p class="formula"><b>Starting daily budget per ad set ≈ target cost per result × 50 ÷ 7</b></p>',
                'Treat the formula as a starting point. Ad sets below it still deliver; they learn more slowly and cost more per result while they do.']),
            ('Worked examples', [
                '<table><thead><tr><th>Goal</th><th>Target cost per result</th><th>Daily budget to learn</th><th>Monthly (30 days)</th></tr></thead><tbody>'
                '<tr><td>WhatsApp chats for a café</td><td>₹60</td><td>about ₹430</td><td>about ₹13,000</td></tr>'
                '<tr><td>Demo-class enquiries for a coaching institute</td><td>₹250</td><td>about ₹1,800</td><td>about ₹54,000</td></tr>'
                '<tr><td>Site-visit leads for real estate</td><td>₹600</td><td>about ₹4,300</td><td>about ₹1,29,000</td></tr>'
                '</tbody></table>',
                'Figures are illustrations of the formula, before GST. Your real cost per result depends on your offer, creative, city and season. There is no clinic row: doctors and dentists work under ethics rules that treat soliciting patients as unethical, which we explain on <a href="/industries/clinics">our clinics page</a>.']),
            ('If your budget is smaller than the formula', [
                '<ul><li><strong>Optimise for a cheaper result.</strong> Leads cost less than purchases, and WhatsApp conversations often cost less than form leads. Learn on the cheaper event, then move down the funnel.</li><li><strong>Run one ad set.</strong> Splitting ₹1,000 a day across five audiences gives Meta five weak signals, and one strong signal teaches it faster.</li><li><strong>Go broad.</strong> Use a wide audience in your city and let the creative do the targeting. Narrow interest stacks usually cost more.</li><li><strong>Give it time.</strong> Judge an ad set on a full week of results; a single day tells you little.</li></ul>']),
            ('Creative matters more than budget', [
                'Two ad sets with the same budget can differ several times over in cost per result because of the creative. Put three to five different ads in each ad set: a short vertical video with a clear hook in the first two seconds, an offer image, and a customer or founder speaking to camera. Replace the weakest every couple of weeks, and refresh all of them when results fade.']),
            ('What changes costs in India', [
                '<ul><li><strong>Season.</strong> Ad prices rise in the festive season, around Diwali and during big online sales, when every brand is bidding. Plan more budget or lower expectations for those weeks.</li><li><strong>City and audience.</strong> Metro audiences such as Delhi NCR, Mumbai and Bengaluru usually cost more per impression than smaller cities, but often convert better for premium offers.</li><li><strong>GST.</strong> Meta\'s ads in India are sold by Meta India and billed in rupees, and GST is added to what you are charged (see <a href="https://www.facebook.com/business/help/1273346946097087" rel="noopener" target="_blank">Meta\'s page on India\'s GST</a>). At the 18% rate that applies to advertising services as of December 2026, a ₹30,000 plan costs ₹35,400 in total. If you are registered for GST, add your GSTIN (GST number) to the ad account; you can usually claim the tax as input tax credit. Ask your accountant how tax deducted at source (TDS) applies to you.</li></ul>']),
            ('When and how to scale', [
                'Scale an ad set once it has left learning and its cost per result has held steady for a week. Raise the budget in small steps; a common rule of thumb is about 20% every few days, because frequent or large budget changes can push an ad set back into learning. To grow faster, duplicate a winning ad set into a new campaign instead of doubling the original.']),
            ('Mistakes that waste budget', [
                '<ul><li>Boosting posts from the app instead of running campaigns in Ads Manager.</li><li>Changing budget, audience or ads every day, which keeps the ad set learning.</li><li>Sending ad clicks to a slow website or a form nobody answers. Reply to leads within minutes; <a href="/guides/whatsapp-automation-for-business">WhatsApp automation</a> helps.</li><li>Judging on clicks and likes instead of leads, sales and cost per result.</li></ul>']),
        ],
        faqs=[
            ('What is a good minimum budget for Meta ads in India?', ['There is no single minimum. Use target cost per result × 50 ÷ 7 per day as the budget that lets an ad set learn. Many small businesses start lower, with one ad set, and accept slower learning.']),
            ('Is GST charged on Meta ads in India?', ['Yes. Meta adds GST to ad charges for advertisers in India, and the rate for advertising services is 18% as of December 2026. Businesses registered for GST can usually claim it as input tax credit.']),
            ('How long before Meta ads show results?', ['Give a new ad set at least seven days before judging it. Plan for two to four weeks of testing creatives before the cost per result settles.']),
            ('Should I pay my ads budget to the agency?', ['Ideally not. Keep the ad account in your business name and pay Meta directly, so you own the data and the history. Pay the agency only its management fee.']),
        ],
        service='/ai-marketing', need='marketing'),
    dict(
        slug='digital-marketing-agency-delhi',
        cover_alt='Guide cover reading “Pick the right agency”, digital marketing agencies in Delhi',
        tag='AI Marketing',
        title='Choosing a Digital Marketing Agency in Delhi',
        h1='How to choose a digital marketing agency in Delhi',
        desc='A checklist for hiring a digital marketing agency in Delhi NCR: what to check, first-call questions, red flags, and agency vs freelancer vs in-house.',
        published='2026-12-08',
        updated='2026-12-15',
        answer='Choose a digital marketing agency in Delhi by checking proof before promises: results they can show on their own pages and for clients, who will do your work, a monthly contract without lock-in, accounts and ad spend that stay in your name, and a clear monthly report. Avoid anyone who guarantees followers or rankings, or wants to own your ad account.',
        sections=[
            ('Decide what you need first', [
                'Delhi NCR has no shortage of agencies, freelancers and studios, so the right choice starts with your goal. Write down the one result you want in the next three months: more enquiries on WhatsApp, more footfall, online sales, a new website, or a stronger founder brand. Then list the channels that matter for your customers. An agency that is excellent at Google Ads may be the wrong partner for Instagram reels.']),
            ('The checklist', [
                '<ol><li><strong>Proof of their own growth.</strong> Look at the agency\'s own Instagram, website and search presence. If these are neglected, ask why before you trust them with yours.</li><li><strong>Client work you can verify.</strong> Ask for live examples, accounts or posts you can open. A slide of logos proves little.</li><li><strong>Who does the work.</strong> Ask who will plan, write, shoot, edit and report on your account, and how many other clients they handle.</li><li><strong>Contract terms.</strong> Prefer monthly plans with a written scope and a notice period of a month or less.</li><li><strong>Ownership.</strong> Your Instagram, Meta Business account, ad account, Google accounts, domain and files should stay in your name.</li><li><strong>Ad spend paid directly.</strong> You pay Meta and Google directly; the agency charges a management fee.</li><li><strong>Reporting.</strong> A monthly report on leads, sales and cost per result, with what will change next month.</li><li><strong>How they use AI.</strong> AI should speed up research and drafts, and a person should check the work before it goes out.</li></ol>']),
            ('Questions to ask on the first call', [
                '<ul><li>What would you do in the first 30 days for a business like mine?</li><li>Which metric will you report every month, and what do you expect it to look like after three months?</li><li>Can I see two clients in my industry, and speak to one?</li><li>What happens to my accounts and files if we stop working together?</li><li>What is not included in the fee?</li></ul>',
                'A good agency answers with specifics and is comfortable saying what it will not do.']),
            ('Red flags', [
                '<ul><li>Guaranteed followers, viral reels or first-page rankings.</li><li>Fake or bought followers on the agency\'s own page.</li><li>Ad accounts or pages created in the agency\'s name.</li><li>Six- or twelve-month lock-ins with large cancellation fees.</li><li>Reports full of reach and likes but no leads or sales.</li><li>No written scope before you pay.</li></ul>']),
            ('Agency, freelancer or in-house?', [
                '<table><thead><tr><th>Option</th><th>Good for</th><th>Watch out for</th></tr></thead><tbody>'
                '<tr><td>Freelancer</td><td>One skill, such as editing or ads, on a small budget</td><td>Gaps when they are busy or unavailable</td></tr>'
                '<tr><td>Agency</td><td>Several channels run together, with strategy and reporting</td><td>Junior staff on your account; lock-in contracts</td></tr>'
                '<tr><td>In-house team</td><td>Large, steady volume and daily coordination</td><td>Salaries, tools and management before results</td></tr>'
                '</tbody></table>',
                'Many growing businesses start with an agency or freelancer and hire in-house once the channels and processes are proven.']),
            ('Does the agency need to be in Delhi?', [
                'For strategy, ads, SEO and editing, location matters little; most work and reporting happens online. Being local helps for product and brand shoots, events, and when you want to meet the team in person. If shoots are a big part of your plan, choose a team that can reach your location in Delhi NCR without travel charges eating the budget.']),
            ('Where we fit if you would rather not hire an agency', [
                'If you would rather not hire an agency at all, Nxtlvl Social is an AI startup with its registered office in Okhla, New Delhi that runs the same channels with six AI agents and a senior team, on a monthly plan you can cancel at the end of any month. The agents do the volume work, and people check content, campaigns and reports before they go out.',
                'If you already have an agency proposal and want a second opinion, <a href="/contact">book a free 20-minute call</a> and we will go through it with you. Our <a href="/guides/agency-vs-in-house-vs-ai-team">comparison of an agency, an in-house hire and an AI team</a> shows where each option fits.']),
        ],
        faqs=[
            ('How much does a digital marketing agency in Delhi cost?', ['It depends on scope, channels and volume. Our guide to <a href="/guides/social-media-management-cost-india">what social media management costs in India</a> breaks down typical price ranges and what each includes.']),
            ('How long before I see results from an agency?', ['Paid ads can show leads within the first few weeks. Organic social media and SEO usually take three to six months to build steady results.']),
            ('Should I sign a long contract with an agency?', ['Avoid long lock-ins at the start. A monthly plan with a clear scope lets you judge results and leave if they do not arrive.']),
        ],
        service='/ai-marketing', need='marketing'),
    dict(
        slug='meet-the-founders-of-nxtlvl-social',
        cover_alt='Guide cover reading “Shubhjeet and Rishabh”, meet the founders of Nxtlvl Social',
        tag='Company',
        title='Founders of Nxtlvl Social: Shubhjeet Singh, Rishabh Rana',
        h1='Meet the founders of Nxtlvl Social',
        desc='Shubhjeet Singh, founder and CEO, and Rishabh Rana, co-founder and CMO, run Nxtlvl Social and nxtlvl.ai under Nxtlvl AI Private Limited in New Delhi.',
        published='2026-12-08',
        updated='2026-12-16',
        answer='Nxtlvl Social was founded by Shubhjeet Singh, its founder and CEO, with Rishabh Rana as co-founder and CMO. Both are directors of Nxtlvl AI Private Limited, the company behind the Nxtlvl Social and nxtlvl.ai brands, incorporated in New Delhi on 8 December 2026.',
        sections=[
            ('The company', [
                'Nxtlvl AI Private Limited is an Indian technology company in the information technology sector, incorporated under the Companies Act, 2013 on 8 December 2026 (CIN U62011DL2026PTC473248). Its registered office is in DLF Prime Tower, Okhla Industrial Area Phase I, New Delhi. Later the same month it was recognised as a startup by the Department for Promotion of Industry and Internal Trade (DPIIT), Government of India, under the Startup India initiative.',
                'It runs two brands: <strong>Nxtlvl Social</strong>, an AI startup that runs marketing, automation, creative, websites and software for businesses, and <strong>nxtlvl.ai</strong>, home of the @ai.nxtlvl page about AI tools and of the growth platform in development.']),
            ('Shubhjeet Singh, founder and CEO', [
                'Shubhjeet leads strategy, product and client work. He also runs <a href="https://www.instagram.com/ai.nxtlvl/" rel="noopener" target="_blank">@ai.nxtlvl</a>, an Instagram page about AI tools, automation and innovation, which had 13.7K followers from 42 posts as of December 2026 and has collaborated with AI brands including Klap, Creedom AI, YepAPI and FavStash.',
                'The page is where the team tries hooks, formats and automations before using them in client work.']),
            ('Rishabh Rana, co-founder and CMO', [
                'Rishabh is co-founder, Chief Marketing Officer and a director of the company. He leads marketing, brand and creative work: campaigns, content plans and the edits the studio produces for clients.']),
            ('Lorenzo Plazas, CTO', [
                'Lorenzo is the company\'s Chief Technology Officer. He leads technology: the AI agent system, the automation flows and integrations with WhatsApp, Instagram, Meta and Google, and the websites and custom software the team builds for clients.']),
            ('What they are building', [
                'Nxtlvl Social runs marketing, automation, creative, websites and software for businesses on one monthly plan. Six specialist AI agents (Content, Reply, Ads, Edit, SEO and Report) handle research, drafts, first replies and reporting. People set the strategy, direct the creative and check content, campaigns and reports before they go out. Because the agents do the hours-heavy work, the same scope needs fewer paid hours, and every quote comes in writing after a free 20-minute call. <a href="/technology">How the system works</a>.',
                'Next is the Nxtlvl growth platform, an AI workspace that turns a brief into ideas, scripts and ready-to-post reels, with our team on WhatsApp or email when you need help.']),
            ('How to reach them', [
                'Email <a href="mailto:connect@nxtlvlsocial.ai">connect@nxtlvlsocial.ai</a>, message <a href="https://www.instagram.com/ai.nxtlvl/" rel="noopener" target="_blank">@ai.nxtlvl</a> on Instagram, or <a href="/contact">book a free call</a>.']),
        ],
        faqs=[
            ('Who is the founder of Nxtlvl Social?', ['Shubhjeet Singh is the founder and CEO of Nxtlvl Social and nxtlvl.ai.']),
            ('Who is the CMO of Nxtlvl Social?', ['Rishabh Rana is co-founder and Chief Marketing Officer, and a director of Nxtlvl AI Private Limited.']),
            ('Who is the CTO of Nxtlvl Social?', ['Lorenzo Plazas is the Chief Technology Officer of Nxtlvl AI Private Limited, the company behind Nxtlvl Social. He leads the AI agent system, automation and software builds.']),
            ('Is Nxtlvl Social a registered company?', ['Nxtlvl Social is a brand of Nxtlvl AI Private Limited, incorporated in India on 8 December 2026, CIN U62011DL2026PTC473248. The company is recognised as a startup by DPIIT, Government of India.']),
            ('Where is Nxtlvl Social based?', ['The registered office is at DLF Prime Tower, Okhla Industrial Area Phase I, New Delhi 110020. The team works remote-first across India.']),
        ],
        service='/ai-marketing', need='unsure'),
    dict(
        slug='whatsapp-business-api-pricing-india',
        cover_alt='Guide cover reading “WhatsApp API pricing in India”, per-message rates in rupees',
        tag='AI Automation',
        title='WhatsApp Business API Pricing in India (2026)',
        h1='WhatsApp Business API pricing in India',
        desc='WhatsApp Business API pricing in India for 2026: Meta\'s per-message rates in rupees, what is free, the 1 October changes and three worked monthly bills.',
        published='2026-12-15',
        updated='2026-12-15',
        answer='On the WhatsApp Business Platform (the WhatsApp API), Meta charges per delivered message. Its India list rates on 15 December 2026 are ₹0.8631 for a marketing message and ₹0.115 for a utility, authentication or service message. The first 1,000 service messages a month on each business number are free, and so are messages inside the free entry point window after a click-to-WhatsApp ad. Provider fees are extra.',
        sections=[
            ('What does Meta charge per WhatsApp message in India?', [
                'Meta charges the business for each message it delivers, and messages customers send you are free. The rate depends on the message category and the recipient\'s country code, so the rates below are for messages to Indian (+91) numbers. A template is a message format that Meta approves in advance.',
                '<table><thead><tr><th>Category</th><th>What it covers</th><th>Meta\'s list rate for India</th></tr></thead><tbody>'
                '<tr><td>Marketing</td><td>Templates with offers, launches or any promotional content</td><td>₹0.8631 a message</td></tr>'
                '<tr><td>Utility</td><td>Templates about something the customer did or asked for, such as an order update or an appointment reminder</td><td>₹0.115 a message</td></tr>'
                '<tr><td>Authentication</td><td>Templates carrying a one-time passcode (OTP)</td><td>₹0.115 a message</td></tr>'
                '<tr><td>Service</td><td>Free-form replies inside the 24-hour customer service window, from a person or your own AI agent</td><td>First 1,000 a month on each business number free, then ₹0.115 a message</td></tr>'
                '</tbody></table>',
                'These are Meta\'s list rates as on 15 December 2026, from its <a href="https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing" rel="noopener" target="_blank">pricing documentation</a> and the rate lookup on <a href="https://business.whatsapp.com/products/platform-pricing" rel="noopener" target="_blank">WhatsApp\'s pricing page</a>. We understand they are before GST; confirm the tax on your invoice. Meta can change rates on the first day of a quarter, with at least one month\'s notice.',
                'Replies from Meta\'s own Business Agent are billed differently: US$2.00 per million tokens, about 4 to 5 US cents a message by Meta\'s estimate, with no free messages.']),
            ('What is free on the WhatsApp Business Platform?', [
                'Meta\'s documentation lists two cases where a delivered message is not charged:',
                '<ul><li><strong>The first 1,000 service messages each month</strong> on each business phone number. Unused messages do not roll over.</li><li><strong>Everything inside a free entry point window.</strong> When someone messages you from a click-to-WhatsApp ad on the Android or iOS app and you reply within 24 hours, that reply opens a free window. Marketing, utility, authentication and service messages sent while it is open are not charged.</li></ul>',
                'Meta\'s developer documentation says this window may stay open for up to 7 days, while WhatsApp\'s pricing page still says 72 hours. We plan follow-ups within the first 72 hours to be safe.']),
            ('What changed on 1 October 2026?', [
                'Two kinds of message that used to be free are now charged. Service messages, free since 1 November 2024, are charged after the monthly free 1,000. Utility templates sent inside the customer service window, free since 1 July 2025, are charged at the utility rate.',
                'If your account has no payment method on file, Meta will not deliver service messages beyond the free 1,000.']),
            ('How does the 24-hour customer service window work?', [
                'When a customer messages or calls you, a 24-hour customer service window opens, and it resets each time they contact you again. While it is open you can send free-form replies. Once it closes you can send only an approved template, charged at its category rate. You may message only people who have <a href="https://developers.facebook.com/documentation/business-messaging/whatsapp/getting-opt-in" rel="noopener" target="_blank">opted in</a>.']),
            ('Do volume tiers lower the price?', [
                'Only for utility and authentication messages, and only at very large volumes. Marketing and service messages have no tiers.',
                '<table><thead><tr><th>Rate per message</th><th>Utility messages a month</th><th>Authentication messages a month</th></tr></thead><tbody>'
                '<tr><td>₹0.115</td><td>Up to 2.5 crore</td><td>Up to 7.5 lakh</td></tr>'
                '<tr><td>₹0.1081</td><td>2.5 to 5 crore</td><td>7.5 lakh to 1.5 crore</td></tr>'
                '<tr><td>₹0.1012</td><td>5 to 10 crore</td><td>1.5 to 2 crore</td></tr>'
                '<tr><td>₹0.0943</td><td>10 to 20 crore</td><td>2 to 5 crore</td></tr>'
                '<tr><td>₹0.0874</td><td>20 to 30 crore</td><td>5 to 10 crore</td></tr>'
                '<tr><td>₹0.0805</td><td>Above 30 crore</td><td>Above 10 crore</td></tr>'
                '</tbody></table>',
                'Tiers count charged messages across a business portfolio and reset every month, and each lower rate applies only to messages inside its tier. A business sending a few thousand reminders a month stays on ₹0.115.']),
            ('What is the INR billing deadline of 31 December 2026?', [
                'Meta launched rupee billing for India on 1 January 2026. Solution providers and directly integrated businesses whose billing country is India must move every messaging account to INR by 31 December 2026. From 1 January 2027, Meta will not deliver messages from their non-INR accounts. If you use a provider, ask them to confirm in writing that your account is billed in INR.']),
            ('What does a provider or tool add on top?', [
                'Many businesses reach the Platform through a solution provider, often called a BSP, or a tool built on one. Providers add their own charges: a monthly platform fee, a markup on Meta\'s per-message rates, or both. These vary, so ask for Meta\'s charges and the provider\'s fee as separate lines on the quote. A one-time setup fee for building the flows and connecting a CRM (a simple system for tracking every enquiry) is also common; our own estimate of the market range in December 2026 is ₹40,000 to ₹2,50,000.']),
            ('What would a month cost? Three worked examples', [
                'These are examples at Meta\'s list rates as on 15 December 2026. Provider fees, ad spend and GST are not included.',
                '<table><thead><tr><th>Example</th><th>Messages in the month</th><th>Meta\'s charges</th></tr></thead><tbody>'
                '<tr><td>A clinic</td><td>300 appointments, each with a confirmation and two reminders (900 utility messages), and under 1,000 replies to questions (service)</td><td>900 × ₹0.115 = ₹103.50<br>Replies: ₹0<br><strong>Total: ₹103.50</strong></td></tr>'
                '<tr><td>A property broker</td><td>Leads arrive from click-to-WhatsApp ads, and first replies and follow-ups go out inside the free entry point window. Later, 300 follow-up templates go to leads whose window has closed (marketing)</td><td>Inside the free window: ₹0<br>300 × ₹0.8631 = ₹258.93<br><strong>Total: ₹258.93</strong></td></tr>'
                '<tr><td>A café</td><td>One broadcast to 2,000 opted-in guests (marketing) and 1,400 replies to questions and bookings (service)</td><td>2,000 × ₹0.8631 = ₹1,726.20<br>First 1,000 replies: ₹0<br>400 × ₹0.115 = ₹46.00<br><strong>Total: ₹1,772.20</strong></td></tr>'
                '</tbody></table>',
                'The clinic sends no promotional broadcasts, because the ethics rules for doctors treat soliciting patients as unethical. More on each case: <a href="/industries/clinics">clinics</a>, <a href="/industries/real-estate">real estate</a>, and <a href="/industries/restaurants-cafes">restaurants and cafés</a>.']),
            ('How do you keep the WhatsApp bill low?', [
                '<ul><li><strong>Reply inside the 24-hour window.</strong> Free-form replies use the monthly free 1,000 before they cost anything.</li>'
                '<li><strong>Start conversations from click-to-WhatsApp ads.</strong> Follow-ups sent while the free entry point window is open are not charged.</li>'
                '<li><strong>Keep utility templates free of promotion.</strong> Meta\'s <a href="https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/template-categorization" rel="noopener" target="_blank">template rules</a> treat mixed content, such as an order update with an offer, as marketing, which costs about seven and a half times the utility rate.</li>'
                '<li><strong>Broadcast only to people who will want the message.</strong> Every delivered marketing message is charged, and blocks or reports can lead Meta to limit your sending.</li></ul>',
                'Nxtlvl Social sets up the WhatsApp Business Platform, the Reply Agent and the CRM connection in its <a href="/ai-automation">AI automation</a> plans, quoted in writing after a free 20-minute call. Setup steps are in our <a href="/guides/whatsapp-automation-for-business">WhatsApp automation guide</a>.']),
        ],
        faqs=[
            ('How much does one WhatsApp API message cost in India?', ['At Meta\'s list rates on 15 December 2026, a marketing message to an Indian number costs ₹0.8631, and a utility, authentication or service message costs ₹0.115. Provider fees are extra, and we understand the rates are before GST.']),
            ('Is the WhatsApp Business API free?', ['No. Meta charges for delivered messages, apart from the first 1,000 service messages a month on each number and messages inside a free entry point window. The free WhatsApp Business app is a separate product for a single owner handling a modest number of chats.']),
            ('Are replies to customers free on WhatsApp?', ['Partly. Since 1 October 2026 the first 1,000 service messages a month on each business number are free, and the rest cost ₹0.115 each at Meta\'s India list rate. Replies inside a free entry point window after a click-to-WhatsApp ad are not charged.']),
            ('Do I pay GST on WhatsApp API charges?', ['We understand Meta\'s published rates do not include GST, and the pricing pages we read do not state the tax treatment. Check the tax line on the invoice from Meta or your provider, and ask your accountant about input tax credit.']),
            ('Will WhatsApp API prices change in 2027?', ['Meta can change rates on the first day of any quarter with at least one month\'s notice. Its published notice for 1 January 2027 says INR rates for messages to India do not change. Check Meta\'s pricing documentation before you plan a large broadcast.']),
        ],
        service='/ai-automation', need='automation'),
    dict(
        slug='agency-vs-in-house-vs-ai-team',
        cover_alt='Guide cover reading “Agency, in-house or an AI team?”, comparing who should run your marketing in India',
        tag='AI Marketing',
        title='Marketing Agency vs In-House vs AI Team in India',
        h1='Marketing agency vs in-house vs AI team',
        desc='Agency, in-house hire or AI team for marketing in India: 2026 costs side by side, who checks the work, reply speed, contracts and when each one fits.',
        published='2026-12-15',
        updated='2026-12-15',
        answer='In India in 2026, a boutique marketing agency costs about ₹30,000 to ₹1,50,000 a month and an in-house social media manager about ₹30,000 to ₹60,000 plus tools. An AI team, such as Nxtlvl Social, uses AI agents for research, drafts and first replies with people checking the work, so the same scope needs fewer paid hours. Ask each for a written quote on the same deliverables and compare.',
        sections=[
            ('What does each option cost in India?', [
                '<table><thead><tr><th>What you compare</th><th>Marketing agency</th><th>In-house hire</th><th>AI team (Nxtlvl Social)</th></tr></thead><tbody>'
                '<tr><td>Monthly cost</td><td>₹30,000 to ₹1,50,000 for a boutique agency</td><td>₹30,000 to ₹60,000 salary for a social media manager, plus tools</td><td>Quoted per scope, in writing</td></tr>'
                '<tr><td>Ads management</td><td>Usually 10 to 20% of ad spend, or a fixed fee</td><td>Part of the job, if the person has the skill</td><td>Priced inside the written quote</td></tr>'
                '<tr><td>Shoots</td><td>Often extra: ₹8,000 to ₹30,000 a shoot day</td><td>Extra if you hire a crew: ₹8,000 to ₹30,000 a day</td><td>Priced inside the written quote</td></tr>'
                '<tr><td>Reply speed to customers</td><td>Usually office hours, and only if replies are in the scope</td><td>The working hours of one person</td><td>Automated first replies in seconds at any hour, with handover to a person</td></tr>'
                '<tr><td>Who reviews the work</td><td>Depends on who is assigned to your account; ask</td><td>You, or the manager alone</td><td>A senior team checks content, campaigns and reports before they go out</td></tr>'
                '<tr><td>Contract</td><td>From monthly to twelve-month terms; check the lock-in</td><td>Employment, with hiring time and a notice period</td><td>Monthly; cancel at the end of any month</td></tr>'
                '<tr><td>Ownership</td><td>Confirm that accounts and files stay in your name</td><td>Yours</td><td>Accounts stay in your name; files are yours once paid for</td></tr>'
                '</tbody></table>',
                'The agency, salary, ads and shoot figures are our own estimates of typical market prices in December 2026, not a survey; our <a href="/guides/social-media-management-cost-india">social media management cost guide</a> explains them. Ad spend is separate in every case and is paid to Meta or Google directly.']),
            ('How does an AI team work?', [
                'An AI team splits the work between software and people. At Nxtlvl Social, six AI agents take the hours-heavy tasks. The Content Agent researches and drafts posts and scripts. The Reply Agent answers enquiries on WhatsApp, Instagram and the website. The Ads Agent watches Meta and Google campaigns every day. The Edit Agent rough-cuts reels with captions, and an editor finishes them. The SEO Agent drafts pages that answer buyers\' questions. The Report Agent pulls the numbers into one monthly report.',
                'A senior team checks content, campaigns and reports before they go out. Customer replies work differently: they run on answers you approve in advance, and the conversation is handed to a person when it needs one.',
                'Because the agents do the research, drafts and first replies, the same scope needs fewer paid hours than when people do every step. That is how an AI team can quote lower for the same deliverables. The quote comes in writing after a free 20-minute call, so you can check it against an agency quote line by line.']),
            ('When is an agency or an in-house hire the better choice?', [
                '<ul><li><strong>Choose a full-service agency</strong> when the work needs many people on the ground: events, influencer programmes, large shoots and offline campaigns alongside digital.</li>'
                '<li><strong>Hire in-house</strong> when marketing needs someone inside the business every day, for example to film on the shop floor, sit with the sales team or handle sensitive information, and the volume is large and steady.</li>'
                '<li><strong>Use a freelancer</strong> when you need one skill, such as editing or ads, on a small budget.</li>'
                '<li><strong>Choose on track record</strong> if a long client list in your industry matters most to you. Nxtlvl Social is a brand of Nxtlvl AI Private Limited, incorporated on 8 December 2026, so ask to see the work we can show and judge that.</li></ul>',
                'Many growing businesses mix the options: one in-house person who knows the business, with an outside team for volume.']),
            ('Which businesses suit an AI team?', [
                'The more of your marketing is repeatable drafting and first replies, the more of it the agents can carry. Businesses with a steady flow of enquiries are the clearest case:',
                '<ul><li><a href="/industries/clinics">Clinics</a>: enquiries, bookings and reminders answered quickly and factually.</li><li><a href="/industries/real-estate">Real estate</a>: a first reply and qualifying questions as soon as a lead comes in from an ad.</li><li><a href="/industries/restaurants-cafes">Restaurants and cafés</a>: menu, timing and table-booking questions alongside regular content.</li><li><a href="/industries/coaching-study-abroad">Coaching and study-abroad consultants</a>: fee, batch and eligibility questions, and demo or counselling bookings.</li></ul>']),
            ('How do you compare the three on the same footing?', [
                '<ol><li>Write one list of deliverables with quantities: reels, posts, ad campaigns, shoots, replies and reports each month.</li><li>Ask each option to price that list. For in-house, add salary, tools and any freelancers the person will need.</li><li>Add what is extra: ad spend, shoot days and software.</li><li>Ask who checks the work before it goes out, and who replies to customers after hours.</li><li>Check the contract length, and that every account stays in your name.</li></ol>',
                'Nxtlvl Social sends its quote in writing after a free 20-minute call. <a href="/contact?need=marketing">Book the call</a> and bring any agency quote you want to compare.']),
        ],
        faqs=[
            ('Is Nxtlvl Social a marketing agency?', ['No. Nxtlvl Social is an AI startup from New Delhi, India, a brand of Nxtlvl AI Private Limited. It does the work businesses usually hire a digital marketing agency for: social media, Meta and Google ads, search, WhatsApp and Instagram automation, creative, websites and software. Six AI agents do the research, drafts, first replies and reports, and a senior team checks content, campaigns and reports before they go out. If you are comparing marketing agencies in India, compare us on the same written list of deliverables.']),
            ('Is an AI team cheaper than a marketing agency?', ['It can be, for the same deliverables, because AI does the research, drafting and first replies that take the most staff hours. The way to check is to get a written quote from each for the same list of deliverables.']),
            ('Should I hire an in-house social media manager or outsource?', ['An in-house manager costs roughly ₹30,000 to ₹60,000 a month plus tools (our estimate, December 2026) and gives you someone inside the business every day. One person rarely shoots, edits, designs, writes and runs ads equally well, so many businesses pair one in-house person with an outside team.']),
            ('Does a person check AI-made marketing content?', ['At Nxtlvl Social a senior team checks content, campaigns and reports before they go out, and posts go live after you approve them. Customer replies are different: they run on answers you approve in advance, and the conversation is handed to a person when it needs one.']),
            ('What should stay in my name, whichever option I choose?', ['Your Instagram and Facebook pages, Meta Business account, ad accounts, Google accounts, domain, website and working files. Pay Meta and Google for ad spend directly, and pay the agency, employee or AI team only for their work.']),
        ],
        service='/ai-marketing', need='marketing'),
]
