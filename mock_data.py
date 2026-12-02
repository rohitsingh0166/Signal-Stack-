"""
Mock data and state structures for Signal Stack: Company Intelligence & Executive Briefing Engine.
Provides realistic datasets for MeetUniversity (EdTech/Study Abroad), Zerodha, and Postman.
"""

from datetime import datetime, timedelta

COMPANIES = {
    "MeetUniversity (EdTech/Study Abroad)": {
        "name": "MeetUniversity",
        "industry": "EdTech / Global Study Abroad AI Advisory",
        "website": "https://meetuniversity.com",
        "stage": "Growth / Series A",
        "headquarters": "Noida & London",
        "primary_icp": "Undergraduate and Masters aspirants in India & SEA targeting top 200 global universities.",
        "key_competitors": ["LeapScholar", "LeverageEdu", "ApplyBoard", "IDP Global"],
    },
    "Zerodha (FinTech)": {
        "name": "Zerodha",
        "industry": "FinTech / Retail Broking & Wealth Management",
        "website": "https://zerodha.com",
        "stage": "Bootstrapped / Profitable",
        "headquarters": "Bengaluru, India",
        "primary_icp": "Retail self-directed investors and active algorithmic traders across India.",
        "key_competitors": ["Groww", "AngelOne", "Upstox", "Dhan"],
    },
    "Postman (DevTools)": {
        "name": "Postman",
        "industry": "DevTools / API Collaboration & Governance",
        "website": "https://postman.com",
        "stage": "Growth / Series D",
        "headquarters": "San Francisco & Bengaluru",
        "primary_icp": "Software engineers, API architects, and enterprise platform engineering teams.",
        "key_competitors": ["Insomnia (Kong)", "Hoppscotch", "Swagger/SmartBear", "Bruno"],
    }
}

# 10-Question Adaptive Interview Questions and prefilled answers for MeetUniversity
INTERVIEW_QUESTIONS = [
    {
        "id": 1,
        "category": "ICP & Core Value Prop",
        "question": "What is the primary ICP (Ideal Customer Profile) that generates 80% of your customer lifetime value?",
        "hint": "Specify target degree levels, parental household income tiers, and geographic distribution.",
        "sample_answer": "Tier-2 and Tier-3 Indian engineering and commerce graduates (21-25 yrs) pursuing STEM Masters in USA, UK, and Germany. Household income 12L-30L INR looking for end-to-end guidance from GRE/IELTS prep to visa & education loans.",
        "facts": [
            "Primary cohort: 21-25 year old Tier-2/3 Indian graduates",
            "Top destinations: USA (42%), UK (28%), Germany (18%)",
            "Target parental income tier: ₹12L - ₹30L per annum"
        ],
        "assumptions": [
            "Assumes Tier-2 students have higher willingness to pay for comprehensive visa packaging than Tier-1 graduates.",
            "Assumes STEM visa extensions remain stable across key markets."
        ]
    },
    {
        "id": 2,
        "category": "Acquisition & CAC",
        "question": "Which acquisition channels are currently scaling, and what is your blended customer acquisition cost (CAC)?",
        "hint": "Include paid search, institutional college tie-ups, campus ambassadors, or organic SEO.",
        "sample_answer": "Blended CAC is approximately ₹14,500. Campus ambassador networks in 85 engineering colleges drive 45% of enrollments at 4x lower CAC than Google/Meta ads. Meta CPA has inflated by 28% over the past 6 months.",
        "facts": [
            "Current blended CAC stands at ₹14,500",
            "Campus ambassador network operates across 85 engineering colleges",
            "College partner channel drives 45% of overall enrollments"
        ],
        "assumptions": [
            "Campus ambassadors will maintain retention without higher incentive structures in FY26.",
            "Organic SEO conversion rates will absorb the rising paid social CPA."
        ]
    },
    {
        "id": 3,
        "category": "Competitive Moat",
        "question": "How do you defend your pipeline against heavily funded aggregators like LeapScholar and LeverageEdu?",
        "hint": "Highlight proprietary counselor AI tech, institutional university partnerships, or fintech financing integrations.",
        "sample_answer": "We don't try to outspend them on performance marketing. Our moat is direct university sub-agent representation with 320+ verified admissions departments and an AI copilot that cuts SOP review latency from 5 days to 20 minutes.",
        "facts": [
            "Direct contracts with 320+ university admissions offices",
            "Proprietary AI SOP analysis tool operates at <20 min turnaround",
            "Zero dependency on celebrity brand endorsements compared to competitors"
        ],
        "assumptions": [
            "Admissions offices value sub-agent counselor quality over LeapScholar's sheer applicant volume.",
            "AI SOP feedback matches the acceptance rate of manual human counselors."
        ]
    },
    {
        "id": 4,
        "category": "Regulatory & Macro",
        "question": "What is your vulnerability to recent international student visa caps (e.g., Canada IRCC caps, UK dependent restrictions)?",
        "hint": "Detail revenue exposure per geography and mitigation strategies.",
        "sample_answer": "Canada represents 18% of our applications; we are seeing a 30% drop in inquiries there. To counter this, we opened German and Irish public university desks which saw a 75% quarter-on-quarter surge.",
        "facts": [
            "Canada application revenue exposure is 18%",
            "Inquiries for Canadian colleges dropped 30% post-cap announcement",
            "Germany and Ireland pathways grew 75% QoQ"
        ],
        "assumptions": [
            "German language proficiency requirements will not deter engineering applicants.",
            "European visa appointment waitlists will remain manageable in Q3/Q4."
        ]
    },
    {
        "id": 5,
        "category": "Unit Economics & Monetization",
        "question": "What are your monetization streams beyond university commissions (e.g., student counseling fees, loan commissions, forex, housing)?",
        "hint": "Breakdown revenue share between university payouts vs ancillary fintech products.",
        "sample_answer": "University commission is 62% of revenue (avg $2,200 per enrolled student). Ancillary fintech (education loan origination + forex cards) is 28% with 85% gross margin. Test prep & visa filing fees contribute 10%.",
        "facts": [
            "University commission average payout is $2,200 per enrolled student",
            "Fintech ancillaries generate 28% of revenue with 85% gross margins",
            "Total gross margin blended across all streams is 58%"
        ],
        "assumptions": [
            "NBFC lending partners will maintain loan approval ratios despite tighter RBI student loan provisioning.",
            "Universities will not reduce commission percentages as applicant volumes rebound."
        ]
    },
    {
        "id": 6,
        "category": "Product Roadmap",
        "question": "What are the top 2 product features scheduled for deployment in the next two quarters?",
        "hint": "Focus on AI counselors, automated credential evaluation, or mock visa interview bots.",
        "sample_answer": "1. 'VisaVoice AI' - a real-time conversational agent simulating US F-1 visa consular officer interviews with voice tone and confidence scoring. 2. Automated transcript evaluation with US WES/ECE equivalency calculation.",
        "facts": [
            "VisaVoice AI agent is currently in private beta with 400 students",
            "Credential evaluation engine integrates directly with 18 state university portals",
            "Target launch window: Q3 2026"
        ],
        "assumptions": [
            "Voice AI latency can stay under 400ms for realistic student conversational experience.",
            "US visa officers continue using standard behavioral rubrics that AI can emulate."
        ]
    },
    {
        "id": 7,
        "category": "Retention & Churn",
        "question": "Where does customer drop-off most frequently occur in your funnel, and why?",
        "hint": "Between test scores and application submission, or post-offer letter during financial proof/visa?",
        "sample_answer": "The highest drop-off (42%) happens between offer letter receipt and visa filing. The root cause is collateral requirements for private loans and parents hesitant to pledge property.",
        "facts": [
            "Funnel drop-off peaks at 42% between admission offer and visa filing",
            "Primary reason: lack of non-collateral loan options above ₹40 Lakhs",
            "Student satisfaction score drops when loan sanction takes >21 days"
        ],
        "assumptions": [
            "Expanding co-lending partnerships with international fintechs (e.g. Prodigy, MPower) will recover at least half of the drop-offs.",
            "Parents will accept unsecured loans at 1.5% higher interest rates."
        ]
    },
    {
        "id": 8,
        "category": "Geographic Expansion",
        "question": "Which destination markets are you actively exploring for inbound/outbound expansion?",
        "hint": "Southeast Asia origin students, or European destination campuses.",
        "sample_answer": "Outbound: Expanding student origination to Vietnam and Indonesia where high school study-abroad interest is surging. Destination: France (target: 30,000 Indian students by 2030) and Dubai campus satellites.",
        "facts": [
            "Vietnam study-abroad demand growing at 14% CAGR",
            "France government official bilateral target: 30,000 Indian students by 2030",
            "Dubai branch campuses offer 50% tuition discounts for 2+2 transfer programs"
        ],
        "assumptions": [
            "Vietnamese students respond to the same digital counselor workflows as Indian students.",
            "French visa processing times for English-taught Masters will stay under 15 days."
        ]
    },
    {
        "id": 9,
        "category": "Strategic Alliances",
        "question": "What strategic partnerships are essential to protect your competitive positioning?",
        "hint": "Fintech lenders, test preparation bodies (ETS, IDP), or university pathway providers.",
        "sample_answer": "Exclusive tie-ups with regional engineering universities for joint credit recognition, and an API integration with HDFC Credila and Avanse for instant pre-approved in-principle loan sanction letters.",
        "facts": [
            "API pipeline active with 2 major Indian education NBFCs",
            "MOU signed with 14 Tier-2 universities for integrated final-year study-abroad tracks"
        ],
        "assumptions": [
            "Instant in-principle loan letters increase student enrollment commitment by >30%.",
            "Universities will allow early transcript sharing before final semester exams."
        ]
    },
    {
        "id": 10,
        "category": "Founder's Existential Blindspot",
        "question": "What is the #1 strategic risk or unexpected trend that keeps you awake at night?",
        "hint": "Changes in work-visa rights, direct-to-consumer university portals, or sovereign geopolitical shifts.",
        "sample_answer": "If Western destination countries simultaneously curtail post-study work rights (like UK Graduate Route or US STEM OPT), the core ROI narrative for Indian middle-class parents collapses overnight. We must build alternative pathways (dual-country degrees & remote first year).",
        "facts": [
            "Post-study work rights drive 86% of Indian student destination choices",
            "US STEM OPT currently provides 36 months of employment authorization",
            "UK Graduate Route provides 2 years of unsponsored work rights"
        ],
        "assumptions": [
            "Dual-country (1+1 or 2+2) degrees preserve parent ROI perception even if post-study visas tighten.",
            "Students are willing to spend the first year studying online or at a local hub."
        ]
    }
]

# 24 Sources across 4 Categories for MeetUniversity
SOURCES_DATA = [
    # Category: Customers (6 sources)
    {
        "id": "SRC-001",
        "name": "Reddit r/studyabroad & r/gradadmissions",
        "url": "https://reddit.com/r/studyabroad",
        "category": "Customers",
        "type": "Community / Social Forum",
        "reason": "Direct unvarnished student sentiment on visa queues, counselor complaints, and university shortlist doubts.",
        "status": "Active",
        "latency_ms": 180,
        "noise_ratio": "6.2%",
        "reliability": 98.4,
        "signals_count": 342,
        "frequency": "Hourly"
    },
    {
        "id": "SRC-002",
        "name": "Quora Study Abroad & GRE Discussions",
        "url": "https://quora.com/topic/Study-Abroad",
        "category": "Customers",
        "type": "Q&A Community",
        "reason": "High-intent queries from Tier-2/3 applicants comparing agency fees, scholarship probabilities, and profile evaluations.",
        "status": "Active",
        "latency_ms": 240,
        "noise_ratio": "9.1%",
        "reliability": 96.1,
        "signals_count": 218,
        "frequency": "Every 2 Hours"
    },
    {
        "id": "SRC-003",
        "name": "Trustpilot Agency Reviews Feed",
        "url": "https://trustpilot.com/categories/educational_consultant",
        "category": "Customers",
        "type": "Consumer Reviews",
        "reason": "Monitors customer grievances, refund disputes, and deceptive counselor promises across competitors.",
        "status": "Active",
        "latency_ms": 310,
        "noise_ratio": "3.4%",
        "reliability": 99.2,
        "signals_count": 89,
        "frequency": "Daily"
    },
    {
        "id": "SRC-004",
        "name": "Student Community Discord & Telegram Hubs",
        "url": "https://discord.com/channels/study-abroad-hub",
        "category": "Customers",
        "type": "Real-time Messaging",
        "reason": "Real-time crowdsourced reports of US embassy visa slot openings, 221(g) slips, and flight booking trends.",
        "status": "Active",
        "latency_ms": 95,
        "noise_ratio": "12.0%",
        "reliability": 94.7,
        "signals_count": 520,
        "frequency": "Continuous"
    },
    {
        "id": "SRC-005",
        "name": "G2 Education Consulting & Advisory",
        "url": "https://g2.com/categories/higher-education-consulting",
        "category": "Customers",
        "type": "B2B SaaS / Services Reviews",
        "reason": "Evaluates institutional feedback from university partners on applicant screening and conversion quality.",
        "status": "Degraded",
        "latency_ms": 820,
        "noise_ratio": "4.8%",
        "reliability": 88.5,
        "signals_count": 42,
        "frequency": "Weekly"
    },
    {
        "id": "SRC-006",
        "name": "Google Maps & Search Reviews Aggregator",
        "url": "https://maps.google.com/search/study+abroad+consultants",
        "category": "Customers",
        "type": "Local Business Signals",
        "reason": "Tracks regional branch sentiment in Hyderabad, Pune, Ahmedabad, and Chandigarh.",
        "status": "Active",
        "latency_ms": 290,
        "noise_ratio": "5.6%",
        "reliability": 97.0,
        "signals_count": 164,
        "frequency": "Daily"
    },

    # Category: Competitors (6 sources)
    {
        "id": "SRC-007",
        "name": "LeapScholar Product Releases & PR Wire",
        "url": "https://leapscholar.com/blog",
        "category": "Competitors",
        "type": "Competitor Feed",
        "reason": "Tracks financing products (Leap Finance), new IELTS apps, and aggressive commission pricing structures.",
        "status": "Active",
        "latency_ms": 210,
        "noise_ratio": "4.1%",
        "reliability": 99.0,
        "signals_count": 134,
        "frequency": "Every 4 Hours"
    },
    {
        "id": "SRC-008",
        "name": "LeverageEdu Blog & Press Archive",
        "url": "https://leverageedu.com/blog",
        "category": "Competitors",
        "type": "Competitor Feed",
        "reason": "Monitors 'Fly Finance' loan products, study abroad fairs, and high-volume acquisition campaigns.",
        "status": "Active",
        "latency_ms": 195,
        "noise_ratio": "5.0%",
        "reliability": 98.6,
        "signals_count": 158,
        "frequency": "Every 4 Hours"
    },
    {
        "id": "SRC-009",
        "name": "ApplyBoard Newsroom & Partner Bulletins",
        "url": "https://applyboard.com/blog",
        "category": "Competitors",
        "type": "B2B Marketplace Feed",
        "reason": "Tracks institutional university commission revisions, Canadian recruitment shifts, and agent portal features.",
        "status": "Active",
        "latency_ms": 320,
        "noise_ratio": "3.8%",
        "reliability": 98.9,
        "signals_count": 112,
        "frequency": "Daily"
    },
    {
        "id": "SRC-010",
        "name": "IDP Education ASX Regulatory Filings",
        "url": "https://investors.idp.com",
        "category": "Competitors",
        "type": "Financial Disclosures",
        "reason": "Quarterly student placement numbers, IELTS volumes, country margin trends from the global market incumbent.",
        "status": "Active",
        "latency_ms": 410,
        "noise_ratio": "1.2%",
        "reliability": 99.8,
        "signals_count": 38,
        "frequency": "Weekly"
    },
    {
        "id": "SRC-011",
        "name": "KC Overseas & Edwise Partner Updates",
        "url": "https://kcoverseas.com/news",
        "category": "Competitors",
        "type": "Traditional Agency Watch",
        "reason": "Tracks traditional offline branch expansion, commission wars, and spot admissions tour schedules.",
        "status": "Degraded",
        "latency_ms": 940,
        "noise_ratio": "8.5%",
        "reliability": 84.2,
        "signals_count": 67,
        "frequency": "Daily"
    },
    {
        "id": "SRC-012",
        "name": "AdTech & Performance Marketing Spend Tracker",
        "url": "https://adstransparency.google.com",
        "category": "Competitors",
        "type": "Ad Intelligence",
        "reason": "Monitors competitor creative hooks, discount offers, and targeted keywords on Google Ads and Meta.",
        "status": "Active",
        "latency_ms": 480,
        "noise_ratio": "7.3%",
        "reliability": 96.5,
        "signals_count": 290,
        "frequency": "Daily"
    },

    # Category: Market & Regulatory (6 sources)
    {
        "id": "SRC-013",
        "name": "IRCC Canada Student Permit Directives",
        "url": "https://canada.ca/en/immigration-refugees-citizenship",
        "category": "Market",
        "type": "Government Policy",
        "reason": "Official decrees on provincial attestation letters (PALs), post-graduation work permit (PGWP) eligibility lists.",
        "status": "Active",
        "latency_ms": 310,
        "noise_ratio": "1.5%",
        "reliability": 99.9,
        "signals_count": 86,
        "frequency": "Continuous"
    },
    {
        "id": "SRC-014",
        "name": "UK Home Office Visa & Immigration Bulletins",
        "url": "https://gov.uk/government/organisations/uk-visas-and-immigration",
        "category": "Market",
        "type": "Government Policy",
        "reason": "Monitors MAC Graduate Route reviews, dependent visa bans, salary thresholds, and CAS allocation limits.",
        "status": "Active",
        "latency_ms": 280,
        "noise_ratio": "1.8%",
        "reliability": 99.9,
        "signals_count": 94,
        "frequency": "Continuous"
    },
    {
        "id": "SRC-015",
        "name": "US State Dept Bureau of Consular Affairs",
        "url": "https://travel.state.gov/content/travel/en/us-visas",
        "category": "Market",
        "type": "Government Policy",
        "reason": "F-1 visa appointment availability, SEVIS policy announcements, and refusal rate trends by consulate.",
        "status": "Active",
        "latency_ms": 350,
        "noise_ratio": "2.0%",
        "reliability": 99.7,
        "signals_count": 105,
        "frequency": "Daily"
    },
    {
        "id": "SRC-016",
        "name": "The PIE News & Times Higher Education Policy",
        "url": "https://thepienews.com",
        "category": "Market",
        "type": "Specialized Trade Journal",
        "reason": "High-authority analysis of international student flows, agent compliance rules, and institutional budget shortfalls.",
        "status": "Active",
        "latency_ms": 220,
        "noise_ratio": "3.1%",
        "reliability": 99.4,
        "signals_count": 188,
        "frequency": "Every 3 Hours"
    },
    {
        "id": "SRC-017",
        "name": "Reserve Bank of India (RBI) LRS & Forex Circulars",
        "url": "https://rbi.org.in/scripts/BS_CircularIndexDisplay.aspx",
        "category": "Market",
        "type": "Financial Regulation",
        "reason": "Tax Collected at Source (TCS) on education remittances, Liberalised Remittance Scheme caps, and bank loan guidelines.",
        "status": "Active",
        "latency_ms": 420,
        "noise_ratio": "2.2%",
        "reliability": 99.5,
        "signals_count": 48,
        "frequency": "Daily"
    },
    {
        "id": "SRC-018",
        "name": "DAAD Germany & Campus France Advisories",
        "url": "https://daad.de/en",
        "category": "Market",
        "type": "National Agency",
        "reason": "English-taught degree programs, blocked account deposit minimums, and APS certificate processing times.",
        "status": "Active",
        "latency_ms": 390,
        "noise_ratio": "3.5%",
        "reliability": 98.8,
        "signals_count": 76,
        "frequency": "Daily"
    },

    # Category: Internal Intelligence (6 sources)
    {
        "id": "SRC-019",
        "name": "Salesforce / HubSpot CRM Deal Funnel",
        "url": "internal://crm.meetuniversity.internal/deals",
        "category": "Internal Intelligence",
        "type": "CRM Pipeline",
        "reason": "Lead stage velocity, counselor follow-up bottlenecks, drop-offs by country choice and score profile.",
        "status": "Active",
        "latency_ms": 110,
        "noise_ratio": "0.8%",
        "reliability": 100.0,
        "signals_count": 1240,
        "frequency": "Real-time"
    },
    {
        "id": "SRC-020",
        "name": "Gong / Wingman Counselor Call Audio Transcripts",
        "url": "internal://gong.meetuniversity.internal/conversations",
        "category": "Internal Intelligence",
        "type": "Speech-to-Text Analytics",
        "reason": "Extracts recurring parent objections, competitor fee matching requests, and visa anxiety triggers.",
        "status": "Active",
        "latency_ms": 250,
        "noise_ratio": "2.9%",
        "reliability": 99.1,
        "signals_count": 890,
        "frequency": "Hourly"
    },
    {
        "id": "SRC-021",
        "name": "Zendesk & Freshdesk Student Support Escalations",
        "url": "internal://support.meetuniversity.internal/tickets",
        "category": "Internal Intelligence",
        "type": "Support Ticketing",
        "reason": "Early warning indicators on delayed university offer letters, agent response times, and refund threats.",
        "status": "Active",
        "latency_ms": 140,
        "noise_ratio": "1.4%",
        "reliability": 99.7,
        "signals_count": 412,
        "frequency": "Real-time"
    },
    {
        "id": "SRC-022",
        "name": "WhatsApp Business API Student Advisory Logs",
        "url": "internal://whatsapp.meetuniversity.internal/chats",
        "category": "Internal Intelligence",
        "type": "Chat Analytics",
        "reason": "Direct communication stream where students reveal actual decision factors, parental reservations, and competitor bids.",
        "status": "Active",
        "latency_ms": 160,
        "noise_ratio": "4.2%",
        "reliability": 99.3,
        "signals_count": 2150,
        "frequency": "Real-time"
    },
    {
        "id": "SRC-023",
        "name": "Fintech Loan Desk Pipeline (NBFC Webhooks)",
        "url": "internal://loans.meetuniversity.internal/webhooks",
        "category": "Internal Intelligence",
        "type": "Financial Webhooks",
        "reason": "Real-time loan sanction approval rates, collateral rejections, and disbursement timeline telemetry.",
        "status": "Active",
        "latency_ms": 85,
        "noise_ratio": "0.5%",
        "reliability": 100.0,
        "signals_count": 630,
        "frequency": "Real-time"
    },
    {
        "id": "SRC-024",
        "name": "Google Analytics 4 & Mixpanel Funnel Telemetry",
        "url": "internal://analytics.meetuniversity.internal/events",
        "category": "Internal Intelligence",
        "type": "Product Telemetry",
        "reason": "Drop-off analytics on SOP AI tool usage, university finder clicks, and payment checkout conversions.",
        "status": "Active",
        "latency_ms": 130,
        "noise_ratio": "1.1%",
        "reliability": 99.9,
        "signals_count": 3480,
        "frequency": "Real-time"
    }
]

# Live Signals Feed Items
LIVE_SIGNALS = [
    {
        "id": "SIG-8092",
        "title": "UK Migration Advisory Committee (MAC) Recommends Retaining Graduate Route in Full",
        "category": "Market",
        "source_name": "The PIE News & UK Home Office",
        "source_url": "https://thepienews.com/uk-mac-graduate-route-retained",
        "evidence_quote": "The MAC found no substantial evidence of widespread abuse of the Graduate Route and explicitly recommended retaining the 2-year post-study work visa without alterations to protect university financial sustainability.",
        "business_impact": "High",
        "sentiment": "Positive",
        "timestamp": "12 mins ago",
        "tags": ["UK Visas", "Post-Study Work", "Revenue Protection"],
        "recommended_action": "Immediately launch a proactive email & WhatsApp advisory campaign to all 4,200 UK pipeline leads confirming Graduate Route safety."
    },
    {
        "id": "SIG-8091",
        "title": "LeapScholar Launches ₹250 Crore Direct Fintech Loan Vehicle with Axis & InCred",
        "category": "Competitors",
        "source_name": "Entrackr / LeapScholar Press Wire",
        "source_url": "https://entrackr.com/leapscholar-fintech-fund",
        "evidence_quote": "Leap has structured a ₹250 Cr co-lending facility to offer collateral-free student loans with pre-approval within 15 minutes, bundling it with subsidized counseling for Tier-2 engineering colleges.",
        "business_impact": "High",
        "sentiment": "Negative",
        "timestamp": "47 mins ago",
        "tags": ["Competitor Move", "Fintech Financing", "Pre-approval Moat"],
        "recommended_action": "Fast-track our Avanse / Credila instant in-principle sanction API integration to nullify Leap's 15-minute speed narrative."
    },
    {
        "id": "SIG-8090",
        "title": "Reddit Student Backlash Against 35-Day Visa Processing Delays in Canada",
        "category": "Customers",
        "source_name": "Reddit r/studyabroad & r/ImmigrationCanada",
        "source_url": "https://reddit.com/r/ImmigrationCanada/comments/visa_delay",
        "evidence_quote": "Multiple students report deferring their Fall intake because Provincial Attestation Letters (PALs) took over 6 weeks, causing missed flight deadlines and non-refundable deposit losses.",
        "business_impact": "Medium",
        "sentiment": "Negative",
        "timestamp": "1 hour ago",
        "tags": ["Customer Pain Point", "Canada PAL Delay", "Intake Deferral"],
        "recommended_action": "Offer free dual-application backup to Ireland or New Zealand for all stalled Canadian applicants before July 10."
    },
    {
        "id": "SIG-8089",
        "title": "German Academic Exchange Service (DAAD) Records 32% Influx of Indian STEM Enrollments",
        "category": "Market",
        "source_name": "DAAD Germany Advisories",
        "source_url": "https://daad.de/en/press/indian-stem-influx",
        "evidence_quote": "Total Indian student headcount at German technical universities surpassed 49,000, establishing India as the single largest international student contingent in Germany, driven by zero tuition fees.",
        "business_impact": "High",
        "sentiment": "Positive",
        "timestamp": "2 hours ago",
        "tags": ["Germany Pivot", "STEM Masters", "Zero Tuition"],
        "recommended_action": "Scale German counseling desk by adding 4 dedicated advisors and launching an APS Certificate Express Assistance module."
    },
    {
        "id": "SIG-8088",
        "title": "Internal Sales Call Transcripts Flag Severe Parent Resistance to 11.5% Loan Interest",
        "category": "Internal Intelligence",
        "source_name": "Gong Call Transcripts",
        "source_url": "internal://gong.meetuniversity.internal/conversations/call-8912",
        "evidence_quote": "Over 78 recorded counselor calls this week feature parents directly objecting to floating interest rates above 11.25%, with 31 families stalling visa processing until fixed-rate options are shown.",
        "business_impact": "High",
        "sentiment": "Negative",
        "timestamp": "3 hours ago",
        "tags": ["Loan Resistance", "Sales Bottleneck", "Parent Sentiment"],
        "recommended_action": "Negotiate an exclusive 0.5% subvention discount with our primary NBFC partner for students with GRE >315."
    },
    {
        "id": "SIG-8087",
        "title": "US State Department Opens 125,000 Additional F-1 Visa Interview Slots for India",
        "category": "Market",
        "source_name": "US Embassy New Delhi & State Dept",
        "source_url": "https://travel.state.gov/f1-visa-slots-india",
        "evidence_quote": "US Mission in India announced the opening of a fresh batch of 125,000 student visa appointments across Mumbai, Delhi, Hyderabad, and Chennai to accommodate peak July-August surge.",
        "business_impact": "High",
        "sentiment": "Positive",
        "timestamp": "4 hours ago",
        "tags": ["US Visa Slots", "F-1 Rush", "Embassy Updates"],
        "recommended_action": "Trigger emergency push notifications and automated slot booking reminders across student mobile apps."
    },
    {
        "id": "SIG-8086",
        "title": "LeverageEdu Signs Strategic Direct Recruitment Deal with 15 UK Post-1992 Universities",
        "category": "Competitors",
        "source_name": "LeverageEdu Press Archive",
        "source_url": "https://leverageedu.com/press/uk-recruitment-pact",
        "evidence_quote": "The multi-year pact grants LeverageEdu preferred agent status with guaranteed 48-hour CAS turnarounds and tiered bonuses for student volumes exceeding 1,000 enrollments.",
        "business_impact": "Medium",
        "sentiment": "Neutral",
        "timestamp": "5 hours ago",
        "tags": ["Competitor Agreement", "UK Universities", "CAS Speed"],
        "recommended_action": "Highlight our Russell Group and top-50 global university focus in contrast to post-1992 volume institutions."
    },
    {
        "id": "SIG-8085",
        "title": "Zendesk Tickets Spike: Students Reporting Delays in Bank Forex Card Dispatch",
        "category": "Internal Intelligence",
        "source_name": "Zendesk Student Support",
        "source_url": "internal://support.meetuniversity.internal/tickets/ZEN-4910",
        "evidence_quote": "24 students departing for UK and US in late July opened tickets regarding 10-day delays in physical debit card delivery from our partner bank.",
        "business_impact": "Low",
        "sentiment": "Negative",
        "timestamp": "6 hours ago",
        "tags": ["Operations Friction", "Forex Cards", "Student Support"],
        "recommended_action": "Enable instant digital virtual cards inside the student portal so funds are immediately usable upon international landing."
    },
    {
        "id": "SIG-8084",
        "title": "Australian Universities Double Non-Refundable Enrolment Deposit to Deter Agent Hopping",
        "category": "Market",
        "source_name": "The PIE News / Group of Eight Australia",
        "source_url": "https://thepienews.com/australia-deposit-spike",
        "evidence_quote": "Leading Group of Eight institutions have raised acceptance deposits from AUD 2,000 to AUD 5,000 to combat visa hopping and ensure only high-intent bona fide students confirm enrollment.",
        "business_impact": "Medium",
        "sentiment": "Neutral",
        "timestamp": "7 hours ago",
        "tags": ["Australia G8", "Deposit Hike", "Visa Compliance"],
        "recommended_action": "Update cost estimation calculators on website and prepare financial readiness briefings for Australian applicants."
    },
    {
        "id": "SIG-8083",
        "title": "IDP Education Reports 14% Dip in South Asian Placement Volumes Amid Tighter Western Rules",
        "category": "Competitors",
        "source_name": "IDP Education ASX Filing",
        "source_url": "https://investors.idp.com/announcements/h1-results",
        "evidence_quote": "In its half-year disclosure, IDP noted headwinds in Canadian and Australian visa grant rates, but reported a 22% expansion in ancillary student healthcare and accommodation revenues.",
        "business_impact": "Medium",
        "sentiment": "Neutral",
        "timestamp": "8 hours ago",
        "tags": ["Competitor Financials", "ASX Market Share", "Ancillary Revenue"],
        "recommended_action": "Accelerate our student accommodation and insurance partnerships to mirror IDP's defensive ancillary margin strategy."
    }
]

# Monday Morning Executive Brief Structure & Content
EXECUTIVE_BRIEF = {
    "title": "Executive Intelligence Briefing — Week 23, 2026",
    "company": "MeetUniversity",
    "generated_at": "Monday, June 1, 2026 • 08:00 AM IST",
    "confidentiality": "STRICTLY CONFIDENTIAL • C-SUITE & BOARD DISTRIBUTION ONLY",
    "executive_takeaways": [
        {
            "id": 1,
            "headline": "UK Graduate Route Formally Preserved: 35% Projected Revenue Loss Averted",
            "impact": "CRITICAL POSITIVE",
            "metric": "+35% Pipeline Safety",
            "summary": "MAC review concluded with a formal recommendation to keep the 2-year post-study work visa intact. This eliminates the existential threat hanging over our single largest Q3 revenue generator."
        },
        {
            "id": 2,
            "headline": "LeapScholar Deploys ₹250Cr Fintech Shield: Threatens Counseling Conversions",
            "impact": "HIGH THREAT",
            "metric": "15-Min Pre-Approval",
            "summary": "Competitor's co-lending facility provides instant sanction letters, directly attacking our admission-to-visa funnel where we suffer 42% drop-offs. Counter-integration with NBFCs is now urgent."
        },
        {
            "id": 3,
            "headline": "Continental Europe Surge: German Inquiries Up 75% QoQ as Canada Falters",
            "impact": "STRATEGIC PIVOT",
            "metric": "+75% QoQ Germany",
            "summary": "Tier-2 engineering graduates are actively diverting from Canada to German public universities due to zero tuition and guaranteed 18-month job search visas. Counseling capacity must shift immediately."
        },
        {
            "id": 4,
            "headline": "Meta/Google Paid Acquisition CPA Inflated 28%: Campus Network Outperforms",
            "impact": "EFFICIENCY ALERT",
            "metric": "₹14,500 CAC",
            "summary": "Rising performance ad costs demand reallocating 30% of paid digital budget into expanding our 85-college campus ambassador program, which delivers leads at 4x higher LTV/CAC."
        },
        {
            "id": 5,
            "headline": "US State Dept Drops 125,000 Emergency F-1 Slots: 3-Week Conversion Window",
            "impact": "TIME-SENSITIVE OP",
            "metric": "125k Slots Open",
            "summary": "Fresh interview slot release in Mumbai and Delhi unlocks our stalled US pipeline. We need 100% counselor overtime this week to lock interview dates before slots disappear."
        }
    ],
    "customer_signals": {
        "overall_sentiment": "Guarded Optimism (64% Positive / 26% Anxious / 10% Negative)",
        "unmet_needs": [
            {
                "need": "Non-Collateral Loans > ₹40L for Middle-Class Families",
                "frequency": "Cited in 42% of lost sales calls",
                "sentiment": "High Frustration",
                "evidence": "Parents refuse to mortgage ancestral properties; students walk away if unsecured limits max out at ₹25L."
            },
            {
                "need": "Real-time Visa Interview Simulation",
                "frequency": "71% student interest in survey",
                "sentiment": "Strong Demand",
                "evidence": "Students are terrified of unpredictable US consular rejections under 214(b) and seek mock behavioral drills."
            },
            {
                "need": "Transparent Housing Guarantee in London & Dublin",
                "frequency": "Spike of 340+ tickets in 14 days",
                "sentiment": "Urgent Pain Point",
                "evidence": "Accommodation shortages in the UK and Ireland are causing parents to question university confirmations."
            }
        ]
    },
    "competitor_intelligence": [
        {
            "competitor": "LeapScholar",
            "recent_move": "Launched ₹250Cr NBFC co-lending vehicle with 15-min instant approval + bundled free IELTS prep.",
            "threat_level": "High",
            "counter_strategy": "Accelerate Avanse & Credila API integration to show instant conditional sanction letters within our mobile app."
        },
        {
            "competitor": "LeverageEdu",
            "recent_move": "Signed direct recruitment pact with 15 post-1992 UK universities offering guaranteed 48-hr CAS turnaround.",
            "threat_level": "Medium",
            "counter_strategy": "Double down on our premium Russell Group & US Top 100 narrative rather than competing for mass post-1992 seats."
        },
        {
            "competitor": "ApplyBoard",
            "recent_move": "Discounted platform sub-agent fees in India to 3% to regain ground lost to local Indian competitors.",
            "threat_level": "Moderate",
            "counter_strategy": "Maintain direct institutional relationships; emphasize our proprietary AI counselor copilot that speeds up applications."
        },
        {
            "competitor": "IDP Education",
            "recent_move": "Expanding physical walk-in centers in Tier-3 cities (Warangal, Nashik, Rohtak) backed by IELTS test centers.",
            "threat_level": "Medium",
            "counter_strategy": "Strengthen digital-first campus ambassador nodes in these exact engineering hubs with localized WhatsApp cohorts."
        }
    ],
    "market_intelligence": [
        {
            "region": "United Kingdom",
            "status": "Favorable",
            "policy_update": "MAC review recommends retaining 2-year Graduate Route. No changes to student post-study work authorization.",
            "impact_on_meetuniv": "Protects ~35% of FY26 projected counseling and university payout revenue."
        },
        {
            "region": "Canada (IRCC)",
            "status": "Unfavorable",
            "policy_update": "Provincial Attestation Letter (PAL) caps strictly enforced. Private-public college partnership PGWP access cancelled.",
            "impact_on_meetuniv": "Shifted marketing spend away from Canadian diploma programs to University master degrees and Germany."
        },
        {
            "region": "Germany (DAAD)",
            "status": "High Growth",
            "policy_update": "Skilled Immigration Act liberalized job search permits; 49,000+ Indian students enrolled (record high).",
            "impact_on_meetuniv": "Opportunity to capture 3x enrollment volume; requires scaling APS certificate advisory desk."
        },
        {
            "region": "United States",
            "status": "Positive Surge",
            "policy_update": "Consulates released 125,000 interview slots across India; STEM OPT 3-year work extension remains steady.",
            "impact_on_meetuniv": "High-velocity push to finalize DS-160 forms and book appointment slots for Fall 2026 intake."
        }
    ],
    "opportunities": [
        {
            "id": "OPP-01",
            "priority": "P0",
            "badge_color": "danger",
            "title": "Launch 'Germany Fast-Track' Package with Guaranteed APS Support",
            "potential_value": "₹3.8 Cr incremental revenue in Q3",
            "strategic_rationale": "Massive demand vacuum created by Canada caps. German public universities charge zero tuition, rendering parent loan friction negligible.",
            "action": "Deploy 4 dedicated counselors and bundle APS document verification for ₹19,999."
        },
        {
            "id": "OPP-02",
            "priority": "P1",
            "badge_color": "warning",
            "title": "Embed Instant Loan Pre-Approval via NBFC API Integration",
            "potential_value": "Recovers 22% of stalled admissions",
            "strategic_rationale": "Directly counters LeapScholar's fintech moat and solves our #1 funnel leak between admit and visa.",
            "action": "Complete webhook integration with HDFC Credila and Avanse by June 15."
        },
        {
            "id": "OPP-03",
            "priority": "P2",
            "badge_color": "info",
            "title": "Rollout VisaVoice AI Mock Interview Bot to Public Beta",
            "potential_value": "Drives 35% organic app referral growth",
            "strategic_rationale": "Solves primary student anxiety point (F-1 visa interview fear) and acts as top-of-funnel viral acquisition loop.",
            "action": "Open free tier to all 12,000 enrolled community members."
        }
    ],
    "risks_and_threats": [
        {
            "id": "RSK-01",
            "level": "CRITICAL",
            "risk": "Canada Student Visa Rejections Stalling Revenue Recognition",
            "mitigation": "Immediately reroute at-risk candidates to Ireland and European institutions with active PAL exemptions."
        },
        {
            "id": "RSK-02",
            "level": "HIGH",
            "risk": "Meta Ads CAC Inefficiency Eroding Unit Margins",
            "mitigation": "Cap paid social spend at ₹40L/month; shift ₹15L into campus ambassador referral incentives."
        },
        {
            "id": "RSK-03",
            "level": "MODERATE",
            "risk": "Forex Card Supply Chain Delay Harming Student Trust",
            "mitigation": "Onboard backup digital card provider (Niyo / BookMyForex) with same-day virtual card activation."
        }
    ],
    "recommended_actions": [
        {
            "action": "Launch UK Graduate Route Confirmation Campaign across WhatsApp & Email",
            "owner": "VP Marketing (Neha S.)",
            "deadline": "Tuesday, 2:00 PM IST",
            "status": "In Progress"
        },
        {
            "action": "Finalize Avanse / Credila In-Principle Loan Sanction API Contract",
            "owner": "Head of Partnerships (Arjun K.)",
            "deadline": "Thursday, 5:00 PM IST",
            "status": "Pending Review"
        },
        {
            "action": "Conduct Counselor All-Hands: Reassign 8 Reps to US Visa Slot Sprint",
            "owner": "VP Operations (Rohan M.)",
            "deadline": "Today, 4:00 PM IST",
            "status": "Scheduled"
        },
        {
            "action": "Release VisaVoice AI v1.2 to 1,500 High-Priority US Applicants",
            "owner": "CTO / Head of Product (Vikram R.)",
            "deadline": "Friday, 12:00 PM IST",
            "status": "Testing"
        },
        {
            "action": "Publish 'Study in Germany 2026 Guide' on Organic Channels",
            "owner": "Content Lead (Priya D.)",
            "deadline": "Wednesday, EOD",
            "status": "In Draft"
        }
    ],
    "source_appendix": [
        {
            "citation": "[1] UK Home Office / MAC Graduate Route Rapid Review 2024-2026",
            "url": "https://gov.uk/government/organisations/uk-visas-and-immigration",
            "verification": "Official Government Release",
            "status": "Verified",
            "signals_referenced": 4
        },
        {
            "citation": "[2] Entrackr / Leap Finance ₹250Cr Credit Facility Disclosure",
            "url": "https://entrackr.com/leapscholar-fintech-fund",
            "verification": "Corporate Filing / Press Wire",
            "status": "Verified",
            "signals_referenced": 2
        },
        {
            "citation": "[3] DAAD Germany Official Enrollment Statistics 2025/2026",
            "url": "https://daad.de/en/press/indian-stem-influx",
            "verification": "National Agency Data",
            "status": "Verified",
            "signals_referenced": 3
        },
        {
            "citation": "[4] US Department of State Bureau of Consular Affairs Appointment Bulletin",
            "url": "https://travel.state.gov/f1-visa-slots-india",
            "verification": "Diplomatic Mission Feed",
            "status": "Verified",
            "signals_referenced": 5
        },
        {
            "citation": "[5] Gong Speech Analytics: 890 Internal Counselor Recordings",
            "url": "internal://gong.meetuniversity.internal/conversations",
            "verification": "Internal Telemetry",
            "status": "Verified",
            "signals_referenced": 78
        }
    ]
}

# Scheduler & Health Audit Data
AUDIT_DATA = {
    "cron_expression": "0 8 * * 1",
    "schedule_human": "Every Monday at 08:00 AM IST",
    "status": "Active & Healthy",
    "next_run": "Monday, June 8, 2026 • 08:00:00 AM IST",
    "last_run": "Monday, June 1, 2026 • 08:00:04 AM IST (Finished in 4.2s)",
    "timezone": "Asia/Kolkata (IST, UTC+05:30)",
    "system_health": {
        "overall_uptime": 99.85,
        "active_sources": 22,
        "degraded_sources": 2,
        "broken_links": 0,
        "avg_noise_ratio": 4.8,
        "api_connectivity": "Connected (Latency 42ms)",
        "sqlite_db": "Healthy (WAL Mode, 34.2 MB, 18,490 Records)",
        "scheduler_status": "Running (APScheduler v3.10.4, 0 Queued, 1 Scheduled)"
    },
    "history": [
        {"run_id": "RUN-20260601-0800", "date": "2026-06-01 08:00 AM", "signals_crawled": 1420, "sources_queried": 24, "status": "Success", "duration": "4.2s"},
        {"run_id": "RUN-20260525-0800", "date": "2026-05-25 08:00 AM", "signals_crawled": 1385, "sources_queried": 24, "status": "Success", "duration": "4.6s"},
        {"run_id": "RUN-20260518-0800", "date": "2026-05-18 08:00 AM", "signals_crawled": 1290, "sources_queried": 24, "status": "Success", "duration": "5.1s"},
        {"run_id": "RUN-20260511-0800", "date": "2026-05-11 08:00 AM", "signals_crawled": 1410, "sources_queried": 23, "status": "Warning (1 Retry)", "duration": "8.4s"},
        {"run_id": "RUN-20260504-0800", "date": "2026-05-04 08:00 AM", "signals_crawled": 1245, "sources_queried": 24, "status": "Success", "duration": "4.0s"}
    ]
}
