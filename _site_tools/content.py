# -*- coding: utf-8 -*-
"""All website copy for Danhier & Co. Consultants.

Content rules (from the brief):
- No invented testimonials, case studies, statistics, prices, client names, team credentials or years of
  experience. Unknowns are marked with [PLACEHOLDERS] and listed in the handover notes.
- Healthcare: clinical background informs workflow design; never clinical or medical advice.
- Insurance: vetting = reviewing information against agreed criteria; final claim decisions stay with the insurer.
- Academic support = editing, guidance and tutoring, never writing assessed work.
- Visa, scholarship and credential services: outcomes rest with third parties; rules and fees change,
  so we confirm current rules before quoting.
"""

SITE_URL = "https://[DOMAIN]"
COMPANY = "Danhier & Co. Consultants"
SHORT = "Danhier & Co."
TAGLINE = "Practical expertise where health, technology and policy meet."
PROMISE = ("Digital tools and records that work in real clinics, built by a team that understands "
           "both the clinical and technical side.")
FOUNDED = "2023"
EMAIL = "[EMAIL]"
PHONE_1 = ("[PHONE]", "[PHONE]")
PHONE_2 = ("[WHATSAPP NUMBER]", "[WHATSAPP_DIGITS]")
WHATSAPP = "[WHATSAPP_DIGITS]"          # international format, digits only, e.g. 211XXXXXXXXX
ADDRESS_LINES = ["[STREET ADDRESS]", "Juba, South Sudan"]
ADDRESS_ONE_LINE = "[STREET ADDRESS], Juba, South Sudan"
MAPS_URL = "https://www.google.com/maps/search/?api=1&query=Juba+South+Sudan"
MAPS_EMBED = "https://www.google.com/maps?q=Juba,South+Sudan&output=embed"
LINKEDIN = "[LINKEDIN URL]"
BOOKING_URL = "[BOOKING LINK]"
YEAR = 2026

DELIVERY_NOTE = ("We are based in Juba and also serve clients in Kenya. Most advisory and digital work can be "
                 "delivered remotely to both countries; on-site work is agreed per engagement.")

# ----------------------------------------------------------------------------- services
# Order = order in menus/lists. Lead with S9, S10, S6, S5, S2, S1.
SERVICES = {
    "insurance-case-management-vetting": dict(
        code="S9", icon="magnifying-glass",
        name="Insurance Case Management & Vetting",
        menu_desc="Claims and case review against agreed criteria",
        card="We review claims and case files against criteria you agree with us, flag gaps and keep a clear audit trail. Final decisions stay with the insurer.",
        list_desc="Independent review of claims and case files against criteria agreed with the insurer or scheme: completeness checks, consistency with policy terms and clinical documentation, and clear findings. Final claim decisions always stay with the insurer.",
        title="Insurance Claims Vetting & Case Management",
        meta="Claims vetting and case management support for insurers and health schemes in South Sudan and Kenya. Review against agreed criteria; final decisions stay with the insurer.",
        header="Structured review of claims and case files against criteria you set, with confidentiality built in.",
        h2=("Clear Findings,", "Your Decision"),
        body=("In our work, <strong>vetting means reviewing claim information against criteria agreed with the insurer</strong>: "
              "checking that documentation is complete, consistent with the policy and with the clinical record, and flagging anything that needs a closer look.<br/><br/>"
              "We report what we find in a clear, consistent format. The final decision on every claim stays with the insurer. "
              "Confidentiality is part of every engagement, from how files are shared to how long we keep them."),
        points=[
            ("Agreed criteria first", "We start by agreeing the review criteria, sample size and turnaround with you in writing."),
            ("Completeness checks", "Missing documents, signatures, dates and codes are identified before a claim moves on."),
            ("Consistency review", "Claims are checked against policy terms and the supporting clinical documentation."),
            ("Case management support", "Tracking of open cases, follow-ups with providers and clear status reporting."),
            ("Clear audit trail", "Every finding is recorded so your team can see what was reviewed and why."),
            ("Confidential by design", "Secure file handling, limited access and agreed retention periods."),
        ],
        more=["health-it-bridge", "ai-data-automation"],
        img=("dc-svc-insurance-a", "Analyst reviewing insurance claim files at a desk",
             "dc-svc-insurance-b", "Professional checking documents with a calculator"),
        where=("[CONFIRM]", "[CONFIRM]"),
    ),
    "health-it-bridge": dict(
        code="S10", icon="link",
        name="The Health–IT Bridge",
        menu_desc="Clinical workflows translated into working systems",
        card="We translate between clinicians and developers: workflow mapping, records and forms design, and system requirements that fit real clinics.",
        list_desc="Clinical background informs how we map workflows, design records and forms, and write requirements for health systems, so digital tools fit how care is actually delivered. We do not provide clinical or medical advice.",
        title="Health–IT Consulting: Clinical Workflows, Records & Systems",
        meta="Health–IT consulting in South Sudan and Kenya: clinical workflow mapping, health records and forms design, and system requirements built for real clinics.",
        header="Digital tools and records that work in real clinics, built by a team that understands both the clinical and technical side.",
        h2=("Where Clinical Meets", "Technical"),
        body=("Many health systems fail not because the software is poor, but because it does not match how a clinic actually works. "
              "We sit between clinical teams and technology teams and make sure each understands the other.<br/><br/>"
              "Our clinical background informs workflow and records design. We do not provide clinical or medical advice, "
              "and clinical decisions always remain with qualified health professionals."),
        points=[
            ("Workflow mapping", "We map how patients, records and claims move through your facility today."),
            ("Records and forms design", "Paper and digital forms that capture what is needed, once, in the right order."),
            ("System requirements", "Plain-language requirements that developers can build from and clinicians can sign off."),
            ("Vendor and tool selection", "Independent help comparing options against your needs and budget."),
            ("Staff onboarding", "Practical training and guides so teams actually use the new tools."),
            ("Works on real connections", "Designs that respect low bandwidth, shared devices and power interruptions."),
        ],
        more=["insurance-case-management-vetting", "tech-project-management"],
        img=("dc-svc-healthit-a", "Health worker updating records on a computer",
             "dc-svc-healthit-b", "Nurse using a tablet in a clinic"),
        where=("[CONFIRM]", "[CONFIRM]"),
    ),
    "digital-build-brand-identity": dict(
        code="S6", icon="squares-four",
        name="Digital Build & Brand Identity",
        menu_desc="Websites, web apps and brand identities",
        card="Websites, simple web apps and brand identities designed to load quickly on mobile and low-bandwidth connections.",
        list_desc="Brand identities, websites and simple web apps for clinics, NGOs, schools and small businesses. Mobile-first, fast on low-bandwidth connections, and easy for your team to update.",
        title="Website Design, Web Apps & Brand Identity",
        meta="Website design, simple web apps and brand identity for organisations in South Sudan and Kenya. Mobile-first and built for low-bandwidth connections.",
        header="Brand identities, websites and simple web apps that look professional and load fast on any connection.",
        h2=("Built to Work", "on Every Connection"),
        body=("Your website is often the first place a funder, client or patient checks you out. We design brand identities and build "
              "websites and simple web apps that are clear, credible and quick to load on mobile data.<br/><br/>"
              "We hand over everything you need to run it yourself: files, logins, and a short guide for your team."),
        points=[
            ("Brand identity", "Logo, colours, typography and simple brand guidelines."),
            ("Websites", "Mobile-first sites that load quickly on low-bandwidth connections."),
            ("Simple web apps", "Booking, enquiry and records tools built around your process."),
            ("Enquiry and WhatsApp integration", "Forms, click-to-chat and notifications that reach the right person."),
            ("Search-ready", "Page titles, descriptions and structured data set up from day one."),
            ("Clean handover", "You own the domain, files and accounts, with a short guide for your team."),
        ],
        more=["online-visibility-digital-marketing", "ai-data-automation"],
        img=("dc-svc-digital-a", "Designer working on a website layout at a laptop",
             "dc-svc-digital-b", "Brand design sketches and colour samples on a desk"),
        where=("[CONFIRM]", "[CONFIRM]"),
    ),
    "career-development": dict(
        code="S5", icon="identification-card",
        name="Career Development",
        menu_desc="CVs, LinkedIn, interviews and career guidance",
        card="CVs, LinkedIn profiles, interview preparation and career guidance for students, professionals and expats.",
        list_desc="CV and cover letter writing, LinkedIn profile optimisation, interview preparation and one-to-one career guidance, plus campus career programmes for universities and colleges.",
        title="CV Writing, LinkedIn Profiles & Career Guidance",
        meta="CV writing, LinkedIn profile optimisation, interview preparation and career guidance for students, professionals and expats in South Sudan and Kenya.",
        header="CVs, LinkedIn profiles and interview preparation that help you present your experience clearly.",
        h2=("Present Your Experience", "with Confidence"),
        body=("A clear CV and a strong LinkedIn profile open doors. We help students, graduates, professionals and expats present their "
              "experience honestly and clearly for the roles they want.<br/><br/>"
              "For universities and colleges, we run campus career programmes covering CVs, applications and interview skills. "
              "We do not guarantee job offers: hiring decisions rest with employers."),
        points=[
            ("CV and cover letters", "Clear, honest documents tailored to the roles you are applying for."),
            ("LinkedIn profiles", "Headline, summary and experience sections that recruiters can scan quickly."),
            ("Interview preparation", "Practice questions, feedback and tips for in-person and online interviews."),
            ("Career guidance", "One-to-one sessions to clarify your options and next steps."),
            ("Campus programmes", "Workshops and clinics for students, delivered with your career office."),
            ("Expats and returnees", "Support translating international experience for local and regional employers."),
        ],
        more=["academic-development", "regulatory-compliance-credentials"],
        img=("dc-svc-career-a", "Young professional preparing for a job interview",
             "dc-svc-career-b", "Adviser reviewing a CV with a candidate"),
        where=("[CONFIRM]", "[CONFIRM]"),
    ),
    "organisational-development-proposals": dict(
        code="S2", icon="handshake",
        name="Organisational Development & Proposals",
        menu_desc="Proposals, concept notes and organisational set-up",
        card="Funding proposals, concept notes, policies and procedures, and organisational set-up for NGOs and growing teams.",
        list_desc="Proposal and concept note development, budget narratives, compliance checks against the call, policies and procedures, and organisational set-up for NGOs, associations and growing teams.",
        title="Proposal Writing Support & Organisational Development",
        meta="Funding proposal and concept note support, policies and procedures, and organisational development for NGOs and organisations in South Sudan and Kenya.",
        header="Proposals, policies and systems that help organisations win funding and run well.",
        h2=("Ready for Funders,", "Ready to Deliver"),
        body=("Strong programmes still lose funding when proposals miss requirements or tell the story poorly. We help you structure, "
              "edit and check proposals against the call, and build the policies and systems funders expect to see.<br/><br/>"
              "You stay the author of your proposal: we strengthen it. Funding decisions rest with the funder."),
        points=[
            ("Proposal Desk", "Structure, editing and review of proposals and concept notes against the call."),
            ("Budget narratives", "Clear justification that links activities, outputs and costs."),
            ("Compliance checks", "Eligibility, formatting and annex checklists before you submit."),
            ("Policies and procedures", "Finance, HR, safeguarding and data policies sized for your organisation."),
            ("Organisational set-up", "Governance documents, structures and registration support."),
            ("Reporting templates", "Simple formats for donor reports, logframes and results tracking."),
        ],
        more=["policy-research-legislative-review", "regulatory-compliance-credentials"],
        img=("dc-svc-orgdev-a", "NGO team planning a programme around a table",
             "dc-svc-orgdev-b", "Facilitator leading a proposal workshop"),
        where=("[CONFIRM]", "[CONFIRM]"),
    ),
    "policy-research-legislative-review": dict(
        code="S1", icon="file-text",
        name="Policy Research & Legislative Review",
        menu_desc="Policy briefs, legislative review and research",
        card="Policy briefs, legislative reviews and desk research written in plain English for decision-makers.",
        list_desc="Desk research, policy briefs, legislative and regulatory reviews, and stakeholder consultation summaries, written in plain English for government, NGOs, associations and the private sector.",
        title="Policy Research, Policy Briefs & Legislative Review",
        meta="Policy research, policy briefs and legislative review for government, NGOs and organisations in South Sudan and Kenya, written in plain English.",
        header="Research and analysis that turns complex laws and policies into clear options for decision-makers.",
        h2=("Clear Analysis", "for Better Decisions"),
        body=("Decision-makers need clear, balanced information quickly. We research policy questions, review legislation and regulations, "
              "and summarise what they mean in practice, in plain English.<br/><br/>"
              "Our work is analysis and research, not legal advice. Where legal advice is needed, we will say so and work alongside your counsel."),
        points=[
            ("Policy briefs", "Short, evidence-based briefs with clear options and recommendations."),
            ("Legislative review", "Section-by-section review of bills, acts and regulations, and their practical effects."),
            ("Desk research", "Structured literature and document reviews with sources cited."),
            ("Stakeholder consultation", "Interview guides, consultations and summaries of what we heard."),
            ("Comparative analysis", "How similar issues are handled in the region and beyond."),
            ("Plain English", "Writing that busy readers can understand and act on."),
        ],
        more=["organisational-development-proposals", "regulatory-compliance-credentials"],
        img=("dc-svc-policy-a", "Researcher reading policy documents",
             "dc-svc-policy-b", "Officials in a policy meeting"),
        where=("[CONFIRM]", "[CONFIRM]"),
    ),
    "regulatory-compliance-credentials": dict(
        code="S3", icon="check-circle",
        name="Regulatory Compliance & Credential Services",
        menu_desc="Licensing, registration and credential support",
        card="Help preparing licensing, registration and credential applications, with current requirements confirmed before we quote.",
        list_desc="Support with business and professional registration, licensing, credential verification and visa or pass applications. Requirements and fees change, so we confirm current rules before quoting; outcomes rest with the issuing authority.",
        title="Regulatory Compliance, Licensing & Credential Services",
        meta="Help with registration, licensing, credential verification and visa or pass applications in South Sudan and Kenya. Current requirements confirmed before we quote.",
        header="Paperwork prepared properly the first time, with current requirements checked before you pay.",
        h2=("Requirements Checked,", "Applications Ready"),
        body=("Registration, licensing and credential processes are often slow because applications are incomplete or based on out-of-date rules. "
              "We help you prepare complete applications and keep track of where they stand.<br/><br/>"
              "<strong>Requirements and fees change, so we confirm current rules before we quote.</strong> Decisions and outcomes rest "
              "with the issuing authority, embassy or institution, and we cannot guarantee them."),
        points=[
            ("Requirements check", "We confirm current requirements and fees with the relevant authority before quoting."),
            ("Document preparation", "Checklists, forms and supporting documents prepared and reviewed."),
            ("Credential verification", "Support with verification and attestation of qualifications."),
            ("Visa and pass support", "Help preparing visa, work permit and pass applications (Expat & Visa Desk)."),
            ("Licensing and registration", "Business, facility and professional registrations."),
            ("Status tracking", "Follow-up and clear updates while applications are processed."),
        ],
        more=["career-development", "organisational-development-proposals"],
        img=("dc-svc-compliance-a", "Professional reviewing certificates and documents",
             "dc-svc-compliance-b", "Paperwork and checklist on an office desk"),
        where=("[CONFIRM]", "[CONFIRM]"),
    ),
    "academic-development": dict(
        code="S4", icon="chalkboard-teacher",
        name="Academic Development",
        menu_desc="Editing, guidance and tutoring",
        card="Editing, study guidance and tutoring for students and researchers. We never write assessed work.",
        list_desc="Proofreading and editing, research and study skills guidance, tutoring and scholarship application guidance. Academic support means editing, guidance and tutoring, never writing assessed work.",
        title="Academic Editing, Tutoring & Study Guidance",
        meta="Academic editing, tutoring, study skills and scholarship application guidance for students in South Sudan and Kenya. We never write assessed work.",
        header="Editing, guidance and tutoring that help students do their best work, in their own words.",
        h2=("Your Work,", "Made Stronger"),
        body=("We help students and researchers improve their own work: clearer structure, better referencing, stronger arguments and "
              "more confident study habits.<br/><br/>"
              "<strong>Academic support means editing, guidance and tutoring. We never write assessed work.</strong> For scholarship "
              "applications we guide and review; selection decisions rest with the awarding institution."),
        points=[
            ("Proofreading and editing", "Language, structure and referencing feedback on your own drafts."),
            ("Research guidance", "Help framing research questions, methods and literature reviews."),
            ("Tutoring", "One-to-one or small-group tutoring in agreed subjects."),
            ("Study skills", "Time management, note-taking, exam preparation and academic writing."),
            ("Scholarship guidance", "Reviewing your applications and personal statements against the criteria."),
            ("Integrity first", "Clear rules: we never write assessed work on a student's behalf."),
        ],
        more=["career-development", "policy-research-legislative-review"],
        img=("dc-svc-academic-a", "University students studying together",
             "dc-svc-academic-b", "Tutor guiding a student through notes"),
        where=("[CONFIRM]", "[CONFIRM]"),
    ),
    "online-visibility-digital-marketing": dict(
        code="S7", icon="chart-line-up",
        name="Online Visibility & Digital Marketing",
        menu_desc="Search, social media and Google Business Profile",
        card="Search visibility, Google Business Profile, social media and simple campaigns that bring in the right enquiries.",
        list_desc="Search engine and AI-search readiness, Google Business Profile set-up, social media planning and simple, measurable campaigns for clinics, schools, NGOs and small businesses.",
        title="Digital Marketing, SEO & Social Media",
        meta="Digital marketing for organisations in South Sudan and Kenya: search visibility, Google Business Profile, social media and simple, measurable campaigns.",
        header="Help the right people find you, trust you and get in touch.",
        h2=("Be Found by", "the Right People"),
        body=("Good services still go unnoticed when they are hard to find online. We set up the basics properly, from search and maps "
              "listings to social media, and run simple campaigns you can measure.<br/><br/>"
              "We report honestly on what is working and do not promise rankings or follower numbers."),
        points=[
            ("Search and AI-search readiness", "Clear page titles, descriptions and structured data."),
            ("Google Business Profile", "Set-up and optimisation so you appear on maps and local search."),
            ("Social media planning", "Content calendars and templates your team can keep up."),
            ("Simple campaigns", "Targeted, measurable campaigns with clear budgets."),
            ("WhatsApp Business", "Catalogues, quick replies and labels set up for enquiries."),
            ("Honest reporting", "Monthly summaries of what worked and what to change."),
        ],
        more=["digital-build-brand-identity", "ai-data-automation"],
        img=("dc-svc-marketing-a", "Person managing social media on a phone",
             "dc-svc-marketing-b", "Marketing analytics on a laptop screen"),
        where=("[CONFIRM]", "[CONFIRM]"),
    ),
    "ai-data-automation": dict(
        code="S8", icon="lightning",
        name="AI, Data & Automation",
        menu_desc="Dashboards, automation and practical AI",
        card="Practical automation, dashboards and AI tools that save staff time, with data protection built in.",
        list_desc="AI and automation readiness reviews, workflow automation, dashboards and reporting, and practical, responsible use of AI tools, with data protection considered from the start.",
        title="AI, Data & Workflow Automation",
        meta="Practical AI, data dashboards and workflow automation for organisations in South Sudan and Kenya, with data protection built in.",
        header="Practical automation and data tools that save time, without putting sensitive information at risk.",
        h2=("Less Manual Work,", "Better Information"),
        body=("Many teams lose hours to copying data between spreadsheets, chasing reports and answering the same questions. "
              "We find where automation and AI can help, and where they should not be used.<br/><br/>"
              "Sensitive data, especially health and insurance records, is handled with care: we design for data protection and human review."),
        points=[
            ("Readiness review", "Where AI and automation can help, the risks, and what to do first."),
            ("Workflow automation", "Forms, notifications and data flows that remove repetitive tasks."),
            ("Dashboards", "Simple dashboards that show the numbers your team actually uses."),
            ("Data clean-up", "Tidying and structuring existing spreadsheets and records."),
            ("Responsible AI use", "Guidelines and training for safe, practical use of AI tools."),
            ("Human in the loop", "Important decisions stay with people, not tools."),
        ],
        more=["health-it-bridge", "tech-project-management"],
        img=("dc-svc-ai-a", "Data dashboard displayed on a monitor",
             "dc-svc-ai-b", "Developer working on automation code"),
        where=("[CONFIRM]", "[CONFIRM]"),
    ),
    "tech-project-management": dict(
        code="S11", icon="target",
        name="Technology Project Management & Digital Transformation",
        menu_desc="Planning and delivering technology projects",
        card="Independent project management for technology and digital transformation projects, from requirements to rollout.",
        list_desc="Project planning, requirements, vendor management, rollout and change management for technology projects and digital transformation in health, NGO, government and private-sector settings.",
        title="Technology Project Management & Digital Transformation",
        meta="Technology project management and digital transformation support in South Sudan and Kenya: planning, vendor management, rollout and change management.",
        header="Independent project management that keeps technology projects on scope, on time and actually used.",
        h2=("From Plan", "to Real Use"),
        body=("Technology projects often run late or end up unused because requirements were unclear or staff were not brought along. "
              "We manage projects independently, keeping scope, vendors and people aligned.<br/><br/>"
              "Success is measured by whether the new system is used and improves the work, not just by whether it was installed."),
        points=[
            ("Project planning", "Clear scope, milestones, budget and risks agreed at the start."),
            ("Requirements", "Needs gathered from the people who will use the system."),
            ("Vendor management", "Independent oversight of suppliers, contracts and deliverables."),
            ("Rollout", "Pilots, phased launches and support during go-live."),
            ("Change management", "Training, communication and support so staff adopt new tools."),
            ("Lessons learned", "A short review so the next project goes better."),
        ],
        more=["health-it-bridge", "ai-data-automation"],
        img=("dc-svc-techpm-a", "Team planning a project on a board",
             "dc-svc-techpm-b", "IT team meeting around laptops"),
        where=("[CONFIRM]", "[CONFIRM]"),
    ),
}

# ----------------------------------------------------------------------------- segments (Who We Serve)
SEGMENTS = [
    dict(slug="ngos-humanitarian", name="NGOs & Humanitarian Programmes", priority=True, img="dc-seg-ngos",
         alt="Humanitarian team working with a community",
         summary="Proposals, reporting, data and digital tools for NGOs and humanitarian programmes.",
         intro="NGOs and humanitarian programmes are a priority for us. We help teams win funding, report well and use simple digital tools that work in the field.",
         needs=["Proposals and concept notes that meet the call", "Donor reporting templates and results tracking", "Policies funders expect: finance, HR, safeguarding, data protection",
                "Simple data collection and dashboards", "Health records and claims workflows for health programmes", "Websites and visibility for local organisations"],
         services=["organisational-development-proposals", "ai-data-automation", "health-it-bridge", "policy-research-legislative-review"],
         packages=["proposal-desk", "policy-brief-sprint", "ai-automation-readiness"]),
    dict(slug="healthcare-providers", name="Healthcare Providers", img="dc-seg-healthcare",
         alt="Clinic staff at a reception desk",
         summary="Records, claims workflows and digital set-up for clinics, hospitals and pharmacies.",
         intro="We help clinics, hospitals and pharmacies run smoother records, claims and patient-facing systems. Our clinical background informs workflow design; we never give clinical or medical advice.",
         needs=["Patient records and forms that capture the right information once", "Claims workflows that reduce rejections and delays", "A professional website and enquiry handling",
                "Choosing and rolling out clinic software", "Staff onboarding for new digital tools", "Data protection for patient information"],
         services=["health-it-bridge", "insurance-case-management-vetting", "digital-build-brand-identity", "tech-project-management"],
         packages=["clinic-digital-starter", "health-records-claims-workflow", "ai-automation-readiness"]),
    dict(slug="insurers-health-schemes", name="Insurers & Health Schemes", img="dc-seg-insurers",
         alt="Insurance professional reviewing documents",
         summary="Claims vetting, case management and process design for insurers and health schemes.",
         intro="We support insurers and health schemes with claims vetting against agreed criteria, case management and better claims processes. Final claim decisions always stay with the insurer.",
         needs=["Claims vetting against criteria you agree", "Case management and provider follow-up", "Claims workflow and form design with providers",
                "Data and reporting on claims trends", "Confidential, secure handling of files", "Pilots before larger rollouts"],
         services=["insurance-case-management-vetting", "health-it-bridge", "ai-data-automation", "tech-project-management"],
         packages=["claims-vetting-pilot", "health-records-claims-workflow", "ai-automation-readiness"]),
    dict(slug="education-students", name="Education Institutions & Students", img="dc-seg-education",
         alt="Students in a university classroom",
         summary="Career programmes for campuses and editing, guidance and tutoring for students.",
         intro="We work with universities, colleges and schools on career programmes, and with students on CVs, study skills and academic editing. We never write assessed work.",
         needs=["Campus career programmes and workshops", "CV, LinkedIn and interview preparation", "Academic editing, tutoring and study skills",
                "Scholarship application guidance", "Websites and digital presence for institutions", "Policy and accreditation documentation"],
         services=["career-development", "academic-development", "digital-build-brand-identity", "regulatory-compliance-credentials"],
         packages=["campus-career-programme", "student-success-bundle"]),
    dict(slug="smes-startups", name="SMEs & Startups", img="dc-seg-smes",
         alt="Small business owner working in a shop",
         summary="Launch, brand, website, visibility and automation for small businesses.",
         intro="We help small businesses and startups launch properly and look credible from day one: registration support, brand, website, visibility and simple automation.",
         needs=["Business registration and licensing support", "Logo, brand and website", "Google Business Profile and social media",
                "Simple automation for enquiries and invoicing", "Proposals and pitch documents", "Basic policies and contracts templates"],
         services=["digital-build-brand-identity", "online-visibility-digital-marketing", "regulatory-compliance-credentials", "ai-data-automation"],
         packages=["business-launch-pack", "ai-automation-readiness"]),
    dict(slug="individuals-expats", name="Individuals & Expats", img="dc-seg-individuals",
         alt="Person planning travel with a passport and laptop",
         summary="CVs, careers, credentials and visa or pass application support.",
         intro="We help individuals, expats and returnees with careers, credentials and paperwork. Outcomes of visa and credential applications rest with the issuing authority, and we confirm current rules before quoting.",
         needs=["CV and LinkedIn profile", "Interview preparation and career guidance", "Credential verification and attestation",
                "Visa, work permit and pass application support", "Scholarship application guidance", "Relocation paperwork checklists"],
         services=["career-development", "regulatory-compliance-credentials", "academic-development"],
         packages=["expat-visa-desk", "student-success-bundle"]),
    dict(slug="government", name="Government", img="dc-seg-government",
         alt="Officials in a meeting",
         summary="Policy research, legislative review and digital project support.",
         intro="We support ministries, agencies and county or state bodies with policy research, legislative review and the planning of digital projects.",
         needs=["Policy briefs and research", "Legislative and regulatory review", "Stakeholder consultation summaries",
                "Health information and records projects", "Technology project management", "Plain-English public information"],
         services=["policy-research-legislative-review", "tech-project-management", "health-it-bridge"],
         packages=["policy-brief-sprint", "health-records-claims-workflow"]),
    dict(slug="research-media", name="Research & Media", img="dc-seg-research",
         alt="Researcher taking notes",
         summary="Desk research, briefs and data support for researchers and media.",
         intro="We support researchers, think tanks and media organisations with desk research, policy analysis, data clean-up and clear summaries.",
         needs=["Desk research and literature reviews", "Policy and legislative analysis", "Data clean-up and simple visualisation",
                "Interview guides and consultation summaries", "Editing and proofreading", "Plain-English explainers"],
         services=["policy-research-legislative-review", "ai-data-automation", "academic-development"],
         packages=["policy-brief-sprint"]),
    dict(slug="associations-community", name="Associations & Community Bodies", img="dc-seg-associations",
         alt="Community members meeting together",
         summary="Governance, set-up and digital presence for associations and community groups.",
         intro="We help professional associations, community-based organisations and member groups get set up properly, govern well and communicate with members.",
         needs=["Constitutions and governance documents", "Registration support", "Member communication and simple websites",
                "Proposals for funding", "Basic finance and data policies", "Event and membership tools"],
         services=["organisational-development-proposals", "digital-build-brand-identity", "regulatory-compliance-credentials"],
         packages=["association-starter-kit", "proposal-desk"]),
    dict(slug="fintech-tech", name="Fintech & Tech Firms", img="dc-seg-fintech",
         alt="Person making a mobile payment",
         summary="Compliance, project management and health or insurance domain knowledge for tech firms.",
         intro="We support fintech and technology firms entering health, insurance or regulated markets with domain knowledge, compliance preparation and project management.",
         needs=["Health and insurance workflow knowledge", "Regulatory and licensing preparation", "Requirements and user research",
                "Technology project management", "Policy and market research", "Data protection considerations"],
         services=["tech-project-management", "regulatory-compliance-credentials", "health-it-bridge", "policy-research-legislative-review"],
         packages=["ai-automation-readiness", "health-records-claims-workflow"]),
]

# ----------------------------------------------------------------------------- packages
# type = filter 1 ("Package type"); segments = filter 2 ("Who it's for", first one shown on the card)
PACKAGE_TYPES = ["Fixed scope", "Pilot", "Programme", "Ongoing support"]
PACKAGES = [
    dict(slug="clinic-digital-starter", name="Clinic Digital Starter", type="Fixed scope", segments=["Healthcare providers"],
         services=["health-it-bridge", "digital-build-brand-identity"], form="Clinic Digital Starter",
         summary="A practical digital foundation for a clinic: online presence, enquiry handling and a review of how records move.",
         includes=["Short review of how patient records and enquiries move today", "Simple mobile-first website or landing page", "Google Business Profile and WhatsApp Business set-up",
                   "Enquiry form with notifications", "Recommendations for next steps on records"],
         timeline="[TIMELINE]", price="[PRICE]"),
    dict(slug="claims-vetting-pilot", name="Claims Vetting Pilot", type="Pilot", segments=["Insurers and health schemes"],
         services=["insurance-case-management-vetting"], form="Claims Vetting Pilot",
         summary="A time-limited pilot reviewing a sample of claims against agreed criteria, with a findings report. Final decisions stay with you.",
         includes=["Agreement of review criteria, sample and turnaround", "Review of an agreed sample of claims", "Findings log with a clear audit trail",
                   "Summary report of patterns and gaps", "Confidential file handling and agreed retention"],
         timeline="[TIMELINE]", price="[PRICE]"),
    dict(slug="campus-career-programme", name="Campus Career Programme", type="Programme", segments=["Education institutions and students"],
         services=["career-development"], form="Free campus pilot",
         summary="Career workshops and CV clinics for students, delivered with your career office. A free pilot session is available.",
         includes=["Planning session with your career office", "CV and LinkedIn workshop", "Interview skills session",
                   "Drop-in CV clinic", "Short feedback summary for the institution"],
         timeline="[TIMELINE]", price="Free pilot, then [PRICE]"),
    dict(slug="student-success-bundle", name="Student Success Bundle", type="Fixed scope", segments=["Education institutions and students", "Individuals and expats"],
         services=["academic-development", "career-development"], form="Student Success Bundle",
         summary="Editing, study guidance and career documents for individual students. We never write assessed work.",
         includes=["Study skills session", "Editing feedback on your own draft", "CV and LinkedIn review",
                   "Scholarship application guidance (where relevant)", "Follow-up check-in"],
         timeline="[TIMELINE]", price="[PRICE]"),
    dict(slug="proposal-desk", name="Proposal Desk", type="Fixed scope", segments=["NGOs and humanitarian programmes", "Associations and community bodies"],
         services=["organisational-development-proposals"], form="Proposal Desk",
         summary="Support on a funding proposal or concept note: structure, editing, budget narrative and compliance checks against the call.",
         includes=["Review of the call and eligibility", "Proposal structure and outline", "Editing of your draft",
                   "Budget narrative review", "Final compliance and annex checklist"],
         timeline="[TIMELINE]", price="[PRICE]"),
    dict(slug="policy-brief-sprint", name="Policy Brief Sprint", type="Fixed scope", segments=["Government", "NGOs and humanitarian programmes", "Research and media"],
         services=["policy-research-legislative-review"], form="Policy Brief Sprint",
         summary="A focused, short research sprint resulting in a plain-English policy brief with clear options.",
         includes=["Scoping call to agree the question", "Desk research with sources cited", "Draft brief with options and recommendations",
                   "One round of revisions", "Final brief ready to share"],
         timeline="[TIMELINE]", price="[PRICE]"),
    dict(slug="business-launch-pack", name="Business Launch Pack", type="Fixed scope", segments=["SMEs and startups"],
         services=["digital-build-brand-identity", "online-visibility-digital-marketing", "regulatory-compliance-credentials"], form="Business Launch Pack",
         summary="Brand, website and online basics for a new business, with registration requirements checked.",
         includes=["Logo and simple brand guidelines", "One-page website", "Google Business Profile and social media set-up",
                   "Registration and licensing checklist (current rules confirmed)", "Launch checklist"],
         timeline="[TIMELINE]", price="[PRICE]"),
    dict(slug="association-starter-kit", name="Association Starter Kit", type="Fixed scope", segments=["Associations and community bodies"],
         services=["organisational-development-proposals", "regulatory-compliance-credentials"], form="Association Starter Kit",
         summary="Governance documents, registration support and a simple online presence for a new association.",
         includes=["Constitution or governance document review", "Registration requirements check", "Basic finance and data policies",
                   "Member communication set-up", "Simple web page"],
         timeline="[TIMELINE]", price="[PRICE]"),
    dict(slug="ai-automation-readiness", name="AI & Automation Readiness", type="Fixed scope", segments=["SMEs and startups", "NGOs and humanitarian programmes", "Healthcare providers", "Insurers and health schemes", "Fintech and tech firms"],
         services=["ai-data-automation"], form="AI and Automation Readiness",
         summary="A short review of where automation and AI can save time, the risks, and a practical plan.",
         includes=["Interviews with key staff", "Map of repetitive tasks and data flows", "Risk and data protection check",
                   "Quick wins and a prioritised plan", "Optional pilot of one automation"],
         timeline="[TIMELINE]", price="[PRICE]"),
    dict(slug="expat-visa-desk", name="Expat & Visa Desk", type="Ongoing support", segments=["Individuals and expats"],
         services=["regulatory-compliance-credentials"], form="Visa and Pass request",
         summary="Help preparing visa, work permit and pass applications. Current rules confirmed before quoting; outcomes rest with the authority.",
         includes=["Confirmation of current requirements and fees", "Document checklist", "Form preparation and review",
                   "Submission guidance", "Status follow-up"],
         timeline="Depends on the authority", price="[PRICE]"),
    dict(slug="health-records-claims-workflow", name="Health Records & Claims Workflow Design", type="Fixed scope", segments=["Healthcare providers", "Insurers and health schemes", "Government"],
         services=["health-it-bridge", "insurance-case-management-vetting"], form="Health Records and Claims Workflow",
         summary="Mapping and redesign of how records and claims move between clinic and insurer, with clear requirements for systems.",
         includes=["Workflow mapping with clinical and admin staff", "Records and claims form review", "Redesigned workflow and forms",
                   "System requirements document", "Implementation and training plan"],
         timeline="[TIMELINE]", price="[PRICE]"),
]
PACKAGE_SEGMENTS = ["Healthcare providers", "Insurers and health schemes", "Education institutions and students", "NGOs and humanitarian programmes",
                    "SMEs and startups", "Individuals and expats", "Government", "Research and media", "Associations and community bodies", "Fintech and tech firms"]

SEGMENTS_STRIP = ["Healthcare", "Insurance", "NGOs", "Education", "SMEs", "Government"]

# Contact form topics (segment- and package-tagged enquiries)
ENQUIRY_TOPICS = ["General enquiry", "Proposal Desk", "Claims Vetting Pilot", "Clinic Digital Starter", "CV / LinkedIn order",
                  "Visa and Pass request", "Free campus pilot"] + [p['name'] for p in PACKAGES if p['form'] not in
                  ("Proposal Desk", "Claims Vetting Pilot", "Clinic Digital Starter", "Visa and Pass request", "Free campus pilot")]
