"""Guides: long-form answers that rank and get cited by AI assistants. Each entry renders to /guides/<slug>."""

GUIDES = [
    dict(
        slug='whatsapp-automation-for-business',
        cover_alt='Guide cover reading “Replies in seconds, 24/7”, WhatsApp automation for business',
        tag='AI Automation',
        title='WhatsApp Automation for Business in India: A Practical Guide',
        h1='WhatsApp automation for business',
        desc='How WhatsApp automation works for Indian businesses: the Business app vs the Business Platform, what to automate, the rules to follow and how to set it up.',
        read='7 min read',
        answer='WhatsApp automation means letting software send and answer WhatsApp messages for your business: instant replies to common questions, booking flows, order updates and timed follow-ups, with a person taking over when needed. Small setups can start on the free WhatsApp Business app; higher volumes and smart flows need the WhatsApp Business Platform through an approved provider.',
        sections=[
            ('Why businesses in India automate WhatsApp', [
                'For most Indian customers WhatsApp is the default way to contact a business. That is great for reach and hard on small teams: the same ten questions arrive all day, enquiries come in after hours, and a lead that waits too long simply messages a competitor.',
                'Automation fixes the repetitive part. Customers get an answer in seconds, every enquiry is logged, and your team only steps in for the conversations that need a person.']),
            ('WhatsApp Business app or WhatsApp Business Platform?', [
                '<strong>The WhatsApp Business app</strong> is free and runs on a phone. It offers a greeting message, an away message, quick replies, labels and a catalogue. It suits a single owner handling a modest number of chats.',
                '<strong>The WhatsApp Business Platform</strong> (often called the WhatsApp API) is for businesses that need several team members on one number, chatbot flows, CRM connections or messages at scale. It is accessed through Meta directly or an approved provider, and business-started messages use templates that Meta reviews.',
                'A simple rule: if one person can comfortably answer every chat, start with the app. If messages are piling up or you want flows and a CRM, move to the Platform.']),
            ('What you can automate', [
                '<ul><li><strong>Common questions:</strong> prices, timings, location, delivery areas and policies.</li><li><strong>Catalogue and enquiries:</strong> share products or services and capture what the customer wants.</li><li><strong>Bookings:</strong> appointments, table reservations, demo classes and site visits, with reminders.</li><li><strong>Order and status updates:</strong> confirmations, dispatch and delivery messages.</li><li><strong>Lead qualification:</strong> two or three questions such as budget, area and timeline, then a tag for your team.</li><li><strong>Follow-ups:</strong> a reminder to customers who asked for a quote and went quiet.</li></ul>']),
            ('The rules to follow', [
                'WhatsApp is strict about spam, and following the rules protects your number:',
                '<ul><li>Message people only after they have opted in to hear from you.</li><li>When a customer messages you, you can reply freely within the customer service window (24 hours from their last message). Outside it, the Platform only allows approved template messages.</li><li>Meta charges for template messages by category, such as marketing, utility and authentication. Check Meta\'s current rate card for India before planning broadcasts.</li><li>Keep a clear way to reach a human, and honour requests to stop messages.</li></ul>']),
            ('How to set it up in five steps', [
                '<ol><li><strong>List the questions</strong> you answer every day and the steps from first message to sale.</li><li><strong>Choose the app or the Platform</strong> based on volume and team size.</li><li><strong>Write the replies</strong> in your brand voice, short and specific, with a human handover for anything unusual.</li><li><strong>Connect your tools:</strong> a CRM or a Google Sheet so every lead is saved, and your own WhatsApp for alerts on hot leads.</li><li><strong>Test, launch and review monthly:</strong> read real conversations, add answers and improve what converts.</li></ol>']),
            ('Mistakes to avoid', [
                '<ul><li>Bots that trap customers with no way to reach a person.</li><li>Broadcasting to contacts who never opted in.</li><li>Long, robotic replies. One clear answer and one next step works best.</li><li>Setting it up once and never reading the conversations again.</li></ul>']),
        ],
        faqs=[
            ('Is WhatsApp automation legal in India?', ['Yes, when you use WhatsApp\'s official tools and follow its policies, including customer opt-in for business-started messages.']),
            ('Do I need the WhatsApp API to automate?', ['Not always. The free WhatsApp Business app covers greetings, away messages and quick replies. Flows, multiple agents and CRM connections need the WhatsApp Business Platform.']),
            ('Can automation hand a chat to a person?', ['Yes. A good setup passes complex or high-value conversations to your team and notifies the right person immediately.']),
        ],
        service='/ai-automation', need='automation'),
    dict(
        slug='instagram-dm-automation',
        cover_alt='Guide cover reading “Every DM answered”, Instagram DM automation',
        tag='AI Automation',
        title='Instagram DM Automation: What Is Allowed and How to Set It Up',
        h1='Instagram DM automation',
        desc='Instagram DM automation explained: what Meta allows, comment-to-DM triggers, the 24-hour reply window, best uses for Indian brands and how to set it up safely.',
        read='6 min read',
        answer='Instagram DM automation sends instant, pre-written or AI-assisted replies to messages and comments on a professional Instagram account. It is allowed when it runs through Meta\'s official messaging tools or an approved partner, replies to people who contacted you first, and follows Meta\'s messaging window and policies.',
        sections=[
            ('What Instagram DM automation does', [
                'Most brands get the same questions in DMs and comments: price, size, availability, location, how to order. Automation answers those instantly, sends links people ask for, and collects details such as name, phone number or requirement, so your team picks up warm leads instead of starting from zero.']),
            ('What Meta allows', [
                '<ul><li>You need a professional Instagram account (business or creator) and an official integration, either Meta\'s own tools or an approved messaging partner.</li><li>Automated messages are replies to people who messaged you or commented first. Cold, unsolicited DMs are not allowed.</li><li>You can reply within 24 hours of a person\'s last message. Meta provides a limited extension for replies written by a human agent.</li><li>Follow Meta\'s community and messaging policies: no spam, no misleading content, and an easy way to reach a person.</li></ul>']),
            ('Comment-to-DM: the growth trigger', [
                'A popular pattern is the keyword trigger: a reel says "comment GUIDE and we will send it", and every comment with that word gets the link by DM. It boosts engagement on the post, gives people what they asked for instantly, and starts a conversation you can follow up on.']),
            ('Best uses for Indian brands', [
                '<ul><li><strong>Restaurants and cafés:</strong> menu, timings, offers and table booking links.</li><li><strong>Salons and clinics:</strong> service prices, slots and booking.</li><li><strong>D2C brands:</strong> product links, sizes, delivery questions and order status.</li><li><strong>Coaches and creators:</strong> lead magnets, course links and collab enquiries routed to the right inbox.</li></ul>']),
            ('How to set it up', [
                '<ol><li>Switch to a professional account and connect it to an approved automation tool.</li><li>List your top questions and write short, friendly replies in your brand voice.</li><li>Add keyword triggers for campaigns and reels.</li><li>Capture details only when they help, and send leads to a CRM or sheet.</li><li>Add a clear "talk to a person" option, then review conversations every month.</li></ol>']),
        ],
        faqs=[
            ('Will Instagram ban my account for using DM automation?', ['Not when you use official tools, reply only to people who contacted you, and stay within Meta\'s policies. Unofficial bots that mass-message strangers are what get accounts restricted.']),
            ('Can automation reply to comments too?', ['Yes. Keyword triggers can reply to a comment publicly and send the details by DM.']),
            ('Does it work for small accounts?', ['Yes. Small accounts often benefit most, because every enquiry matters and the owner cannot watch DMs all day.']),
        ],
        service='/ai-automation', need='automation'),
    dict(
        slug='ai-marketing-for-small-business-india',
        cover_alt='Guide cover reading “AI marketing, made practical”, for small businesses in India',
        tag='AI Marketing',
        title='AI Marketing for Small Businesses in India: Where to Start',
        h1='AI marketing for small businesses in India',
        desc='A practical starting point for AI marketing in India: what AI does well, where people still matter, a 30-day plan and the mistakes to avoid.',
        read='8 min read',
        answer='AI marketing uses artificial intelligence for the parts of marketing that reward speed and data: researching trends and competitors, drafting posts and scripts, creating design and copy variations, answering messages and summarising results. Small businesses get the most from it when a person still sets the strategy, keeps the brand voice and approves what goes out.',
        sections=[
            ('What AI does well', [
                '<ul><li><strong>Research:</strong> spotting trends, competitor angles and the questions your customers ask.</li><li><strong>First drafts:</strong> captions, hooks, scripts, emails and ad copy in minutes.</li><li><strong>Variations:</strong> several versions of a headline or creative to test.</li><li><strong>Replies:</strong> instant answers to common DMs and WhatsApp questions.</li><li><strong>Reporting:</strong> turning numbers from several platforms into a plain summary.</li></ul>']),
            ('Where people still matter', [
                'AI does not know your customers, your margins or your reputation. Strategy, taste, local context, honesty in claims and the final check stay with people. The winning setup is AI for speed and people for judgement, so content is fast and still sounds like you.']),
            ('A 30-day starter plan', [
                '<ol><li><strong>Week 1, foundations:</strong> fix your Instagram bio, Google Business Profile and website basics. Write down your three main customer types and their top questions.</li><li><strong>Week 2, content system:</strong> use AI to draft a month of post ideas from those questions, then pick the best and make them in your brand style.</li><li><strong>Week 3, automation:</strong> set up instant replies for your most common DM and WhatsApp questions, with a handover to a person.</li><li><strong>Week 4, measure:</strong> track enquiries, bookings or sales from each channel, and keep what works.</li></ol>']),
            ('Tools to know', [
                'Assistants such as ChatGPT and Gemini for research and drafts, design tools such as Canva for quick creatives, Meta Business Suite for scheduling and inbox, and WhatsApp Business for customer chats. The tools matter less than the system: a clear plan, a consistent voice and a weekly review.']),
            ('Mistakes to avoid', [
                '<ul><li>Posting raw AI output that sounds generic or gets facts wrong.</li><li>Chasing every new tool instead of improving one channel at a time.</li><li>Measuring likes instead of enquiries and sales.</li><li>Making claims you cannot back up.</li></ul>']),
            ('When to get help', [
                'If you are spending more time making content than running the business, or leads go unanswered, a done-for-you partner pays for itself. An AI-driven growth company like Nxtlvl Social runs the system for you on a monthly subscription, with people reviewing every result.']),
        ],
        faqs=[
            ('Is AI marketing expensive for a small business?', ['It does not have to be. Many AI tools have free or low-cost plans, and the biggest saving is time. A done-for-you subscription costs less than hiring a full team.']),
            ('Will AI content hurt my brand?', ['Only if it is posted without review. Use AI for drafts and research, and let a person edit for accuracy and voice.']),
            ('What should I automate first?', ['Replies to your most common customer questions on WhatsApp and Instagram. It saves time immediately and stops leads slipping away.']),
        ],
        service='/ai-marketing', need='marketing'),
    dict(
        slug='social-media-management-cost-india',
        cover_alt='Guide cover reading “₹8K to ₹5L a month”, what social media management costs in India',
        tag='AI Marketing',
        title='Social Media Management Cost in India (2026 Prices)',
        h1='How much does social media management cost in India?',
        desc='Real 2026 price ranges for social media management in India: freelancers, agencies and AI-driven teams, what each includes, what drives the price and how to compare quotes.',
        read='7 min read',
        updated='7 December 2026',
        answer='In 2026, social media management in India costs roughly ₹8,000 to ₹25,000 a month from a freelancer or a basic package, ₹30,000 to ₹1,50,000 a month from a boutique agency, and ₹1 lakh to ₹5 lakh or more from a full-service agency. Ad spend is almost always extra. The price is driven by how much content is made each month, whether shoots and ads are included, and how senior the people on your account are. AI-driven teams sit in the middle of that range and deliver more content for the money, because software does the repetitive work.',
        sections=[
            ('The price ranges, honestly', [
                '<table><thead><tr><th>Who</th><th>Monthly fee</th><th>What you usually get</th></tr></thead><tbody>'
                '<tr><td>Freelancer or basic package</td><td>₹8,000 to ₹25,000</td><td>8 to 12 posts, captions, basic scheduling, little or no video, no strategy</td></tr>'
                '<tr><td>Boutique agency</td><td>₹30,000 to ₹1,50,000</td><td>Strategy, 12 to 20 posts including reels, a designer and an account manager, monthly report</td></tr>'
                '<tr><td>Full-service agency</td><td>₹1,00,000 to ₹5,00,000+</td><td>Multiple platforms, shoots, paid media management, influencer work, a team on your account</td></tr>'
                '<tr><td>AI-driven team (such as Nxtlvl Social)</td><td>Quoted per scope, below boutique rates</td><td>Research, calendar and drafts by AI, finished by strategists and editors; reels, replies, automation and a report in one plan</td></tr>'
                '</tbody></table>',
                'These are ranges we see across quotes in metro cities; smaller cities run 20 to 30 percent lower. Anyone quoting far below ₹8,000 is usually reselling templates. Anyone quoting far above ₹1.5 lakh for one platform should be able to show why.']),
            ('What actually drives the price', [
                '<ul><li><strong>Content volume and type.</strong> A reel costs five to ten times what a static post costs to make, because it needs a script, footage, an edit and captions. Twenty reels a month is a different job from twenty graphics.</li>'
                '<li><strong>Shoots.</strong> An on-location shoot day adds ₹8,000 to ₹30,000 depending on crew and city, or is bundled into higher plans.</li>'
                '<li><strong>Paid ads.</strong> Managing Meta or Google campaigns is usually 10 to 20 percent of ad spend or a fixed fee from ₹10,000. The ad spend itself is paid by you to the platform.</li>'
                '<li><strong>Replies and community.</strong> Answering DMs and comments daily is labour; many cheap packages quietly exclude it. Automation makes this affordable.</li>'
                '<li><strong>Who does the work.</strong> A junior executive and a senior strategist cost very different amounts. Ask who will touch your account each week.</li></ul>']),
            ('What a fair mid-range plan should include', [
                'At boutique-agency prices you should expect, each month: a content calendar built on research, 8 to 10 reels with hooks and captions, 6 to 8 posts or carousels, daily replies on Instagram and WhatsApp, one shoot or edited footage you supply, basic automation for common questions, and a one-page report against a goal you agreed. If a quote at this level offers only posting, keep looking.']),
            ('How to compare quotes', [
                '<ol><li>Ask for the deliverables as a list with numbers, not adjectives.</li><li>Ask for the goal they will report on: enquiries, bookings or sales, not followers.</li><li>Ask who replies to customers and how fast.</li><li>Ask what happens to the files and accounts if you leave. You should own everything.</li><li>Check the contract length. Month-to-month or a three-month start is normal; twelve-month lock-ins are a warning sign.</li></ol>']),
            ('When cheap is expensive', [
                'A ₹10,000 package that posts generic graphics and never replies to a DM costs more than it saves: your page looks inactive, enquiries go unanswered, and you still have no idea whether marketing works. The right question is not "what is the cheapest" but "what is the cheapest plan that will produce enquiries I can count".']),
            ('How Nxtlvl Social prices it', [
                'We run marketing on affordable monthly plans priced below boutique agencies for the same scope, with a written quote, no long contract, and AI doing the research, drafting and repetitive replies so a senior person spends their time on strategy and the final check. Every quote follows a free 20-minute call, so the plan fits the business rather than a template. <a href="/contact?need=marketing">Ask for a quote</a> if you want a real number for your brand.']),
        ],
        faqs=[
            ('Is ad spend included in social media management fees?', ['Almost never. Management fees pay for strategy, content and reporting. Ad spend is paid by you directly to Meta or Google, and the agency charges a management fee on top.']),
            ('How many posts a month do I need?', ['For most small businesses, 8 to 12 reels and 6 to 10 posts a month is enough to grow, provided the content answers real customer questions. Posting more with lower quality rarely helps.']),
            ('Can AI make social media management cheaper?', ['Yes, when it is used for research, drafts, variations and instant replies, with people finishing the work. It roughly doubles what a small team can deliver at the same price. Posting raw AI output with no review is the one way to make it worse.']),
            ('Should I hire in-house instead?', ['A capable in-house social media manager costs ₹30,000 to ₹60,000 a month plus tools, and one person cannot shoot, edit, design, write and run ads equally well. Many businesses pair one in-house person with an outside team.']),
        ],
        service='/ai-marketing', need='marketing'),
    dict(
        slug='crm-for-small-business-india',
        cover_alt='Guide cover reading “Never lose a lead again”, CRM for small business in India',
        tag='AI Automation',
        title='CRM for Small Business in India: How to Choose (2026)',
        h1='CRM for small business in India',
        desc='Which CRM a small Indian business actually needs in 2026: WhatsApp-first vs classic CRMs, a comparison of Zoho, Bigin, Kylas, HubSpot and sheets, and a one-week setup plan.',
        read='8 min read',
        updated='7 December 2026',
        answer='A CRM (customer relationship management system) is the one place where every enquiry, customer and follow-up is recorded. For a small business in India the right choice is usually the simplest tool your team will actually use: a Google Sheet or Bigin by Zoho for under ten leads a day, a WhatsApp-first CRM such as Kylas or a Zoho setup with a WhatsApp connection once leads arrive mostly on WhatsApp, and HubSpot or Zoho CRM when you have a sales team and several channels. Pick the tool after you have written down your sales steps, not before.',
        sections=[
            ('Do you need a CRM at all?', [
                'You need one the day you cannot answer these three questions from memory: how many enquiries came in this week, which ones have not been replied to, and who was supposed to follow up. For most businesses that day arrives at around five to ten leads a day. Before that, a well-kept sheet with a column for status and next action is a perfectly good CRM.']),
            ('The options, compared', [
                '<table><thead><tr><th>Tool</th><th>Best for</th><th>Indicative cost</th><th>Watch out for</th></tr></thead><tbody>'
                '<tr><td>Google Sheet</td><td>Under 10 leads a day, one person</td><td>Free</td><td>No reminders, no history, breaks when two people edit</td></tr>'
                '<tr><td>Bigin by Zoho</td><td>Small teams moving off sheets</td><td>Free tier, then a few hundred rupees per user a month</td><td>Pipelines are simple by design; WhatsApp needs a connector</td></tr>'
                '<tr><td>Zoho CRM</td><td>Growing teams, many integrations</td><td>Free for 3 users, then per-user plans</td><td>Powerful but needs setup time; easy to over-configure</td></tr>'
                '<tr><td>Kylas and other India-built CRMs</td><td>Teams living in WhatsApp, IndiaMART and JustDial leads</td><td>Flat or per-user plans</td><td>Fewer integrations outside India</td></tr>'
                '<tr><td>HubSpot</td><td>Marketing plus sales in one place</td><td>Free CRM, paid tiers rise steeply</td><td>Costs jump once you need automation</td></tr>'
                '</tbody></table>',
                'Prices change often and most vendors offer free tiers; check current pricing before you commit, and start on the free plan.']),
            ('WhatsApp-first is the Indian reality', [
                'In India the enquiry arrives on WhatsApp, the negotiation happens on WhatsApp and the follow-up is a WhatsApp message. A CRM that cannot show the WhatsApp conversation next to the lead will be ignored by your team within a month. Either choose a tool with WhatsApp built in, or connect the WhatsApp Business Platform to the CRM so every chat is logged automatically. This is also where AI earns its keep: an agent can qualify the lead, tag it hot or cold, and create the CRM record before a person reads the chat.']),
            ('A one-week setup plan', [
                '<ol><li><strong>Day 1, write your steps.</strong> New enquiry, replied, qualified, quote sent, follow-up, won or lost. Five to seven steps, no more.</li><li><strong>Day 2, choose the tool</strong> from the table above, and set up only those steps as a pipeline.</li><li><strong>Day 3, connect the sources.</strong> Website form, Instagram and WhatsApp, Meta lead ads, and your inbox, so leads arrive without typing.</li><li><strong>Day 4, add three automations.</strong> Instant acknowledgement to the customer, a task for the owner on every new lead, and a reminder when a quote has had no reply for 48 hours.</li><li><strong>Day 5, migrate what matters.</strong> Open leads and the last three months of customers. Leave the rest.</li><li><strong>Days 6 and 7, run it live</strong> and fix what the team complains about. If they stop using it, the tool is wrong or the steps are too many.</li></ol>']),
            ('Mistakes that kill CRM projects', [
                '<ul><li>Buying the tool before writing the process.</li><li>Twenty fields on the lead form; three is enough to start.</li><li>No single owner for data quality.</li><li>Leads arriving by typing instead of integration, so half are never entered.</li><li>Treating it as a sales-only tool; marketing and support need the same record.</li></ul>']),
            ('Where Nxtlvl Social fits', [
                'We set up the CRM, connect WhatsApp, Instagram, forms and ads to it, and put an AI agent in front so every lead is answered in seconds and logged with a tag. It is part of our <a href="/ai-automation">AI automation</a> plans, and you own the CRM account and the data.']),
        ],
        faqs=[
            ('Which free CRM is best for a small business in India?', ['Bigin by Zoho and HubSpot\'s free CRM are the usual starting points; Zoho CRM is free for up to three users. Start free, and pay only when you need automation or more users.']),
            ('Can WhatsApp work as my CRM?', ['WhatsApp Business labels can organise a few dozen chats, but they do not give you a pipeline, reminders or reports. Connect WhatsApp to a CRM instead of using it as one.']),
            ('How long does a CRM setup take?', ['A week for a small business with clear sales steps. Most delays come from deciding the process, not from the software.']),
            ('Does a CRM need the WhatsApp Business API?', ['To log chats automatically and let several people reply from one number, yes. A single owner on the WhatsApp Business app can still record leads manually or through a form.']),
        ],
        service='/ai-automation', need='automation'),
    dict(
        slug='business-automation-what-to-automate-first',
        cover_alt='Guide cover reading “Automate these 5 first”, business automation for small teams',
        tag='AI Automation',
        title='Business Automation: What to Automate First (2026)',
        h1='Business automation: what to automate first',
        desc='A practical order of operations for automating a small business in India: the five processes that pay back fastest, what AI adds, what to keep human, and a 30-day plan that works for clinics, shops, agencies and services alike.',
        read='8 min read',
        updated='7 December 2026',
        answer='Automate the task that is frequent, rule-based and currently losing you money when it is late. For almost every small business that is the first reply to a new enquiry, followed by appointment or order confirmations, follow-ups on unanswered quotes, lead logging into one list, and the monthly report. Automate these five in that order, keep anything involving money, disputes or relationships with a person, and you will save ten or more hours a week within a month.',
        sections=[
            ('The order that pays back fastest', [
                '<ol><li><strong>First reply to every enquiry.</strong> WhatsApp, Instagram, website form, missed call. A reply within a minute, with the two or three questions you always ask. This is where leads are lost, so it goes first.</li>'
                '<li><strong>Confirmations and reminders.</strong> Bookings, orders, appointments, deliveries. Fewer no-shows and fewer "where is my order" messages.</li>'
                '<li><strong>Follow-ups.</strong> A quote with no reply after 48 hours gets one polite message. This alone closes deals that would have died quietly.</li>'
                '<li><strong>Lead logging.</strong> Every enquiry from every channel lands in one sheet or CRM with a source and a status, without anyone typing.</li>'
                '<li><strong>The weekly or monthly report.</strong> Enquiries by source, replies, bookings, revenue, pulled automatically and summarised in plain words.</li></ol>',
                'Only after these five should you look at invoicing, stock alerts, review requests and content scheduling.']),
            ('It works the same in any business', [
                '<table><thead><tr><th>Business</th><th>First reply</th><th>Confirmation</th><th>Follow-up</th></tr></thead><tbody>'
                '<tr><td>Clinic or salon</td><td>Service and price questions</td><td>Appointment with reminder the day before</td><td>Rebooking after six weeks</td></tr>'
                '<tr><td>Restaurant or café</td><td>Menu, timings, table booking</td><td>Reservation confirmed</td><td>Festive offers to past guests who opted in</td></tr>'
                '<tr><td>D2C brand</td><td>Size, delivery, availability</td><td>Order and dispatch updates</td><td>Abandoned enquiry nudge</td></tr>'
                '<tr><td>Real estate</td><td>Budget, area, timeline</td><td>Site visit booked</td><td>New listing in their budget</td></tr>'
                '<tr><td>Coaching or education</td><td>Fees, batches, eligibility</td><td>Demo class booked</td><td>Reminder before admissions close</td></tr>'
                '<tr><td>Agency or consultant</td><td>Need and budget</td><td>Call booked</td><td>Proposal follow-up</td></tr>'
                '</tbody></table>']),
            ('What AI adds, and what it should not touch', [
                'Plain automation follows rules: if a form is filled, send a message. AI adds understanding: it reads a free-text WhatsApp message in Hinglish, works out that it is a price enquiry for a Saturday, answers in your voice and tags the lead. That is what makes the first reply feel human rather than like a vending machine.',
                'Keep a person on anything involving money, complaints, negotiations, medical or legal advice, and any customer who asks for one. The best setups hand over to a human in one tap and tell the human why.']),
            ('A 30-day plan', [
                '<ol><li><strong>Week 1:</strong> list every message you received last week and group it. The top five groups are your first automations. Write the replies yourself; they should sound like you on a good day.</li><li><strong>Week 2:</strong> set up the first reply and lead logging on WhatsApp and Instagram, with a handover to a person.</li><li><strong>Week 3:</strong> add confirmations, reminders and the 48-hour follow-up.</li><li><strong>Week 4:</strong> read every automated conversation, fix the awkward ones, and set up the report. Then stop adding and let it run for a month.</li></ol>']),
            ('Tools, briefly', [
                'The WhatsApp Business Platform through an approved provider for messaging at scale, Meta\'s tools for Instagram, a CRM or Google Sheets for the list, and a connector such as Zapier or Make, or a custom-built flow, to join them. The tools matter less than the order above and the quality of the written replies.']),
            ('Measuring whether it worked', [
                'Three numbers: median time to first reply (target under two minutes, around the clock), percentage of enquiries with a logged outcome (target 100 percent), and bookings or sales per week before and after. If the first two improve and the third does not, the problem is the offer or the replies, not the automation.']),
            ('Done for you', [
                'Nxtlvl Social builds this as a monthly <a href="/ai-automation">automation plan</a>: the AI agent, the flows, the CRM connection and a person who reads the conversations every week. Most businesses are live within two weeks.']),
        ],
        faqs=[
            ('What should a small business automate first?', ['The first reply to new enquiries, on WhatsApp, Instagram and your website. It is the task that most directly turns into lost revenue when it is slow.']),
            ('Is business automation expensive?', ['Simple flows on the WhatsApp Business app are free. A proper setup with the WhatsApp Business Platform, a CRM and an AI agent typically costs a one-time setup plus a monthly fee that is less than one junior salary, and saves more hours than that person would work.']),
            ('Will customers mind talking to automation?', ['Not when the reply is fast, specific and offers a person on request. Customers mind waiting two hours far more than they mind a quick automated answer.']),
            ('Do I need to be technical?', ['No. You need to write down your process and your answers. The technical part is small and can be done for you.']),
        ],
        service='/ai-automation', need='automation'),
    dict(
        slug='personal-branding-for-founders-india',
        cover_alt='Guide cover reading “Build a founder brand”, personal branding for founders in India',
        tag='AI Marketing',
        title='Personal Branding for Founders in India: A Working System',
        h1='Personal branding for founders in India',
        desc='How founders in India build a personal brand that brings customers, hires and partners: choosing the platform, three content pillars, a two-hour weekly routine, what to outsource, and the numbers that matter.',
        read='9 min read',
        updated='7 December 2026',
        answer='A founder\'s personal brand is the reputation you build by publicly sharing what you know, what you are building and what you have learned, mostly on LinkedIn for B2B and Instagram for consumer businesses. Done consistently for six months, it produces inbound customers, better hires and partners who already trust you. The working system is simple: one platform, three content pillars, three posts a week, replies within the first hour, and a team or AI handling drafts, editing and scheduling so your own time stays at about two hours a week.',
        sections=[
            ('Why founders in India are doing this now', [
                'Buyers check the founder before they reply to the company. Investors, enterprise clients and good candidates read your profile, your last ten posts and your comments, and decide whether you are credible before a single call. A company page cannot do this; a person can. India\'s LinkedIn audience passed 100 million people, and Instagram is where consumer brands and their founders are discovered, so the audience is already there.']),
            ('Pick one platform, by who pays you', [
                '<ul><li><strong>LinkedIn</strong> if your customers are businesses, professionals or investors. Text and carousel posts, with the occasional video.</li><li><strong>Instagram</strong> if your customers are consumers, or your business is visual: food, fashion, fitness, beauty, design, education for individuals.</li><li><strong>YouTube</strong> only when you can commit to long-form every week for a year.</li></ul>',
                'Repurpose to a second platform later. Starting on three at once is how most founders quit by month two.']),
            ('Three content pillars', [
                '<ol><li><strong>What you know.</strong> Specific, useful advice from your field: numbers, mistakes, before-and-after. This earns trust.</li><li><strong>What you are building.</strong> Behind the scenes, decisions, small wins and honest failures. This earns attention and makes people root for you.</li><li><strong>What you believe.</strong> A clear point of view on your industry, argued with evidence, not outrage. This earns followers who agree, and the right kind who disagree.</li></ol>',
                'Rotate the three. A week of only "what I believe" reads as preaching; a week of only "what I know" reads as a textbook.']),
            ('The two-hour weekly routine', [
                '<ul><li><strong>30 minutes, Monday:</strong> voice-note or dictate six ideas from last week\'s conversations with customers.</li><li><strong>45 minutes:</strong> turn the best three into posts. AI can draft from your voice notes; you edit so every line sounds like you and every claim is true.</li><li><strong>30 minutes across the week:</strong> reply to every comment in the first hour after posting, and comment thoughtfully on ten posts by people your customers follow.</li><li><strong>15 minutes, Friday:</strong> look at what got saved and shared, not what got likes, and plan next week from that.</li></ul>']),
            ('What to outsource and what never to', [
                'Outsource research, first drafts, editing, design, scheduling, analytics and video editing. Never outsource the opinions, the stories, or the replies that matter; readers can tell, and the moment they can, the brand is worth nothing. An editor who turns a founder\'s ten-minute voice note into three posts a week is the best use of a content team.']),
            ('The numbers that matter', [
                'Not followers. Track profile visits, saves and shares, inbound messages from the right kind of people, and how often a sales call starts with "I\'ve been reading your posts". One useful inbound conversation a week within three months is a working personal brand.']),
            ('Mistakes to avoid', [
                '<ul><li>Generic motivation posts that could be anyone\'s.</li><li>Posting only when you need something: a hire, a round, a launch.</li><li>Copying viral formats that do not match how you actually speak.</li><li>Disappearing for a month. Consistency beats brilliance.</li><li>Letting AI publish without your edit. One wrong fact or one hollow line costs more than ten good posts earn.</li></ul>']),
            ('How we help founders do this', [
                'Nxtlvl Social runs founder content as part of its <a href="/ai-marketing">AI marketing</a> and <a href="/creative-studio">creative</a> plans: a weekly voice-note session, drafts and edits in your voice, reels and carousels shot and edited, scheduling and a monthly review. You give two hours a week; the system does the rest.']),
        ],
        faqs=[
            ('How long does personal branding take to show results?', ['Expect the first useful inbound conversations around month three, and a steady stream by month six, if you post three times a week and reply to comments. It compounds; the first month feels like talking to an empty room.']),
            ('Should the founder or the company page post?', ['Both, but the founder\'s profile will reach five to ten times more people per post. Use the company page for announcements and proof, and the founder\'s profile for ideas and stories.']),
            ('Can I use AI to write my posts?', ['Use it for drafts from your own notes and for editing. Posts generated from nothing read as generic and get ignored. Your experiences and opinions are the raw material; AI is the typist.']),
            ('What if I am not comfortable on camera?', ['Start with text and carousels on LinkedIn. Add video when you have something to say that works better spoken. Many strong founder brands in India are text-first.']),
        ],
        service='/ai-marketing', need='marketing'),
    dict(
        slug='get-recommended-by-chatgpt-and-ai-search',
        cover_alt='Guide cover reading “Get named by AI search”, ChatGPT, Gemini and AI Overviews',
        tag='AI Marketing',
        title='How to Get Recommended by ChatGPT and Google AI Overviews',
        h1='How to get recommended by ChatGPT and AI search',
        desc='Answer engine optimisation (AEO) for Indian businesses: how AI assistants choose who to recommend, the eight things that make your business citable, a 90-day plan and how to measure whether it is working.',
        read='9 min read',
        updated='7 December 2026',
        answer='AI assistants recommend businesses they can describe confidently from sources they trust. To be one of them, your website must answer buyers\' questions directly in plain text, your business facts (name, what you do, where, for whom, since when) must match across your site, Google Business Profile, LinkedIn, directories and reviews, and other credible pages must mention you. There is no form to submit and no trick; it is consistency plus proof, and it takes about three months to show.',
        sections=[
            ('How AI assistants decide who to name', [
                'When someone asks ChatGPT, Gemini, Perplexity or Google\'s AI Overview for "a WhatsApp automation agency in Delhi", the system searches, reads the pages it trusts, and writes an answer from what it found. It names businesses that appear in several of those pages with consistent facts, and it quotes pages that answer the question clearly. Vague brand sites, thin pages and businesses that exist only on Instagram do not get named, because the assistant has nothing solid to say about them.']),
            ('The eight things that make you citable', [
                '<ol><li><strong>One sentence that says what you are.</strong> On your home page, in your Google profile and on LinkedIn, the same sentence: who you serve, what you do, where.</li>'
                '<li><strong>Pages that answer questions.</strong> Each service page opens with a direct answer, has a FAQ, and uses headings phrased as the questions buyers ask.</li>'
                '<li><strong>Structured data.</strong> Organization, Service, FAQ and Article markup, so machines read your facts without guessing.</li>'
                '<li><strong>A facts file for AI crawlers</strong> (llms.txt) and a robots.txt that does not block them.</li>'
                '<li><strong>A complete Google Business Profile</strong> with reviews you reply to. For local queries this is the most quoted source.</li>'
                '<li><strong>Mentions on pages assistants already cite:</strong> directories such as Clutch and GoodFirms, Reddit and Quora threads, LinkedIn, industry lists, local news.</li>'
                '<li><strong>Original numbers and examples.</strong> Case studies and your own data get quoted; adjectives do not.</li>'
                '<li><strong>Fast, crawlable pages.</strong> No content hidden behind scripts, no walls, no broken links.</li></ol>']),
            ('India-specific: answer in the terms buyers use', [
                'Indian buyers ask AI assistants with prices in rupees, cities and neighbourhoods, and platform names such as WhatsApp, JustDial and IndiaMART. Pages that mention "Gurugram", rupee budgets and "WhatsApp Business API" get matched; pages written for a global audience do not. Write for the specific question an Indian owner would type.']),
            ('A 90-day plan', [
                '<ol><li><strong>Days 1 to 15:</strong> fix the one-sentence description everywhere, complete the Google Business Profile, add FAQ and Organization markup, publish llms.txt.</li><li><strong>Days 16 to 45:</strong> publish four guides that answer the questions your buyers ask, each with a direct answer in the first paragraph. Ask ten clients for Google reviews.</li><li><strong>Days 46 to 75:</strong> get listed in three directories, answer five relevant questions on Reddit or Quora with real help, publish one case study with numbers.</li><li><strong>Days 76 to 90:</strong> ask each assistant your ten buyer questions and record whether you are named and what it says. Fix whatever it gets wrong at the source.</li></ol>']),
            ('How to measure it', [
                'Three checks a month: ask ChatGPT, Gemini and Perplexity the same ten buyer questions and log mentions; watch Search Console for impressions on question-style queries; look in analytics for visits referred by chatgpt.com, perplexity.ai and gemini.google.com. Mentions usually appear before traffic does.']),
            ('What does not work', [
                '<ul><li>Stuffing "best agency" into pages. Assistants read for facts, not adjectives.</li><li>Paying for "AEO services" that only rewrite your meta tags.</li><li>Fake reviews and fake listicles; they are easy to detect and poison the sources you need.</li><li>Blocking AI crawlers to "protect content" while hoping to be recommended.</li></ul>']),
            ('How Nxtlvl Social does this for clients', [
                'SEO and AEO are part of our <a href="/ai-marketing">AI marketing</a> plans: the question-led pages, the markup, the profile and directory work, the monthly assistant check, and the content that gets quoted. We run the same system on this site, which is why you can read this page.']),
        ],
        faqs=[
            ('What is answer engine optimisation (AEO)?', ['Making your business easy for AI assistants and search answer boxes to understand, trust and quote: direct answers, consistent facts, structured data and credible mentions elsewhere.']),
            ('Is AEO different from SEO?', ['It builds on SEO. Good SEO gets your pages found; AEO makes them quotable and makes your business a confident recommendation. Most of the work overlaps.']),
            ('Can I pay to be recommended by ChatGPT?', ['No. There is no paid placement in assistant answers today. Ads appear separately where they exist; recommendations come from sources.']),
            ('How long until AI assistants mention my business?', ['Typically two to four months after the facts, pages and mentions are in place, depending on how competitive the question is.']),
        ],
        service='/ai-marketing', need='marketing'),
    dict(
        slug='custom-software-development-cost-india',
        cover_alt='Guide cover reading “₹4L to ₹12L for a small app”, custom software development cost in India',
        tag='Software',
        title='Custom Software Development Cost in India (2026 Ranges)',
        h1='Custom software development cost in India',
        desc='What custom software really costs in India in 2026: price ranges for websites, web apps, CRMs, WhatsApp bots and AI tools, the hourly rates behind them, what drives the number up and how to scope a project you can afford.',
        read='8 min read',
        updated='7 December 2026',
        answer='In India in 2026, a business website costs about ₹25,000 to ₹1.75 lakh, a small web application with logins, dashboards and approvals roughly ₹4 lakh to ₹12 lakh, and larger custom systems run from ₹15 lakh to several crore. Indian development teams charge roughly ₹1,500 to ₹4,000 an hour (about $18 to $45), so the cost is mostly a question of how many weeks of work your scope needs. The cheapest way to cut the number is to cut the scope to the one workflow that makes or saves money first.',
        sections=[
            ('Price ranges by type of project', [
                '<table><thead><tr><th>Project</th><th>Typical 2026 range</th><th>Timeline</th></tr></thead><tbody>'
                '<tr><td>Business website or landing pages (CMS, forms, SEO setup)</td><td>₹25,000 to ₹1,75,000</td><td>2 to 5 weeks</td></tr>'
                '<tr><td>WhatsApp or Instagram automation with CRM connection</td><td>₹40,000 to ₹2,50,000 setup, plus platform fees</td><td>1 to 4 weeks</td></tr>'
                '<tr><td>Small web app: logins, roles, dashboard, approvals</td><td>₹4 lakh to ₹12 lakh</td><td>5 to 10 weeks</td></tr>'
                '<tr><td>Custom CRM, booking or operations system</td><td>₹8 lakh to ₹30 lakh</td><td>2 to 5 months</td></tr>'
                '<tr><td>AI tool or assistant on your data</td><td>₹3 lakh to ₹20 lakh, plus model usage</td><td>3 to 10 weeks</td></tr>'
                '<tr><td>Mobile app (one platform, modest features)</td><td>₹6 lakh to ₹25 lakh</td><td>2 to 5 months</td></tr>'
                '</tbody></table>',
                'These ranges come from published Indian agency pricing and our own quotes; a specific scope can land outside them in either direction. Maintenance usually runs 15 to 20 percent of the build cost a year.']),
            ('What is behind the number', [
                '<ul><li><strong>Hours times rate.</strong> Freelancers charge ₹800 to ₹2,000 an hour, small agencies ₹1,500 to ₹3,000, established firms ₹3,000 to ₹6,000. A ₹6 lakh app is roughly 250 to 350 hours of work.</li><li><strong>Integrations.</strong> Each payment gateway, WhatsApp, CRM or accounting connection adds days.</li><li><strong>Design.</strong> Custom interface design adds 15 to 25 percent; templates save it.</li><li><strong>Unclear scope.</strong> The single biggest cost driver. Every change after development starts costs three to five times what it would have cost in planning.</li><li><strong>Compliance.</strong> Handling personal data under the DPDP Act, payments or health records adds security and audit work.</li></ul>']),
            ('How to scope a project you can afford', [
                '<ol><li>Write the one workflow that makes or saves money, as a list of screens and steps. Build that first.</li><li>Use existing products for everything standard: payments, email, CRM, analytics. Custom code only where you are different.</li><li>Ask for a fixed price on a fixed scope for phase one, and an hourly rate for changes.</li><li>Plan a second phase from real usage, not from the original wish list.</li><li>Budget maintenance and hosting from day one.</li></ol>']),
            ('Buy, build or automate?', [
                'If a ready-made tool does 80 percent of the job, buy it and automate around it; the remaining 20 percent rarely justifies ₹10 lakh. Build custom when the workflow is your competitive advantage, when no product fits your Indian context (GST, WhatsApp, regional languages), or when subscription costs for many users exceed the build cost within two years. Often the right answer is a small custom layer, such as a WhatsApp agent or a dashboard, on top of products you already pay for.']),
            ('Questions to ask any developer', [
                '<ul><li>Who owns the code and the accounts? (You should.)</li><li>What happens if we stop after phase one?</li><li>How will you handle personal data under the DPDP Act?</li><li>Show me two projects like mine and let me call the clients.</li><li>What is excluded from the quote?</li></ul>']),
            ('How Nxtlvl builds software', [
                'Nxtlvl AI builds websites, automation and AI tools for businesses, usually as a small phase one with a fixed price, then a monthly plan for improvements. We use AI to move faster on the standard parts and spend the saved time on your workflow. <a href="/contact?need=website">Describe your project</a> and we will send a scoped quote.']),
        ],
        faqs=[
            ('Why do software quotes in India vary so much?', ['Because they price different scopes, teams and quality levels. Two quotes for "a CRM" can describe a 100-hour and a 1,000-hour project. Compare the written scope, not the headline number.']),
            ('Is it cheaper to hire a freelancer?', ['Per hour, yes. For anything beyond a simple site, the risk is continuity: one person who leaves takes the knowledge with them. Small teams cost more per hour and less per finished project.']),
            ('How much does it cost to add AI to my business software?', ['A focused assistant on your own data or a WhatsApp agent typically costs ₹3 lakh to ₹20 lakh to build, plus model usage of a few thousand rupees a month at small-business volumes.']),
            ('Can I start small and grow the software?', ['Yes, and you should. A well-built phase one with clean data is far cheaper to extend than a large system built on guesses.']),
        ],
        service='/website-development', need='website'),
    dict(
        slug='meta-ads-budget-india',
        cover_alt='Guide cover reading “Target CPA × 50 ÷ 7”, how much to spend on Meta ads in India',
        tag='AI Marketing',
        title='How Much Should You Spend on Meta Ads in India? A Budget Guide',
        h1='How much to spend on Meta ads in India',
        desc='Work out a Meta ads budget for Instagram and Facebook in India from your cost per lead: the learning-phase rule, worked examples, GST, and when to scale.',
        read='8 min read',
        updated='8 December 2026',
        answer='Set your Meta ads budget from the cost of the result you want, not from a round number. Meta\'s system learns best when an ad set gets about 50 results in a week, so a useful starting daily budget is your target cost per result × 50 ÷ 7. If that is more than you can spend, optimise for a cheaper result, run fewer ad sets, or accept slower learning. Add 18% GST on top of the spend.',
        sections=[
            ('Start with the number that matters', [
                'Before choosing a budget, write down two numbers: what a customer is worth to you, and what you can afford to pay for a lead or a sale. A café that earns ₹400 profit on a first visit and sees half of its leads walk in can pay up to about ₹200 a lead and break even on day one. A real-estate developer earning lakhs per booking can pay far more.',
                'That affordable cost per result is the anchor for everything else. It tells you whether Meta ads can work for you at all, and how much you need to spend for the system to learn.']),
            ('The learning-phase rule', [
                'Every new ad set starts in a learning phase while Meta works out who responds. Meta\'s guidance is that an ad set exits learning after about 50 optimisation events in seven days. Until then, results swing and cost more.',
                '<p class="formula"><b>Starting daily budget per ad set ≈ target cost per result × 50 ÷ 7</b></p>',
                'This is a starting point, not a law. Ad sets below it still deliver; they just learn more slowly and cost more per result while they do.']),
            ('Worked examples', [
                '<table><thead><tr><th>Goal</th><th>Target cost per result</th><th>Daily budget to learn</th><th>Monthly (30 days)</th></tr></thead><tbody>'
                '<tr><td>WhatsApp chats for a café</td><td>₹60</td><td>about ₹430</td><td>about ₹13,000</td></tr>'
                '<tr><td>Leads for a clinic</td><td>₹250</td><td>about ₹1,800</td><td>about ₹54,000</td></tr>'
                '<tr><td>Site-visit leads for real estate</td><td>₹600</td><td>about ₹4,300</td><td>about ₹1,29,000</td></tr>'
                '</tbody></table>',
                'Figures are illustrations of the formula, before GST. Your real cost per result depends on your offer, creative, city and season.']),
            ('If your budget is smaller than the formula', [
                '<ul><li><strong>Optimise for a cheaper result.</strong> Leads cost less than purchases, and WhatsApp conversations often cost less than form leads. Learn on the cheaper event, then move down the funnel.</li><li><strong>Run one ad set, not five.</strong> Splitting ₹1,000 a day across five audiences gives Meta five weak signals instead of one strong one.</li><li><strong>Go broad.</strong> Use a wide audience in your city and let the creative do the targeting. Narrow interest stacks usually cost more.</li><li><strong>Give it time.</strong> Judge an ad set on a full week, not a single day.</li></ul>']),
            ('Creative matters more than budget', [
                'Two ad sets with the same budget can differ several times over in cost per result because of the creative. Put three to five different ads in each ad set: a short vertical video with a clear hook in the first two seconds, an offer image, and a customer or founder speaking to camera. Replace the weakest every couple of weeks, and refresh all of them when results fade.']),
            ('What changes costs in India', [
                '<ul><li><strong>Season.</strong> Ad prices rise in the festive season, around Diwali and during big online sales, when every brand is bidding. Plan more budget or lower expectations for those weeks.</li><li><strong>City and audience.</strong> Metro audiences such as Delhi NCR, Mumbai and Bengaluru usually cost more per impression than smaller cities, but often convert better for premium offers.</li><li><strong>GST.</strong> Meta charges 18% GST on ad spend for Indian advertisers. A ₹30,000 plan costs ₹35,400 in total. Registered businesses can usually claim it back as input tax credit.</li></ul>']),
            ('When and how to scale', [
                'Scale an ad set once it has left learning and its cost per result has held steady for a week. Raise the budget in small steps, many advertisers use about 20% every few days, because large jumps can push an ad set back into learning. To grow faster, duplicate a winning ad set into a new campaign instead of doubling the original.']),
            ('Mistakes that waste budget', [
                '<ul><li>Boosting posts from the app instead of running campaigns in Ads Manager.</li><li>Changing budget, audience or ads every day, which keeps the ad set learning.</li><li>Sending ad clicks to a slow website or a form nobody answers. Reply to leads within minutes; <a href="/guides/whatsapp-automation-for-business">WhatsApp automation</a> helps.</li><li>Judging on clicks and likes instead of leads, sales and cost per result.</li></ul>']),
        ],
        faqs=[
            ('What is a good minimum budget for Meta ads in India?', ['There is no single minimum. Use target cost per result × 50 ÷ 7 per day as the budget that lets an ad set learn. Many small businesses start lower, with one ad set, and accept slower learning.']),
            ('Is GST charged on Meta ads in India?', ['Yes. Meta charges 18% GST on ad spend for advertisers in India. Registered businesses can usually claim it as input tax credit.']),
            ('How long before Meta ads show results?', ['Give a new ad set at least seven days before judging it. Most accounts need two to four weeks of testing creatives to settle on a stable cost per result.']),
            ('Should I pay my ads budget to the agency?', ['Ideally not. Keep the ad account in your business name and pay Meta directly, so you own the data and the history. Pay the agency only its management fee.']),
        ],
        service='/ai-marketing', need='marketing'),
    dict(
        slug='digital-marketing-agency-delhi',
        cover_alt='Guide cover reading “Pick the right agency”, digital marketing agencies in Delhi',
        tag='AI Marketing',
        title='How to Choose a Digital Marketing Agency in Delhi: A Checklist',
        h1='How to choose a digital marketing agency in Delhi',
        desc='A practical checklist for hiring a digital marketing agency in Delhi NCR: what to check, questions for the first call, red flags, and agency vs freelancer vs in-house.',
        read='7 min read',
        updated='8 December 2026',
        answer='Choose a digital marketing agency in Delhi by checking proof before promises: results they can show on their own pages and for clients, who will actually do your work, a monthly contract without lock-in, accounts and ad spend that stay in your name, and a clear monthly report. Avoid anyone who guarantees followers or rankings, or wants to own your ad account.',
        sections=[
            ('Decide what you need first', [
                'Delhi NCR has thousands of agencies, freelancers and studios, so the right choice starts with your goal. Write down the one result you want in the next three months: more enquiries on WhatsApp, more footfall, online sales, a new website, or a stronger founder brand. Then list the channels that matter for your customers. An agency that is excellent at Google Ads may be the wrong partner for Instagram reels.']),
            ('The checklist', [
                '<ol><li><strong>Proof of their own growth.</strong> Look at the agency\'s own Instagram, website and search presence. An agency that cannot grow itself will struggle to grow you.</li><li><strong>Client work you can verify.</strong> Ask for live examples, accounts or posts you can open, not only a slide of logos.</li><li><strong>Who does the work.</strong> Ask who will plan, write, shoot, edit and report on your account, and how many other clients they handle.</li><li><strong>Contract terms.</strong> Prefer monthly plans with a written scope and a notice period of a month or less.</li><li><strong>Ownership.</strong> Your Instagram, Meta Business account, ad account, Google accounts, domain and files should stay in your name.</li><li><strong>Ad spend paid directly.</strong> You pay Meta and Google directly; the agency charges a management fee.</li><li><strong>Reporting.</strong> A monthly report on leads, sales and cost per result, with what will change next month.</li><li><strong>How they use AI.</strong> AI should speed up research and drafts, and a person should check everything before it goes out.</li></ol>']),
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
            ('Where we fit', [
                'Nxtlvl Social is an AI-native growth company with its registered office in Okhla, New Delhi. We run marketing, automation, creative production and websites on monthly plans, with AI doing the volume work and people checking every result. If you want a second opinion on an agency proposal you already have, <a href="/contact">book a free call</a> and we will review it honestly.']),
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
        title='Meet the Founders of Nxtlvl Social: Shubhjeet Singh and Rishabh Rana',
        h1='Meet the founders of Nxtlvl Social',
        desc='Shubhjeet Singh, founder and CEO, and Rishabh Rana, co-founder and CMO, run Nxtlvl Social and nxtlvl.ai under Nxtlvl AI Private Limited in New Delhi.',
        read='4 min read',
        updated='9 December 2026',
        answer='Nxtlvl Social was founded by Shubhjeet Singh, its founder and CEO, with Rishabh Rana as co-founder and CMO. Both are directors of Nxtlvl AI Private Limited, the company behind the Nxtlvl Social and nxtlvl.ai brands, incorporated in New Delhi on 8 December 2026.',
        sections=[
            ('The company', [
                f'Nxtlvl AI Private Limited is an Indian technology company in the information technology sector, incorporated under the Companies Act, 2013 on 8 December 2026 (CIN U62011DL2026PTC473248). Its registered office is in DLF Prime Tower, Okhla Industrial Area Phase I, New Delhi.',
                'It runs two brands: <strong>Nxtlvl Social</strong>, an AI-native growth company for businesses, and <strong>nxtlvl.ai</strong>, home of the @ai.nxtlvl page about AI tools and of the growth platform in development.']),
            ('Shubhjeet Singh, founder and CEO', [
                'Shubhjeet leads strategy, product and client work. He also runs <a href="https://www.instagram.com/ai.nxtlvl/" rel="noopener" target="_blank">@ai.nxtlvl</a>, a verified Instagram page about AI tools, automation and innovation, which reached 13.7K followers in 42 posts and has collaborated with AI brands including Klap, Creedom AI, YepAPI and FavStash.',
                'The page is the company\'s test bench: every hook, format and automation is tried there before it is used for a client.']),
            ('Rishabh Rana, co-founder and CMO', [
                'Rishabh is co-founder, Chief Marketing Officer and a director of the company. He leads marketing, brand and creative work: campaigns, content plans and the edits the studio produces for clients.']),
            ('Lorenzo Plaza, CTO', [
                'Lorenzo is the company\'s Chief Technology Officer. He leads technology: the AI agent system, the automation flows and integrations with WhatsApp, Instagram, Meta and Google, and the websites and custom software the team builds for clients.']),
            ('What they are building', [
                'Nxtlvl Social gives businesses the output of a full marketing team on one monthly plan. Six specialist AI agents handle research, drafts, replies and reporting; people set the strategy, direct the creative and check every result. <a href="/technology">How the system works</a>.',
                'Next is the Nxtlvl growth platform, an AI workspace that turns a brief into ideas, scripts and ready-to-post reels, with the team one message away.']),
            ('How to reach them', [
                'Email <a href="mailto:connect@nxtlvlsocial.ai">connect@nxtlvlsocial.ai</a>, message <a href="https://www.instagram.com/ai.nxtlvl/" rel="noopener" target="_blank">@ai.nxtlvl</a> on Instagram, or <a href="/contact">book a free call</a>.']),
        ],
        faqs=[
            ('Who is the founder of Nxtlvl Social?', ['Shubhjeet Singh is the founder and CEO of Nxtlvl Social and nxtlvl.ai.']),
            ('Who is the CMO of Nxtlvl Social?', ['Rishabh Rana is co-founder and Chief Marketing Officer, and a director of Nxtlvl AI Private Limited.']),
            ('Who is the CTO of Nxtlvl Social?', ['Lorenzo Plaza is the Chief Technology Officer of Nxtlvl AI Private Limited, the company behind Nxtlvl Social. He leads the AI agent system, automation and software builds.']),
            ('Is Nxtlvl Social a registered company?', ['Nxtlvl Social is a brand of Nxtlvl AI Private Limited, incorporated in India on 8 December 2026, CIN U62011DL2026PTC473248.']),
            ('Where is Nxtlvl Social based?', ['The registered office is at DLF Prime Tower, Okhla Industrial Area Phase I, New Delhi 110020. The team works remote-first across India.']),
        ],
        service='/ai-marketing', need='unsure'),
]
