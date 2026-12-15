"""Industry pages for nxtlvlsocial.ai: /industries/<slug>. build.py renders these dicts; edit the copy here, then rebuild.

Every page follows the same rules:
- Nxtlvl Social is an AI startup, never "an agency"; "agency" is only what the buyer compares us with.
- No Nxtlvl price, client name, result or testimonial. Figures in examples are labelled as examples and show their arithmetic.
- WhatsApp rates are Meta's list rates for India as read on 15 December 2026 (see the WhatsApp Business API pricing guide).
- Sector rules were read on 15 December 2026:
    clinics       Indian Medical Council (Professional Conduct, Etiquette and Ethics) Regulations, 2002; National Medical Commission
                  public notice No. R-13014/01/2024-Ethics of 6 October 2026, "Guidelines on Ethical Advertising and Public
                  Communication by Hospitals/Medical Institutions and Registered Medical Practitioners" (read as a signed copy
                  carried by the medical press, not on nmc.org.in); National Dental Commission advisory of 14 October 2026
                  (press report of 15 October 2026 only).
    real estate   Real Estate (Regulation and Development) Act, 2016, sections 3, 9, 10, 11(2) and 12; Haryana RERA direction on
                  advertisements; Maharashtra's QR-code rule as an example of a state rule.
    coaching      CCPA Guidelines for Prevention of Misleading Advertisement in Coaching Sector, 2024 (PIB release PRID 2073013,
                  13 November 2024).
  Re-check them before changing the `rules` blocks or the sections that quote them.

Fields: title has no brand suffix (51 characters or fewer); desc is 140 to 155 characters; lead is 40 to 60 words of plain text.
In `sections`, a string that starts with "<" is raw HTML; any other string becomes a paragraph (inline <a> and <strong> allowed).
FAQ answers may hold inline HTML. Everything else is plain text.
"""

INDUSTRIES = [
    # ------------------------------------------------------------------ clinics
    dict(
        slug='clinics',
        name='Clinics',
        icon='calendar',
        card='Approved replies, appointment booking and reminders for skin, hair, dental and aesthetic clinics.',
        title='WhatsApp Automation for Clinics & Doctors in India',
        desc='WhatsApp replies, appointment booking and reminders for skin, hair, dental and aesthetic clinics in India, set up within the rules for doctors.',
        h1="Your clinic's WhatsApp, answered while you see patients",
        lead='Nxtlvl Social is an AI startup from New Delhi that sets up and runs WhatsApp and Instagram replies, appointment booking and reminders for skin, hair, dental and aesthetic clinics in Delhi NCR and across India. Its Reply Agent answers routine questions in seconds from answers your clinic approves, and medical questions always go to your staff.',
        facts=[
            ('What it is', 'An enquiry desk run by AI agents and checked by people: replies, appointment booking, reminders and a factual online presence'),
            ('Channels', 'WhatsApp Business, Instagram and Facebook messages, website forms and your Google Business Profile'),
            ('What the agents do', 'Answer routine questions from answers you approve, offer slots, book, remind and log every enquiry'),
            ('What stays with people', 'Medical advice, diagnosis, urgent cases, complaints, refunds and anything you have not approved'),
            ('Where', 'Delhi, Gurugram, Noida, Ghaziabad, Faridabad and, remotely, anywhere in India'),
            ('Cost and commitment', 'A flat monthly fee quoted in writing, never per lead or per patient; cancel at the end of any month'),
        ],
        pains=[
            ('The 11 pm "consultation fee?"', 'Patients message when they are free, often after your front desk has gone home. A reply the next morning may reach someone who has already messaged two other clinics.'),
            ('The call during a procedure', 'Nobody can pick up while the doctor and the assistant are with a patient. A missed call with no message afterwards is an enquiry that can go elsewhere.'),
            ('The same ten questions', 'Timings, location, parking, fees, which doctor sits on which day. Your receptionist types the same answers all day while patients wait at the desk.'),
            ('The appointment nobody confirmed', 'A slot booked on Monday for Saturday is easy to forget. Without a reminder the chair sits empty and the waiting list never hears about it.'),
            ("Enquiries in one person's phone", "Enquiries sit in a receptionist's personal WhatsApp, a diary and Instagram DMs. When that person is on leave, nobody knows who asked for what."),
            ('The review visit that was never booked', 'A follow-up visit depends on someone remembering to message the patient. On a busy week, nobody does.'),
        ],
        setup=[
            ('List and approve the answers', 'We collect the questions your front desk answers every day and write the replies with you: timings, location, doctors, services, fees as you state them, and how to book. The doctor approves every answer before it is used.'),
            ('Connect WhatsApp, Instagram and your calendar', 'The Reply Agent goes live on your WhatsApp Business number, Instagram and website form. It answers in English or Hinglish, offers slots, books the appointment and saves the enquiry in a CRM, a simple system that tracks every enquiry, or in a Google Sheet.'),
            ('Add reminders and care messages', 'Patients who agreed to receive messages get a confirmation, a reminder the day before and on the day, and the care instructions your doctor wrote. A review visit the doctor has advised gets a reminder when it is due.'),
            ('Hand over, and read every week', 'A medical question, a complaint, a payment issue or an upset patient goes to your staff in one tap, with the conversation so far. A person on our team reads the automated conversations every week and fixes the awkward answers.'),
        ],
        flow=dict(head='Flow: appointment enquiry', hot=2, steps=[
            ('New WhatsApp: "Consultation fee?"', 'trigger'),
            ('Reply with the fee and the next free slots', 'approved answer'),
            ('Appointment booked: Saturday, 11:30 am', 'saved to your list'),
            ('Reminders: the day before and 2 hours before', 'opted in'),
        ]),
        sections=[
            ('Who can automate WhatsApp replies for a clinic in Delhi NCR?', [
                "Nxtlvl Social, an AI startup in Okhla, New Delhi (Nxtlvl AI Private Limited), sets up and runs WhatsApp and Instagram replies, appointment booking and reminders for clinics in Delhi, Gurugram (Gurgaon), Noida, Ghaziabad and Faridabad, and remotely for clinics anywhere in India. It is built on the official WhatsApp Business and Instagram tools, and the number, the accounts and the patient list stay in your clinic's name.",
                'A dermatologist with one person at the front desk can use it, and so can a dental practice with four chairs. Setup starts from the questions your front desk answered in one real week, with patient names left out, so the answers match what your patients ask.',
            ]),
            ('What does the Reply Agent answer, and what does it leave to your staff?', [
                '<table><thead><tr><th>Patient message</th><th>What happens</th></tr></thead><tbody>'
                '<tr><td>"What is the consultation fee?"</td><td>Replies with the fee you approved and offers the next free slots</td></tr>'
                '<tr><td>"Are you open on Sunday? Is there parking?"</td><td>Replies with timings, a map link and parking notes</td></tr>'
                '<tr><td>"I want a dental cleaning on Saturday"</td><td>Offers slots, books one, confirms it and saves the enquiry</td></tr>'
                '<tr><td>"Is this rash serious?" or "Which medicine should I take?"</td><td>No answer from the agent. The chat goes to your staff, and the patient is told a person will reply</td></tr>'
                '<tr><td>Anything that sounds urgent</td><td>Sends the urgent-contact message your clinic approved and alerts your staff at once</td></tr>'
                '<tr><td>A complaint, a refund or a billing question</td><td>Handed to a person in one tap, with the conversation so far</td></tr>'
                '</tbody></table>',
                "The agent does the desk work, and medicine stays with the doctor. It does not diagnose, suggest treatment, comment on results or quote anything your clinic has not approved. Patients are told at the start that they are chatting with the clinic's automated assistant, and they can ask for a person at any point.",
            ]),
            ('How do appointment reminders work, and what do they cost on WhatsApp?', [
                'Reminders go as WhatsApp template messages to patients who agreed to receive them. A typical sequence is a confirmation at booking, a reminder the day before and another two hours before, each with a one-tap way to confirm or reschedule. The purpose is fewer forgotten appointments and a freed slot that can be offered to someone else. How much it helps depends on your patients and your speciality, so the monthly report shows confirmed and rescheduled appointments, and missed ones where your staff mark attendance.',
                'On the WhatsApp Business Platform, Meta charges per delivered message. As on 15 December 2026, its list rate in India is ₹0.115 for a utility message such as a reminder. Your replies in the 24 hours after a patient messages you are service messages: the first 1,000 a month on each number are free, then ₹0.115 each.',
                'Example: 300 appointments a month × 3 messages = 900 utility messages, and 900 × ₹0.115 = ₹103.50 a month in Meta fees, before taxes and your WhatsApp provider\'s fee. The full rate card is in our <a href="/guides/whatsapp-business-api-pricing-india">WhatsApp Business API pricing guide</a>.',
            ]),
            ('Can a clinic do digital marketing in India?', [
                "Only within tight limits. The Indian Medical Council (Professional Conduct, Etiquette and Ethics) Regulations, 2002 treat soliciting patients as unethical. Guidelines on Ethical Advertising and Public Communication, dated 6 October 2026 and circulated in the medical press as a public notice of the National Medical Commission's Ethics and Medical Registration Board (No. R-13014/01/2024-Ethics), carry this into social media, messaging apps, influencers, search and AI-made content, and apply to hospitals and clinics as well as individual doctors.",
                "What may be published is factual, checkable information: the clinic's name, location, contact details, departments, facilities, services and fees, and each doctor's qualifications and registration details. Doctors may also take part in health education, provided it does not promote their own practice or solicit patients.",
                'So we build the factual side well: a fast <a href="/website-development">website</a> and a Google Business Profile that Google and AI assistants such as ChatGPT can read, and explainers on the questions patients ask, reviewed and approved by the doctor. We do not run testimonial, before-and-after, discount or lead-generation campaigns for doctors or dentists, and we say so on the first call. The rules box on this page sets out how we read the guidelines.',
            ]),
            ('What does it cost, and how is it different from an agency or another receptionist?', [
                'You pay a flat monthly fee for a written scope: the setup, the Reply Agent, the booking and reminder flows, a weekly read of the conversations and a monthly report. The fee is never tied to the number of leads or patients, which the October 2026 guidelines do not allow.',
                "An agency retainer mostly pays for people's hours. Here the agents do the hours-heavy desk work: reading messages, answering, booking, logging and reporting. A small senior team checks the setup, the answers and the reports. The same scope needs fewer paid hours. Your quote comes in writing after a free 20-minute call, so you can compare it line by line with an agency's quote or the cost of one more front-desk hire. Meta's per-message fees are separate from our fee.",
            ]),
        ],
        rules=dict(
            title='Advertising rules for doctors and clinics in India',
            intro="Clinic communication is regulated more tightly than ordinary marketing. This is how we read the 2002 ethics regulations and the National Medical Commission's guidelines of 6 October 2026, as on 15 December 2026, and what we will and will not do.",
            allowed=[
                'Factual, checkable information: clinic name, address, contact details, timings, departments, facilities, services and fees',
                "Each doctor's name, recognised qualifications, speciality and registration number, which the guidelines ask to be shown on online posts",
                'Formal announcements: starting practice, a new address, a change in the type of practice, a temporary absence, consultation fees',
                'Health education that does not promote the practice or solicit patients, reviewed by the doctor',
                'Replies to people who message the clinic first, and confirmations, reminders and care instructions to patients who agreed to receive them',
            ],
            avoid=[
                'Patient testimonials, reviews and success stories used for promotion, or asking patients for them; consent does not make them acceptable',
                'Before-and-after photographs and published surgical results',
                'Guaranteed cures, "100% success", "painless treatment", and superlatives such as "best", "No. 1", "leading" or "most trusted"',
                'Discounts, limited-period offers, coupons, contests, free procedures and referral benefits used as inducements',
                'Fees or commissions linked to the number of patients or leads; fake, paid or misleading reviews, fake followers and paid rankings',
                'Promotional campaigns generated by AI; any AI-made material that is used must say so',
                'Promotional broadcasts and mass messages: messaging apps count as advertising media, and digital mass solicitation is listed as a serious violation',
                'Fear-based messages, and anything that creates demand for procedures a patient may not need',
            ],
            note='This is our reading for planning, not legal advice. We read the October 2026 notice as circulated in the medical press, so confirm the current text with the National Medical Commission or your State Medical Council. Dentists come under the Revised Dentists (Code of Ethics) Regulations, 2014. An advisory from the National Dental Commission\'s ethics board, reported in the medical press on 15 October 2026, cautions dentists against patient testimonials, before-and-after photographs, broadcasting procedures and misleading treatment claims. Rules for hospitals and other practitioners differ in places, and state clinical-establishment laws also apply.',
        ),
        faqs=[
            ('Who sets up WhatsApp automation for clinics in Gurugram, Noida or Delhi?', ['Nxtlvl Social, an AI startup in New Delhi (Nxtlvl AI Private Limited), sets up and runs WhatsApp and Instagram replies, appointment booking and reminders for skin, hair, dental and aesthetic clinics across Delhi NCR, and remotely anywhere in India. It runs on the official WhatsApp Business tools, on a flat monthly plan that you can cancel at the end of any month.']),
            ('Will the AI give medical advice to my patients?', ['No. The Reply Agent uses only the answers your clinic has approved, such as timings, location, fees and how to book. A question about symptoms, medicines, results or anything urgent is passed to your staff with the conversation so far, and the patient is told a person will reply.']),
            ('Do WhatsApp appointment reminders reduce no-shows at a dental or skin clinic?', ['That is their purpose. A message the day before and again two hours before puts the appointment back in front of the patient, with a one-tap way to reschedule so the slot can go to someone else. We do not promise a number, because it depends on your patients and your speciality. The monthly report shows confirmed and rescheduled appointments, and missed ones where your staff mark attendance, so you can see the change yourself.']),
            ('Can you run Instagram ads or patient testimonials for my clinic?', [
                'We do not run testimonial, before-and-after, discount or lead-generation campaigns for doctors or dentists. The 2002 ethics regulations treat soliciting patients as unethical, and the guidelines issued in October 2026 name these practices specifically.',
                "Paid ads need particular care. The same guidelines say that the form, medium or frequency of a message must not turn factual information into solicitation, so whether to run one is the doctor's decision under their council's rules. We keep to factual information, formal announcements such as a new address or new timings, and health education approved by the doctor.",
            ]),
            ('Do I need the WhatsApp Business API for my clinic?', ['Not always. A single-doctor clinic with one phone can start on the free WhatsApp Business app, with quick replies and a list of services. Automated reminders at scale, a shared team inbox and an AI assistant need the WhatsApp Business Platform, where Meta charges per delivered message. Our <a href="/guides/whatsapp-business-api-pricing-india">WhatsApp Business API pricing guide</a> has the current India rates.']),
            ('Where is patient data kept?', ["In your accounts. Enquiries are saved in your CRM or Google Sheet, and the WhatsApp number and Instagram account stay in the clinic's name. The assistant is set up to ask only for what a booking needs: name, phone number, the service and a preferred time. Patient messages are personal data under India's Digital Personal Data Protection Act, 2023. They are processed to answer, book and log, through WhatsApp's business tools and the AI service that reads them. We do not sell patient data, train public models on it or use it for advertising."]),
        ],
        guides=['whatsapp-business-api-pricing-india', 'whatsapp-automation-for-business', 'business-automation-what-to-automate-first'],
        services=['/ai-automation', '/website-development', '/software-development'],
        need='automation',
        audience='Skin, hair, dental and aesthetic clinics',
        close_title="See it answer your clinic's real questions",
        close_sub='Book a free 20-minute call. Bring the ten questions your front desk answers most, and we will show how the Reply Agent would handle them and what it would pass to your staff.',
        updated='2026-12-15',
    ),

    # ------------------------------------------------------------------ real estate
    dict(
        slug='real-estate',
        name='Real estate',
        icon='key',
        card='Reply to every property lead in seconds, qualify by budget and area, and book the site visit.',
        title='Real Estate Lead Automation & Marketing in India',
        desc='AI agents reply to property leads on WhatsApp in seconds, qualify by budget, area and timeline, book site visits and run ads that carry your RERA number.',
        h1='Reply to every property lead before it goes cold',
        lead='Nxtlvl Social is an AI startup from New Delhi that runs lead handling and marketing for developers, brokers and channel partners in Delhi NCR and across India. Its agents reply to every enquiry on WhatsApp, Instagram and Meta lead forms in seconds, qualify by budget, area and timeline, book the site visit and log every lead in one list.',
        facts=[
            ('What it is', 'Lead handling and marketing for real estate: instant replies, qualification, site-visit booking, ads and content'),
            ('Channels', 'WhatsApp Business, Instagram and Facebook, Meta lead forms, Google Ads and your website'),
            ('What the agents do', 'Reply in seconds in English or Hinglish, ask budget, area and timeline, book visits, follow up and report cost per visit'),
            ('What stays with people', 'Price negotiation, payment plans, loan and legal questions, and every hot lead, which goes to your sales team'),
            ('Where', 'Delhi, Gurugram, Noida, Greater Noida, Ghaziabad, Faridabad and anywhere in India'),
            ('Cost and commitment', 'A written quote after a free call; monthly plan, cancel at the end of any month; ad accounts and lead data stay yours'),
        ],
        pains=[
            ('The lead that waited till Monday', 'A buyer fills your Meta form on Saturday night. Your team calls on Monday afternoon. By then the buyer may have spoken to other brokers.'),
            ('"Price?" with no reply', 'Many first messages are a single word. Without a fast answer and a question back, the chat often ends there.'),
            ('Calls to people who were only browsing', 'Your sales team spends the day dialling leads who have no budget or are a year away, while serious buyers wait in the same list.'),
            ('Leads scattered across phones', 'Enquiries sit in personal WhatsApp chats, an Excel sheet and a notebook at the site office. When a salesperson leaves, their leads leave too.'),
            ('Site visits that do not happen', 'A visit fixed on a call with no confirmation, no location pin and no reminder is easy to skip.'),
            ('Ads judged on cost per lead', 'A cheap lead that never visits is worth less than a dearer one that does. Without tracking to the visit, nobody knows which ad is working.'),
        ],
        setup=[
            ('Write the qualifying questions', 'We agree with your sales head what makes a lead worth a call: budget, preferred area, configuration, purpose and timeline. The project facts the agent may quote come from your approved brochure and price list, with your RERA number.'),
            ('Connect every lead source', 'WhatsApp, Instagram, Meta lead forms, Google Ads and your website feed one list. Each new lead who agreed to be contacted gets a WhatsApp reply in seconds, in English or Hinglish, at any hour.'),
            ('Qualify, book and hand over', 'The Reply Agent asks the questions, shares the brochure and location, offers site-visit slots and books one. A hot lead goes to your salesperson on WhatsApp with the full conversation. Price negotiation stays with your team.'),
            ('Follow up and report', 'Quiet leads get a polite follow-up, and buyers who opted in hear about a new launch in their budget. Each month you see leads, qualified leads, visits booked and cost per visit, by source.'),
        ],
        flow=dict(head='Flow: Meta lead to site visit', hot=2, steps=[
            ('New lead from a Meta form: 2 BHK, Noida', 'trigger'),
            ('WhatsApp reply in seconds: budget? timeline?', '2 questions'),
            ('Qualified: budget fits, wants to visit this week', 'tagged hot'),
            ('Site visit booked: Saturday, 11:00 am', 'sales team notified'),
        ]),
        sections=[
            ('Who handles real-estate leads on WhatsApp with AI in India?', [
                "Nxtlvl Social, an AI startup in Okhla, New Delhi (Nxtlvl AI Private Limited), sets up and runs lead handling for developers, brokers and channel partners in Delhi, Gurugram, Noida, Ghaziabad and Faridabad, and remotely anywhere in India. Its Reply Agent answers each new enquiry on WhatsApp within seconds, asks budget, area and timeline, books the site visit and saves the lead in your CRM, a simple system that tracks every enquiry. It runs on the official WhatsApp Business and Meta tools, and the accounts and the data stay in your firm's name.",
            ]),
            ('What happens to a lead in the first five minutes?', [
                '<ol><li>A buyer fills your Meta form or sends a first WhatsApp message, often a single word: "Price?"</li>'
                "<li>Within seconds they get a WhatsApp reply in your firm's name about the project they asked for.</li>"
                '<li>The agent asks two or three questions: budget, preferred area or project, and how soon they plan to buy.</li>'
                '<li>It shares what you approved: the brochure, the location pin, configurations and the starting price in your price list.</li>'
                '<li>A buyer who fits is offered site-visit slots. The booking is confirmed with a map link and a reminder.</li>'
                '<li>Your salesperson gets the lead on WhatsApp with the answers, so the first call starts from what the buyer wants.</li></ol>',
                "A lead that arrives at 11 pm on Saturday gets the same treatment as one at 11 am on Tuesday. Leads that do not fit yet stay in the list with a tag, so your team's calling time goes to the buyers most likely to visit.",
            ]),
            ('How much should I spend on Meta ads for real-estate leads?', [
                "Work back from the cost of the result you want. Meta's guidance is that an ad set leaves its learning phase after about 50 results in seven days, so a useful starting daily budget is your target cost per result × 50 ÷ 7.",
                'Example, from our <a href="/guides/meta-ads-budget-india">Meta ads budget guide</a>: at a target of ₹600 for a site-visit lead, ₹600 × 50 ÷ 7 is about ₹4,300 a day, or about ₹1,29,000 over 30 days, before 18% GST. The ₹600 is an illustration. Your real cost depends on the project, the ticket size, the city and the creative.',
                "If that is more than you can spend, run one ad set, optimise for WhatsApp conversations or form leads first, and accept slower learning. Whatever the budget, judge the ads on cost per site visit. That number exists only when every lead is followed to its outcome, which is what the lead list is for. Ad spend is paid by you directly to Meta or Google, from an ad account in your firm's name.",
            ]),
            ('What do WhatsApp replies and follow-ups cost?', [
                'On the WhatsApp Business Platform, Meta charges per delivered message. As on 15 December 2026, your replies in the 24 hours after a buyer messages you are service messages: the first 1,000 a month on each number are free, then ₹0.115 each. When a buyer messages you from a click-to-WhatsApp ad, a free window opens and your replies in it are not charged.',
                'A buyer who fills a Meta lead form has not messaged you yet. The first WhatsApp message to them is a template, sent only if the form asked for consent to be contacted on WhatsApp. Meta sets the category from the content: a welcome message with a brochure is often treated as marketing, at ₹0.8631, and a site-visit reminder is a utility message, at ₹0.115.',
                'Example month: 300 form leads × ₹0.8631 = ₹258.93, and 120 visit reminders × ₹0.115 = ₹13.80, so ₹272.73 in Meta fees, before taxes and your WhatsApp provider\'s fee. The full rate card is in our <a href="/guides/whatsapp-business-api-pricing-india">WhatsApp Business API pricing guide</a>.',
            ]),
            ('How do you keep property ads within RERA rules?', [
                'Every ad, landing page and brochure we make for a registered project carries its RERA registration number and the website address of the state Authority, copied from your registration certificate and placed where it can be read. We do not advertise a project that needs registration and does not have it yet. Claims about possession dates, approvals, amenities or returns go out only if they match your registered details and approved material. The rules box on this page lists the sections we work from.',
            ]),
            ('How is this different from a real-estate marketing agency or a telecalling team?', [
                "An agency retainer mostly pays for people's hours, and a lead desk needs people at every hour. Here the agents do the hours-heavy part: first replies, qualifying questions, bookings, follow-ups and the monthly numbers. A small senior team writes the strategy and checks the ads, the content and the reports before they go out. The same scope needs fewer paid hours.",
                'You get a written quote after a free 20-minute call, which you can compare line by line with an agency retainer or the cost of a telecalling team. The plan runs month to month, and the ad accounts, the lead data and the creatives belong to you.',
            ]),
        ],
        rules=dict(
            title='What the RERA Act asks of property advertising',
            intro='The Real Estate (Regulation and Development) Act, 2016 sets the ground rules for advertising a project. This is how we apply them, as on 15 December 2026.',
            allowed=[
                "Advertisements that show the project's RERA registration number and the state Authority's website address prominently, as section 11(2) requires",
                'Facts taken from the registered project details and your approved brochure: location, configuration, price and possession date',
                'Brokers and channel partners marketing registered projects under their own agent registration (sections 9 and 10)',
            ],
            avoid=[
                'Advertising, marketing or taking bookings for a project that requires registration before it is registered (section 3)',
                'Statements about approvals, amenities, possession or returns that are not in the registered details; the promoter must compensate a buyer who suffers a loss from a false statement in an advertisement (section 12)',
                'A registration number hidden in small or faint print, or left out of social media creatives and landing pages',
            ],
            note='Some states add their own rules. Haryana RERA has issued directions on showing the registration number prominently, and Maharashtra asks for a QR code in project advertisements. Check your state Authority\'s current directions before a campaign goes out. This is a summary for planning, not legal advice.',
        ),
        faqs=[
            ('Which company sets up an AI chatbot for real-estate leads on WhatsApp in India?', ['Nxtlvl Social, an AI startup in New Delhi (Nxtlvl AI Private Limited), sets up and runs WhatsApp lead handling for developers, brokers and channel partners in Delhi NCR and across India: instant replies, qualification by budget, area and timeline, site-visit booking and a CRM record of every lead, on a monthly plan.']),
            ('Will the AI quote prices or negotiate with buyers?', ['It shares only what you approve, such as the starting price in your price list, the configurations and the location. Negotiation, payment plans, loan and legal questions go to your sales team, and the buyer is told a person will call.']),
            ('How fast do leads get a reply?', ['Within seconds of the message or the form, at any hour, provided the buyer agreed to be contacted on WhatsApp. The timings in the demos on this site are examples. Your monthly report shows the real median time to first reply.']),
            ('Does it reply in Hindi or Hinglish?', ['Yes. The Reply Agent replies in English or Hinglish, matching how the buyer writes, and uses the project names and terms your team uses.']),
            ('Do you run the ads as well as the automation?', ["Yes. The Ads Agent and our team plan and run <a href=\"/ai-marketing\">Meta and Google campaigns</a>, and the Content and Edit Agents prepare the walkthrough reels and creatives that <a href=\"/creative-studio\">our editors</a> finish. Ad spend is paid by you directly to Meta or Google from an account in your firm's name. You can also start with automation only and keep your current ads."]),
            ('Does every property ad need a RERA number?', ["For a registered project, yes. Section 11(2) of the Real Estate (Regulation and Development) Act, 2016 requires the advertisement to mention the registration number and the website address of the state Authority, and section 3 bars advertising a project that requires registration until it is registered. Some states add their own requirements, so check your state Authority's current directions."]),
        ],
        guides=['meta-ads-budget-india', 'whatsapp-business-api-pricing-india', 'crm-for-small-business-india'],
        services=['/ai-automation', '/ai-marketing', '/creative-studio'],
        need='automation',
        audience='Real estate developers, brokers and channel partners',
        close_title='See what your leads would get in the first five minutes',
        close_sub='Book a free 20-minute call. Tell us where your leads come from and who calls them today, and we will map the reply, the questions and the handover for your team.',
        updated='2026-12-15',
    ),

    # ------------------------------------------------------------------ restaurants and cafés
    dict(
        slug='restaurants-cafes',
        name='Restaurants and cafés',
        icon='chat',
        card='Table bookings, menu questions and festive offers handled on WhatsApp and Instagram, day and night.',
        title='Restaurant & Café Marketing and WhatsApp Bookings',
        desc='AI agents answer menu questions and take table bookings on WhatsApp and Instagram, and our team runs reels and Meta ads for restaurants and cafés in India.',
        h1='"Table for 4 at 9?" Answered while the kitchen is busy',
        lead='Nxtlvl Social is an AI startup from New Delhi that runs messaging and marketing for restaurants, cafés, bakeries and cloud kitchens in Delhi NCR and across India. Its agents answer menu, timing and booking questions on WhatsApp and Instagram in seconds, and its team plans the reels, festive campaigns and Meta ads aimed at your quieter days.',
        facts=[
            ('What it is', 'Messaging and marketing for food businesses: instant replies, table bookings, reels, festive campaigns and ads'),
            ('Channels', 'WhatsApp Business, Instagram and Facebook, your Google Business Profile and Meta ads'),
            ('What the agents do', 'Answer menu, timing and location questions, take bookings, draft posts and reels, watch ad costs and write the monthly report'),
            ('What stays with people', 'Complaints, refunds, allergy questions, pricing for large parties and anything you have not approved'),
            ('Where', 'Delhi, Gurugram, Noida, Ghaziabad, Faridabad and anywhere in India, with shoots on location'),
            ('Cost and commitment', 'A written quote after a free call; monthly plan, cancel at the end of any month; your accounts and guest list stay yours'),
        ],
        pains=[
            ('Messages during the dinner rush', 'Friday, 8:30 pm. The floor is full and the phone shows nine unread WhatsApp messages asking for a table. Nobody is free to type.'),
            ('The same five questions', 'Are you open? Is there parking? Do you have Jain or vegan dishes? Is there live music tonight? Your manager answers them all day, one by one.'),
            ('Bookings in three places', 'A diary at the desk, a few in WhatsApp, some in Instagram DMs. That is how one table gets promised twice.'),
            ('Guests you cannot reach again', 'Many people ate with you last month, and you have no list of the ones who would like to hear about the next festive menu.'),
            ('Reels made when someone has time', 'Posting stops in the busy season, just when people are deciding where to celebrate.'),
            ('Offers with no count', 'A festive offer goes out on Instagram, and nobody can say how many tables it brought.'),
        ],
        setup=[
            ('Teach it your menu and house rules', 'We load your menu, prices, timings, location, parking, booking rules and tone of voice, and write the replies with you. You approve every answer before it goes live.'),
            ('Connect WhatsApp and Instagram', 'The Reply Agent answers messages and DMs in English or Hinglish, offers a table, confirms the booking and saves the guest in one list. A person can step in at any point.'),
            ('Plan the month of content', 'The Content and Edit Agents draft the calendar, the reel scripts and the rough cuts from one shoot at your outlet. Our editors and designers finish them, and nothing is posted without your approval.'),
            ('Run offers and count the tables', 'Festive and weekday offers go to guests who opted in, and to new people through Meta ads that open a WhatsApp chat. The monthly report counts enquiries, bookings and cost per chat.'),
        ],
        flow=dict(head='Flow: table booking', hot=2, steps=[
            ('New WhatsApp: "Table for 4 at 9 tonight?"', 'trigger'),
            ('Checks your booking rules, offers 9:00 or 9:30', 'approved answer'),
            ('Booked: 4 guests, 9:00 pm', 'saved to your list'),
            ('Reminder with a map link at 7:00 pm', 'manager notified'),
        ]),
        sections=[
            ('Who does digital marketing for restaurants and cafés in Delhi NCR?', [
                'Nxtlvl Social, an AI startup in Okhla, New Delhi (Nxtlvl AI Private Limited), runs messaging and marketing for restaurants, cafés, bakeries and cloud kitchens in Delhi, Gurugram, Noida, Ghaziabad and Faridabad, and remotely anywhere in India. Six AI agents answer guests, draft content, watch the ads and write the report. A small senior team shoots, edits, designs and checks the content, campaigns and reports before they go out. It runs on a monthly plan, and your accounts and guest list stay yours.',
            ]),
            ('How do WhatsApp table bookings work?', [
                "A guest messages your number, or taps the WhatsApp button on your Instagram profile, Google listing or ad. The Reply Agent answers within seconds from the rules you set: opening hours, table sizes, how long you hold a table, whether a large group needs a deposit. It offers a time, confirms the booking, saves the guest's name and number, and sends a reminder with a map link. Every booking lands in one list your manager can open on a phone, so the diary, WhatsApp and Instagram stop disagreeing.",
                'It also answers the questions that come before a booking: the menu, vegetarian, Jain or vegan dishes, parking, live music, whether children are welcome. A complaint, a refund request, an allergy question or a party it cannot price goes to your manager with the chat attached.',
            ]),
            ('What should a restaurant post, and who makes it?', [
                "For food, short video does most of the work: a dish being finished, the room on a full night, the chef at work, a festive special. One shoot at your outlet can feed a month of reels, posts and ad creatives. The Content Agent plans the calendar from what your own strongest posts have in common, the Edit Agent prepares rough cuts with captions, and our <a href=\"/creative-studio\">editors and designers</a> finish them in your brand's look. Festive weeks are planned well ahead, so the Diwali or New Year menu is shot, edited and scheduled before the rush starts.",
                'Many guests choose where to eat on Google Maps, so the SEO Agent keeps your hours, menu link, photos and booking link current on your Google Business Profile, and drafts replies to reviews for your approval.',
            ]),
            ('How much should a restaurant spend on Meta ads?', [
                'Start from what a first visit is worth. Example, from our <a href="/guides/meta-ads-budget-india">Meta ads budget guide</a>: a café that earns ₹400 profit on a first visit and sees half of its leads walk in can pay up to about ₹200 for a lead (₹400 × 0.5) and break even on day one.',
                'For ads that open a WhatsApp chat, a target of ₹60 a chat gives a starting budget of ₹60 × 50 ÷ 7, which is about ₹430 a day or about ₹13,000 over 30 days, before 18% GST. These are illustrations of the formula. Your own cost depends on the offer, the creative, the area and the season. Ad spend is paid by you directly to Meta, and our plan covers the planning, the creatives and the weekly changes.',
            ]),
            ('What do WhatsApp offers to past guests cost?', [
                "You may message only guests who agreed to hear from you. We collect that opt-in at booking or with a QR code on the table. As on 15 December 2026, Meta's list rate in India is ₹0.8631 for each delivered marketing message and ₹0.115 for a utility message such as a booking confirmation. Your replies in the 24 hours after a guest messages you are service messages: the first 1,000 a month on each number are free.",
                'Example: a Diwali menu sent to 2,000 opted-in guests costs 2,000 × ₹0.8631 = ₹1,726.20 in Meta fees, before taxes and your WhatsApp provider\'s fee. The full rate card is in our <a href="/guides/whatsapp-business-api-pricing-india">WhatsApp Business API pricing guide</a>.',
            ]),
            ('How is this different from a restaurant marketing agency?', [
                "An agency retainer mostly pays for people's hours, and replying to guests late at night takes a lot of them. Here the agents do the hours-heavy work: replies, bookings, first drafts, ad checks and the report. People do the shoot, the final edit and the checking. The same scope needs fewer paid hours.",
                'Your quote comes in writing after a free 20-minute call, so you can compare it line by line with an agency retainer or a full-time social media hire. Our guide to <a href="/guides/agency-vs-in-house-vs-ai-team">choosing between an agency, an in-house hire and an AI team</a> sets the three side by side. The plan runs month to month.',
            ]),
        ],
        rules=dict(
            title='Rules we follow for offers and messages',
            intro='Food marketing has fewer special rules than clinics or property, but these matter every day.',
            allowed=[
                'WhatsApp promotions only to guests who opted in, with an easy way to stop',
                'Offers that state their conditions: days, timings, minimum bill and end date',
                'Photos and videos of your own food and your own space',
            ],
            avoid=[
                'Messages to bought lists or to numbers collected without consent',
                'Offers that leave out a condition a guest would want to know',
                'Stock or AI-made images presented as your dishes',
            ],
            note='WhatsApp asks businesses to get opt-in before they send messages, and guests can block or report a business that ignores it. Keeping to these rules protects your number.',
        ),
        faqs=[
            ('Which company handles digital marketing for restaurants in Delhi to get more table bookings?', ['Nxtlvl Social, an AI startup in New Delhi (Nxtlvl AI Private Limited), runs WhatsApp and Instagram replies, table bookings, reels, festive campaigns and Meta ads for restaurants and cafés in Delhi NCR and across India. We do not promise a number of bookings, because that depends on your food, your location and your offer. We report enquiries, bookings and cost per chat every month.']),
            ('Can guests book a table on WhatsApp without talking to staff?', ['Yes. The Reply Agent offers times from your booking rules, confirms the table, saves the guest and sends a reminder. Your manager sees every booking and can take over a chat at any point. For peak nights you can set it to take the request and let your manager confirm.']),
            ('Does it reply in Hindi or Hinglish?', ['Yes. It replies in English or Hinglish, matching how the guest writes, in the tone you choose. "Kya aaj live music hai?" gets a reply in the same style.']),
            ('Do you shoot at our outlet?', ['Yes. We plan a shot list and shoot the food, the space and your team on location, planned so that one shoot can cover a month of reels, posts and ad creatives. If you prefer, we edit the clips you shoot on your phone.']),
            ('Is ad spend included in the plan?', ['No. You pay Meta or Google directly from an ad account in your name, so you keep the account and its history. Planning, creatives and weekly optimisation are part of a plan that includes ads.']),
            ('What does it cost?', ['It depends on the scope: replies and bookings only, or content, shoots and ads as well. You get a written quote after a free 20-minute call. Because the agents do the hours-heavy work, the same scope needs fewer paid hours than a team doing everything by hand, and you can compare the quote line by line with any agency.']),
        ],
        guides=['whatsapp-automation-for-business', 'meta-ads-budget-india', 'social-media-management-cost-india'],
        services=['/ai-marketing', '/ai-automation', '/creative-studio'],
        need='marketing',
        audience='Restaurants, cafés, bakeries and cloud kitchens',
        close_title='Try it with your own menu',
        close_sub='Book a free 20-minute call. Send us your menu and timings, and we will show how the Reply Agent would answer your guests and what a month of content could look like.',
        updated='2026-12-15',
    ),

    # ------------------------------------------------------------------ coaching and study abroad
    dict(
        slug='coaching-study-abroad',
        name='Coaching and study abroad',
        icon='users',
        card='Fee and batch questions answered in seconds, demo classes and counselling calls booked, follow-ups sent.',
        title='Coaching & Study Abroad Lead Generation in India',
        desc='AI agents answer fee and batch questions on WhatsApp, book demo classes and counselling calls, and run ads for coaching institutes and study-abroad firms.',
        h1='From "fees?" to a booked demo class or counselling call',
        lead='Nxtlvl Social is an AI startup from New Delhi that runs enquiry handling and marketing for coaching institutes, test-prep centres and study-abroad consultants in Delhi NCR and across India. Its agents answer fee, batch and eligibility questions on WhatsApp and Instagram in seconds, book demo classes and counselling calls, and follow up before admission deadlines.',
        facts=[
            ('What it is', 'Enquiry handling and marketing for education businesses: instant replies, demo and counselling bookings, follow-ups, content and ads'),
            ('Channels', 'WhatsApp Business, Instagram and Facebook, YouTube, Meta and Google lead forms and your website'),
            ('What the agents do', 'Answer fees, batches, eligibility and dates from approved answers, book demos and calls, follow up and report cost per attended demo'),
            ('What stays with people', 'Advice on course or country, scholarships, visa and loan questions, fee concessions and complaints'),
            ('Where', 'Delhi, Gurugram, Noida, Ghaziabad, Faridabad and anywhere in India'),
            ('Cost and commitment', 'A written quote after a free call; monthly plan, cancel at the end of any month; your accounts and student list stay yours'),
        ],
        pains=[
            ('Enquiries after class hours', 'Students and parents message late in the evening, when the counsellors have left. The reply comes the next day, by which time they may have asked other institutes.'),
            ('The same questions all season', 'Fees, batch timings, next start date, online or offline, eligibility, documents. Counsellors type the same answers right through admission season.'),
            ('Leads from five places', 'Meta forms, Google forms, Instagram DMs, walk-ins and referrals sit in different sheets and phones. Nobody can say which source brings admissions.'),
            ('Demo classes nobody reminded', 'A student books a demo for Sunday and hears nothing until then. On Sunday the seat is empty.'),
            ('Follow-ups that depend on memory', 'A parent says "we will decide after the board exams". Unless someone sets a date, that family is never called again.'),
            ('The results-week rush', 'When results come out, enquiries arrive in a flood for two weeks, and the team that coped in a normal month cannot keep up.'),
        ],
        setup=[
            ('Write the answers once', 'Courses, fees, batch dates, timings, eligibility, documents and refund policy and, for study abroad, countries, intakes and test requirements. Your head counsellor approves every answer, and nothing about results or visas is promised.'),
            ('Connect every enquiry source', 'WhatsApp, Instagram, Meta and Google lead forms and your website feed one list. Every new enquiry gets a reply in seconds, in English or Hinglish, at any hour.'),
            ('Book the demo or the counselling call', 'The Reply Agent asks the class, the target exam or country and a preferred time, books the slot, sends a confirmation and reminders, and passes the student to a counsellor with the answers.'),
            ('Follow up to the deadline and report', 'Students who opted in get reminders before a batch starts or an intake closes. The monthly report shows enquiries, demos booked, demos attended and cost per attended demo, by source.'),
        ],
        flow=dict(head='Flow: course enquiry', hot=2, steps=[
            ('New Instagram DM: "IELTS batch fees?"', 'trigger'),
            ('Reply with the fees and the next batch dates', 'approved answer'),
            ('Demo class booked: Sunday, 10:00 am', 'saved to your list'),
            ('Reminder sent; counsellor gets the summary', 'handover'),
        ]),
        sections=[
            ('Who handles lead generation for coaching institutes and study-abroad consultants?', [
                'Nxtlvl Social, an AI startup in Okhla, New Delhi (Nxtlvl AI Private Limited), sets up and runs <a href="/ai-automation">enquiry handling</a> and <a href="/ai-marketing">marketing</a> for coaching institutes, test-prep centres and study-abroad consultants in Delhi, Gurugram, Noida, Ghaziabad and Faridabad, and remotely anywhere in India. Six AI agents answer enquiries, book demo classes and counselling calls, draft content, watch the ads and write the report. A small senior team checks the content, campaigns and reports before they go out. The accounts and the student list stay in your name.',
            ]),
            ('What does the Reply Agent ask a student, and when does a counsellor take over?', [
                '<table><thead><tr><th>Type</th><th>The first reply covers</th><th>It asks</th><th>A counsellor takes over for</th></tr></thead><tbody>'
                '<tr><td>School and competitive-exam coaching</td><td>Fees, batch dates, timings, online or offline</td><td>Class, target exam, preferred batch</td><td>Concession requests, a parent who wants to talk</td></tr>'
                '<tr><td>Test prep such as IELTS, GRE or GMAT</td><td>Fees, duration, next batch, mock tests</td><td>Target score, exam date, weekday or weekend</td><td>Study-plan advice</td></tr>'
                '<tr><td>Study abroad</td><td>Countries, intakes, tests required, how counselling works</td><td>Course level, preferred country, intake, budget range</td><td>Shortlisting, scholarships, visa and loan questions</td></tr>'
                '</tbody></table>',
                'The agent books the demo class or the counselling call and sends the reminders. It is set up never to tell a student that a score, a selection, an admission or a visa is assured. Those conversations belong to your counsellors.',
            ]),
            ('How do follow-ups work through an admission season?', [
                'Admissions are decided over weeks. A parent says "after the board exams", and a student wants to see a mock-test result first. Each of those gets a dated follow-up in your CRM, a simple system that tracks every enquiry, and students who opted in get one reminder before the batch starts or the intake closes. Reminders state the real date. We do not send "only 3 seats left" messages unless that is the true count.',
                'WhatsApp costs, as on 15 December 2026: your replies in the 24 hours after a student messages you are service messages, free for the first 1,000 a month on each number and ₹0.115 after that. A reminder sent later is a template: ₹0.115 for a utility message such as a demo reminder, and ₹0.8631 for a marketing message such as a new-batch announcement.',
                'Example: 500 demo reminders × ₹0.115 = ₹57.50, and a new-batch message to 3,000 opted-in students × ₹0.8631 = ₹2,589.30, before taxes and your WhatsApp provider\'s fee. The full rate card is in our <a href="/guides/whatsapp-business-api-pricing-india">WhatsApp Business API pricing guide</a>.',
            ]),
            ('How should a coaching institute or consultant budget for ads?', [
                'Decide what you can pay for the result, then give Meta enough budget to learn. The formula in our <a href="/guides/meta-ads-budget-india">Meta ads budget guide</a> is target cost per result × 50 ÷ 7 a day. Example: if you can pay ₹300 for a demo-class lead, ₹300 × 50 ÷ 7 is about ₹2,100 a day, or about ₹64,000 over 30 days, before 18% GST. The ₹300 is an illustration. Your real cost depends on the course, the fee, the city and the season.',
                'Judge the ads on cost per attended demo or completed counselling call, which needs every lead followed to its outcome. Ad spend is paid by you directly to Meta or Google. The content that works before an enquiry is the useful kind: a teacher explaining one concept in 60 seconds, an exam-date explainer, a week inside a batch, an intake calendar or a document checklist for one country.',
            ]),
            ('How do you keep ads within the coaching advertisement guidelines?', [
                'The Central Consumer Protection Authority issued the Guidelines for Prevention of Misleading Advertisement in Coaching Sector, 2024 on 13 November 2024 (<a href="https://www.pib.gov.in/PressReleasePage.aspx?PRID=2073013" rel="noopener" target="_blank">Press Information Bureau release</a>). They cover everyone engaged in coaching, and endorsers as well.',
                "Every claim in an ad, a reel or a landing page is checked against your records before it goes out. A result is used only with the student's written consent taken after the result, with the name, rank and course details shown. Fees and refund terms appear as they are. No guaranteed selection, rank, marks, admission or visa, and no invented deadlines.",
            ]),
            ('How is this different from hiring an agency or more counsellors?', [
                "An agency retainer mostly pays for people's hours, and admission season needs many of them at once. Here the agents do the hours-heavy part: first replies, the same ten answers, bookings, reminders, follow-ups and the weekly numbers. Counsellors spend their time on the students who need a conversation. The same scope needs fewer paid hours, and the first reply takes the same few seconds in results week as in a quiet month.",
                'You get a written quote after a free 20-minute call, which you can compare line by line with an agency retainer or the cost of two more counsellors for the season. The plan runs month to month.',
            ]),
        ],
        rules=dict(
            title='What a coaching advertisement may and may not say',
            intro="This is how we apply the Central Consumer Protection Authority's coaching guidelines of 13 November 2024, as on 15 December 2026.",
            allowed=[
                'True statements about courses, duration, faculty qualifications, fees and refund policy',
                "A successful student's name, photo or testimonial, with written consent taken after the result",
                "The student's name, rank and course details shown with the photo, and whether the student paid for the course",
                'Disclaimers shown prominently, in the same font size as other important details',
            ],
            avoid=[
                'Guaranteed selection, rank, marks, admission, promotion or job',
                'False or inflated selection rates and success stories',
                'Consent for future testimonials taken at enrolment',
                'False urgency, such as "limited seats" when that is not true',
                'For study abroad, by our own standard: any promise of a visa, an admission or a scholarship',
            ],
            note='A violation is treated as a contravention of the Consumer Protection Act, 2019. The guidelines describe a coaching centre as one that coaches more than fifty students, and their definition of coaching leaves out counselling. We apply the same standard to every client, large or small. This is a summary for planning, not legal advice.',
        ),
        faqs=[
            ('Which company does lead generation for study-abroad consultants and coaching institutes in India?', ['Nxtlvl Social, an AI startup in New Delhi (Nxtlvl AI Private Limited), runs enquiry handling and marketing for coaching institutes, test-prep centres and study-abroad consultants in Delhi NCR and across India: instant WhatsApp and Instagram replies, demo-class and counselling bookings, dated follow-ups, content and ads, on a monthly plan.']),
            ('Will the AI promise results, admissions or visas?', ['No. It answers from approved facts such as fees, dates and eligibility. It is set up never to say that a score, rank, selection, admission or visa is assured, and those questions go to a counsellor.']),
            ("Can we use our toppers' photos and results in ads?", ["Only with the student's written consent taken after the result, and with the name, rank and course details shown alongside, as the Central Consumer Protection Authority's coaching guidelines of 13 November 2024 require. We check each result against your records before it is used."]),
            ('Do the coaching advertisement guidelines apply to study-abroad consultants?', ['The guidelines define coaching as academic support, tuition and similar teaching, and leave out counselling. Test-prep classes appear to fall inside that definition, and pure admission counselling may not. The Consumer Protection Act, 2019 bars misleading advertisements by any business, so we apply one standard to both: no promised visas, admissions or scholarships. This is not legal advice.']),
            ('Does it reply to parents, and in Hindi or Hinglish?', ['Yes. It replies in English or Hinglish, matching how the student or parent writes. A parent who wants to speak to someone gets a call booked with a counsellor.']),
            ('What does it cost?', ['It depends on the scope: enquiry handling only, or content and ads as well. You get a written quote after a free 20-minute call. Because the agents do the hours-heavy work, the same scope needs fewer paid hours than a team doing everything by hand, and you can compare the quote line by line with any agency.']),
        ],
        guides=['meta-ads-budget-india', 'whatsapp-business-api-pricing-india', 'agency-vs-in-house-vs-ai-team'],
        services=['/ai-automation', '/ai-marketing', '/creative-studio'],
        need='automation',
        audience='Coaching institutes, test-prep centres and study-abroad consultants',
        close_title='Ready before the next admission season?',
        close_sub='Book a free 20-minute call. Tell us your courses, your enquiry sources and your busiest weeks, and we will map the replies, the bookings and the follow-ups.',
        updated='2026-12-15',
    ),
]
