from datetime import datetime, timezone

# Comprehensive current affairs data for 2025 and January 2026
current_affairs_data = [
    # January 2025
    {
        "id": "2025_1_budget_2025_announced",
        "title": "Union Budget 2025 Announced",
        "short_description": "The Finance Minister presented the Union Budget 2025 with key allocations for infrastructure, healthcare, and education. Major tax reforms announced for middle class with new income tax slabs.",
        "date": "2025-01-15",
        "month": 1,
        "year": 2025,
        "region_id": "india",
        "category_id": "economy",
        "importance": "High",
        "source": "PIB"
    },
    {
        "id": "2025_1_rajasthan_solar_project",
        "title": "Rajasthan Launches Mega Solar Project",
        "short_description": "Rajasthan government inaugurated a 500 MW solar power plant in Jaisalmer district, aiming to increase renewable energy capacity and reduce carbon footprint.",
        "date": "2025-01-20",
        "month": 1,
        "year": 2025,
        "region_id": "rajasthan",
        "category_id": "environment",
        "importance": "High",
        "source": "State Government"
    },
    {
        "id": "2025_1_ram_mandir_tourism",
        "title": "Ayodhya Records Record Tourist Footfall",
        "short_description": "Ayodhya witnesses unprecedented tourist influx post Ram Mandir consecration, boosting local economy and cultural tourism with over 10 lakh visitors in first month.",
        "date": "2025-01-25",
        "month": 1,
        "year": 2025,
        "region_id": "uttar_pradesh",
        "category_id": "culture",
        "importance": "Medium",
        "source": "Tourism Department"
    },
    {
        "id": "2025_1_global_climate_summit",
        "title": "Global Climate Summit 2025 Outcomes",
        "short_description": "World leaders agree on enhanced climate commitments at Davos with focus on carbon neutrality by 2050. India pledges to increase renewable energy to 60% by 2030.",
        "date": "2025-01-28",
        "month": 1,
        "year": 2025,
        "region_id": "global",
        "category_id": "environment",
        "importance": "High",
        "source": "WEF"
    },
    {
        "id": "2025_1_republic_day_chief_guest",
        "title": "Indonesia President Chief Guest for Republic Day 2025",
        "short_description": "Indonesian President attends India's 76th Republic Day celebrations as chief guest, strengthening bilateral ties in Indo-Pacific region.",
        "date": "2025-01-26",
        "month": 1,
        "year": 2025,
        "region_id": "india",
        "category_id": "international_relations",
        "importance": "High",
        "source": "MEA"
    },
    
    # February 2025
    {
        "id": "2025_2_chandrayaan_4_mission",
        "title": "Chandrayaan-4 Mission Approved",
        "short_description": "ISRO's Chandrayaan-4 mission receives cabinet approval with budget allocation of Rs 2,500 crore. Mission aims to bring lunar samples back to Earth by 2027.",
        "date": "2025-02-10",
        "month": 2,
        "year": 2025,
        "region_id": "india",
        "category_id": "science_and_technology",
        "importance": "High",
        "source": "ISRO"
    },
    {
        "id": "2025_2_g20_summit_preparations",
        "title": "India Prepares for G20 Energy Summit",
        "short_description": "India to host G20 Energy Ministers meeting in Mumbai. Focus on clean energy transition, climate finance, and hydrogen economy development.",
        "date": "2025-02-15",
        "month": 2,
        "year": 2025,
        "region_id": "maharashtra",
        "category_id": "international_relations",
        "importance": "Medium",
        "source": "MEA"
    },
    {
        "id": "2025_2_karnataka_ev_policy",
        "title": "Karnataka Announces EV Manufacturing Hub",
        "short_description": "Karnataka government unveils policy to establish state as India's EV manufacturing hub with incentives for battery production units and charging infrastructure.",
        "date": "2025-02-20",
        "month": 2,
        "year": 2025,
        "region_id": "karnataka",
        "category_id": "economy",
        "importance": "High",
        "source": "State Government"
    },
    {
        "id": "2025_2_rajasthan_heritage_festival",
        "title": "Rajasthan Heritage Festival 2025",
        "short_description": "Annual Rajasthan Heritage Festival kicks off in Jaipur showcasing traditional arts, crafts, and folk performances with participation from 15 countries.",
        "date": "2025-02-25",
        "month": 2,
        "year": 2025,
        "region_id": "rajasthan",
        "category_id": "culture",
        "importance": "Low",
        "source": "Tourism Department"
    },
    {
        "id": "2025_2_digital_india_act",
        "title": "Digital India Act 2025 Introduced",
        "short_description": "Government introduces Digital India Act replacing IT Act 2000, focusing on data protection, cybersecurity, and platform accountability.",
        "date": "2025-02-18",
        "month": 2,
        "year": 2025,
        "region_id": "india",
        "category_id": "polity",
        "importance": "High",
        "source": "Parliament"
    },
    
    # March 2025
    {
        "id": "2025_3_cricket_world_cup_hosting",
        "title": "India to Host ICC Champions Trophy 2025",
        "short_description": "BCCI confirms venues for ICC Champions Trophy with matches scheduled across major cities including Bangalore, Mumbai, and Kolkata.",
        "date": "2025-03-05",
        "month": 3,
        "year": 2025,
        "region_id": "india",
        "category_id": "sports",
        "importance": "Medium",
        "source": "BCCI"
    },
    {
        "id": "2025_3_up_expressway_inauguration",
        "title": "Ganga Expressway Phase 1 Inaugurated",
        "short_description": "Uttar Pradesh CM inaugurates first phase of Ganga Expressway connecting Meerut to Prayagraj, reducing travel time from 8 hours to 3.5 hours.",
        "date": "2025-03-12",
        "month": 3,
        "year": 2025,
        "region_id": "uttar_pradesh",
        "category_id": "economy",
        "importance": "High",
        "source": "State Government"
    },
    {
        "id": "2025_3_ai_regulation_bill",
        "title": "India Proposes AI Regulation Framework",
        "short_description": "Government introduces Digital India AI Regulation Bill 2025 focusing on ethical AI development, algorithmic accountability, and data privacy standards.",
        "date": "2025-03-18",
        "month": 3,
        "year": 2025,
        "region_id": "india",
        "category_id": "polity",
        "importance": "High",
        "source": "Parliament"
    },
    {
        "id": "2025_3_quantum_computing_breakthrough",
        "title": "Indian Scientists Achieve Quantum Computing Milestone",
        "short_description": "IISc Bangalore researchers develop indigenous quantum processor with 25 qubits, marking significant advancement in quantum technology research.",
        "date": "2025-03-22",
        "month": 3,
        "year": 2025,
        "region_id": "karnataka",
        "category_id": "science_and_technology",
        "importance": "Medium",
        "source": "IISc"
    },
    {
        "id": "2025_3_global_biodiversity_summit",
        "title": "Global Biodiversity Summit in New Delhi",
        "short_description": "India hosts global biodiversity summit with 150+ nations discussing conservation strategies and wildlife protection measures.",
        "date": "2025-03-28",
        "month": 3,
        "year": 2025,
        "region_id": "india",
        "category_id": "environment",
        "importance": "High",
        "source": "Ministry of Environment"
    },
    
    # April 2025
    {
        "id": "2025_4_maharashtra_metro_expansion",
        "title": "Mumbai Metro Phase 3 Operational",
        "short_description": "Mumbai Metro Line 3 (Aqua Line) becomes fully operational connecting Colaba to SEEPZ, reducing commute time significantly across the city.",
        "date": "2025-04-08",
        "month": 4,
        "year": 2025,
        "region_id": "maharashtra",
        "category_id": "economy",
        "importance": "High",
        "source": "MMRDA"
    },
    {
        "id": "2025_4_semiconductor_mission",
        "title": "India's First Semiconductor Fab Groundbreaking",
        "short_description": "Groundbreaking ceremony for India's first semiconductor fabrication plant in Gujarat under India Semiconductor Mission with investment of Rs 91,000 crore.",
        "date": "2025-04-15",
        "month": 4,
        "year": 2025,
        "region_id": "india",
        "category_id": "science_and_technology",
        "importance": "High",
        "source": "PIB"
    },
    {
        "id": "2025_4_ipl_viewership_record",
        "title": "IPL 2025 Sets Viewership Records",
        "short_description": "Indian Premier League Season 18 breaks all viewership records with digital streaming crossing 50 million concurrent viewers.",
        "date": "2025-04-22",
        "month": 4,
        "year": 2025,
        "region_id": "india",
        "category_id": "sports",
        "importance": "Low",
        "source": "BCCI"
    },
    {
        "id": "2025_4_rajasthan_water_conservation",
        "title": "Rajasthan Launches Water Conservation Drive",
        "short_description": "State government launches massive water conservation campaign with rainwater harvesting mandatory for all new constructions.",
        "date": "2025-04-25",
        "month": 4,
        "year": 2025,
        "region_id": "rajasthan",
        "category_id": "environment",
        "importance": "Medium",
        "source": "State Government"
    },
    
    # May 2025
    {
        "id": "2025_5_monsoon_prediction",
        "title": "IMD Predicts Normal Monsoon for 2025",
        "short_description": "India Meteorological Department forecasts normal monsoon with 98% of Long Period Average, beneficial for agriculture sector.",
        "date": "2025-05-10",
        "month": 5,
        "year": 2025,
        "region_id": "india",
        "category_id": "environment",
        "importance": "High",
        "source": "IMD"
    },
    {
        "id": "2025_5_karnataka_startup_policy",
        "title": "Karnataka Unveils New Startup Policy",
        "short_description": "Karnataka government announces startup policy 2025 with Rs 1,000 crore fund to support tech startups and create innovation hubs.",
        "date": "2025-05-18",
        "month": 5,
        "year": 2025,
        "region_id": "karnataka",
        "category_id": "economy",
        "importance": "Medium",
        "source": "State Government"
    },
    {
        "id": "2025_5_indian_hockey_championship",
        "title": "India Wins Asia Cup Hockey Championship",
        "short_description": "Indian men's hockey team clinches Asia Cup 2025 defeating Pakistan 3-2 in thrilling final match held in Jakarta.",
        "date": "2025-05-24",
        "month": 5,
        "year": 2025,
        "region_id": "india",
        "category_id": "sports",
        "importance": "Medium",
        "source": "Hockey India"
    },
    {
        "id": "2025_5_up_industrial_corridor",
        "title": "UP-Delhi Industrial Corridor Approved",
        "short_description": "Cabinet approves UP-Delhi Industrial Corridor project worth Rs 36,000 crore to boost manufacturing and create employment opportunities.",
        "date": "2025-05-29",
        "month": 5,
        "year": 2025,
        "region_id": "uttar_pradesh",
        "category_id": "economy",
        "importance": "High",
        "source": "PIB"
    },
    
    # June 2025
    {
        "id": "2025_6_international_yoga_day",
        "title": "11th International Yoga Day Celebrated Globally",
        "short_description": "International Yoga Day celebrated across 195 countries with record participation. PM Modi leads mass yoga session at Rajpath.",
        "date": "2025-06-21",
        "month": 6,
        "year": 2025,
        "region_id": "india",
        "category_id": "culture",
        "importance": "Medium",
        "source": "Ministry of AYUSH"
    },
    {
        "id": "2025_6_monsoon_arrival",
        "title": "Southwest Monsoon Arrives in Kerala",
        "short_description": "Southwest monsoon hits Kerala coast on June 1, marking onset of annual rainy season crucial for agricultural activities.",
        "date": "2025-06-01",
        "month": 6,
        "year": 2025,
        "region_id": "india",
        "category_id": "environment",
        "importance": "High",
        "source": "IMD"
    },
    {
        "id": "2025_6_railway_modernization",
        "title": "Railways Announce Vande Bharat Expansion",
        "short_description": "Indian Railways announces 100 new Vande Bharat trains connecting tier-2 and tier-3 cities across India by 2026.",
        "date": "2025-06-15",
        "month": 6,
        "year": 2025,
        "region_id": "india",
        "category_id": "economy",
        "importance": "High",
        "source": "Railway Ministry"
    },
    {
        "id": "2025_6_maharashtra_drought_relief",
        "title": "Maharashtra Announces Drought Relief Package",
        "short_description": "State government announces Rs 5,000 crore drought relief package for affected districts in Marathwada and Vidarbha regions.",
        "date": "2025-06-28",
        "month": 6,
        "year": 2025,
        "region_id": "maharashtra",
        "category_id": "economy",
        "importance": "High",
        "source": "State Government"
    },
    
    # July 2025
    {
        "id": "2025_7_education_policy_reforms",
        "title": "NEP 2020 Implementation Review Released",
        "short_description": "Government releases comprehensive review of National Education Policy 2020 implementation showing 75% achievement of milestones.",
        "date": "2025-07-12",
        "month": 7,
        "year": 2025,
        "region_id": "india",
        "category_id": "polity",
        "importance": "High",
        "source": "Education Ministry"
    },
    {
        "id": "2025_7_gaganyaan_test",
        "title": "Gaganyaan Mission Test Flight Successful",
        "short_description": "ISRO successfully conducts third unmanned test flight of Gaganyaan spacecraft, paving way for India's first manned space mission in 2026.",
        "date": "2025-07-20",
        "month": 7,
        "year": 2025,
        "region_id": "india",
        "category_id": "science_and_technology",
        "importance": "High",
        "source": "ISRO"
    },
    {
        "id": "2025_7_rajasthan_tourism_boost",
        "title": "Rajasthan Launches Heritage Circuit Project",
        "short_description": "State launches heritage circuit connecting 25 historical sites with improved connectivity and modern amenities for tourists.",
        "date": "2025-07-25",
        "month": 7,
        "year": 2025,
        "region_id": "rajasthan",
        "category_id": "culture",
        "importance": "Medium",
        "source": "Tourism Department"
    },
    
    # August 2025
    {
        "id": "2025_8_independence_day_78",
        "title": "India Celebrates 78th Independence Day",
        "short_description": "Nation celebrates 78th Independence Day with PM announcing major reforms in governance and emphasis on developed India vision by 2047.",
        "date": "2025-08-15",
        "month": 8,
        "year": 2025,
        "region_id": "india",
        "category_id": "polity",
        "importance": "High",
        "source": "PIB"
    },
    {
        "id": "2025_8_renewable_energy_target",
        "title": "India Achieves 200 GW Renewable Energy Capacity",
        "short_description": "India crosses milestone of 200 GW installed renewable energy capacity, moving closer to 500 GW target by 2030.",
        "date": "2025-08-22",
        "month": 8,
        "year": 2025,
        "region_id": "india",
        "category_id": "environment",
        "importance": "High",
        "source": "Power Ministry"
    },
    {
        "id": "2025_8_karnataka_tech_summit",
        "title": "Bangalore Tech Summit 2025 Attracts Global Giants",
        "short_description": "Bangalore Tech Summit attracts investments worth Rs 50,000 crore with participation from top global tech companies.",
        "date": "2025-08-28",
        "month": 8,
        "year": 2025,
        "region_id": "karnataka",
        "category_id": "economy",
        "importance": "Medium",
        "source": "State Government"
    },
    
    # September 2025
    {
        "id": "2025_9_teacher_day_reforms",
        "title": "New Teacher Training Framework Launched",
        "short_description": "On Teachers' Day, government launches comprehensive teacher training framework with focus on digital pedagogy and skill development.",
        "date": "2025-09-05",
        "month": 9,
        "year": 2025,
        "region_id": "india",
        "category_id": "polity",
        "importance": "Medium",
        "source": "Education Ministry"
    },
    {
        "id": "2025_9_up_defense_corridor",
        "title": "UP Defense Industrial Corridor Progress",
        "short_description": "Defense industrial corridor in UP attracts investments of Rs 20,000 crore with 6 major projects under implementation.",
        "date": "2025-09-15",
        "month": 9,
        "year": 2025,
        "region_id": "uttar_pradesh",
        "category_id": "economy",
        "importance": "High",
        "source": "Defense Ministry"
    },
    {
        "id": "2025_9_cricket_test_series",
        "title": "India Wins Test Series Against Australia",
        "short_description": "Indian cricket team defeats Australia 3-1 in Border-Gavaskar Trophy held in India, retaining the prestigious trophy.",
        "date": "2025-09-25",
        "month": 9,
        "year": 2025,
        "region_id": "india",
        "category_id": "sports",
        "importance": "Medium",
        "source": "BCCI"
    },
    
    # October 2025
    {
        "id": "2025_10_swachh_bharat_anniversary",
        "title": "Swachh Bharat Mission Completes 11 Years",
        "short_description": "Swachh Bharat Mission marks 11 years achieving 100% household toilet coverage and significant improvement in waste management.",
        "date": "2025-10-02",
        "month": 10,
        "year": 2025,
        "region_id": "india",
        "category_id": "environment",
        "importance": "Medium",
        "source": "PIB"
    },
    {
        "id": "2025_10_maharashtra_film_city",
        "title": "Maharashtra Announces New Film City Project",
        "short_description": "State government approves massive film city project near Mumbai to compete with international production facilities.",
        "date": "2025-10-18",
        "month": 10,
        "year": 2025,
        "region_id": "maharashtra",
        "category_id": "culture",
        "importance": "Low",
        "source": "State Government"
    },
    {
        "id": "2025_10_nuclear_energy_expansion",
        "title": "India Approves 10 New Nuclear Power Plants",
        "short_description": "Cabinet approves construction of 10 new nuclear power reactors to add 7,000 MW capacity under clean energy mission.",
        "date": "2025-10-25",
        "month": 10,
        "year": 2025,
        "region_id": "india",
        "category_id": "science_and_technology",
        "importance": "High",
        "source": "Atomic Energy Ministry"
    },
    
    # November 2025
    {
        "id": "2025_11_children_day_initiatives",
        "title": "National Child Rights Policy Launched",
        "short_description": "On Children's Day, government launches comprehensive child rights policy focusing on education, health, and digital safety.",
        "date": "2025-11-14",
        "month": 11,
        "year": 2025,
        "region_id": "india",
        "category_id": "polity",
        "importance": "High",
        "source": "Women and Child Ministry"
    },
    {
        "id": "2025_11_karnataka_biotech_hub",
        "title": "Karnataka Emerges as Biotech Innovation Hub",
        "short_description": "Karnataka attracts biotech investments worth Rs 15,000 crore, establishing itself as India's leading biotech destination.",
        "date": "2025-11-20",
        "month": 11,
        "year": 2025,
        "region_id": "karnataka",
        "category_id": "science_and_technology",
        "importance": "Medium",
        "source": "State Government"
    },
    {
        "id": "2025_11_air_quality_improvement",
        "title": "Delhi Air Quality Shows Significant Improvement",
        "short_description": "NCR air quality index shows 40% improvement compared to previous year due to comprehensive pollution control measures.",
        "date": "2025-11-28",
        "month": 11,
        "year": 2025,
        "region_id": "india",
        "category_id": "environment",
        "importance": "High",
        "source": "CPCB"
    },
    
    # December 2025
    {
        "id": "2025_12_constitution_day",
        "title": "Constitution Day Celebrates 75 Years",
        "short_description": "Nation celebrates 75th anniversary of Constitution adoption with special programs highlighting constitutional values and democratic principles.",
        "date": "2025-11-26",
        "month": 11,
        "year": 2025,
        "region_id": "india",
        "category_id": "polity",
        "importance": "High",
        "source": "Law Ministry"
    },
    {
        "id": "2025_12_up_airport_inauguration",
        "title": "Noida International Airport Inauguration",
        "short_description": "India's largest airport in Jewar, Noida inaugurated with capacity to handle 70 million passengers annually, boosting UP's connectivity.",
        "date": "2025-12-15",
        "month": 12,
        "year": 2025,
        "region_id": "uttar_pradesh",
        "category_id": "economy",
        "importance": "High",
        "source": "Aviation Ministry"
    },
    {
        "id": "2025_12_rajasthan_camel_festival",
        "title": "International Camel Festival in Bikaner",
        "short_description": "Bikaner hosts international camel festival showcasing cultural heritage with participation from 12 countries.",
        "date": "2025-12-20",
        "month": 12,
        "year": 2025,
        "region_id": "rajasthan",
        "category_id": "culture",
        "importance": "Low",
        "source": "Tourism Department"
    },
    {
        "id": "2025_12_digital_payment_milestone",
        "title": "India Crosses 15 Billion Digital Transactions",
        "short_description": "India achieves milestone of 15 billion digital transactions in single month through UPI, cementing position as digital payment leader.",
        "date": "2025-12-28",
        "month": 12,
        "year": 2025,
        "region_id": "india",
        "category_id": "economy",
        "importance": "High",
        "source": "NPCI"
    },
    
    # January 2026
    {
        "id": "2026_1_republic_day_77",
        "title": "India Celebrates 77th Republic Day",
        "short_description": "India celebrates 77th Republic Day with French President as chief guest. Grand parade showcases military might and cultural diversity.",
        "date": "2026-01-26",
        "month": 1,
        "year": 2026,
        "region_id": "india",
        "category_id": "polity",
        "importance": "High",
        "source": "PIB"
    },
    {
        "id": "2026_1_budget_session_starts",
        "title": "Parliament Budget Session Commences",
        "short_description": "Parliament's Budget Session begins with President's address outlining government's agenda and priorities for fiscal year 2026-27.",
        "date": "2026-01-31",
        "month": 1,
        "year": 2026,
        "region_id": "india",
        "category_id": "polity",
        "importance": "High",
        "source": "Parliament"
    },
    {
        "id": "2026_1_space_startup_policy",
        "title": "India Unveils Space Startup Policy 2026",
        "short_description": "ISRO announces comprehensive space startup policy allowing private sector participation in satellite launches and space exploration.",
        "date": "2026-01-08",
        "month": 1,
        "year": 2026,
        "region_id": "india",
        "category_id": "science_and_technology",
        "importance": "High",
        "source": "ISRO"
    },
    {
        "id": "2026_1_green_hydrogen_mission",
        "title": "National Green Hydrogen Mission Launch",
        "short_description": "Government launches National Green Hydrogen Mission with Rs 19,000 crore outlay to make India global hub for green hydrogen production.",
        "date": "2026-01-10",
        "month": 1,
        "year": 2026,
        "region_id": "india",
        "category_id": "environment",
        "importance": "High",
        "source": "Power Ministry"
    },
    {
        "id": "2026_1_karnataka_ai_policy",
        "title": "Karnataka Launches AI and Robotics Policy",
        "short_description": "Karnataka becomes first state to launch dedicated AI and Robotics policy with aim to create 100 AI startups by 2028.",
        "date": "2026-01-12",
        "month": 1,
        "year": 2026,
        "region_id": "karnataka",
        "category_id": "science_and_technology",
        "importance": "High",
        "source": "State Government"
    },
    {
        "id": "2026_1_maharashtra_port_development",
        "title": "Vadhavan Port Project Gets Environmental Clearance",
        "short_description": "India's largest container port project in Vadhavan, Maharashtra receives final environmental clearance. Expected to handle 23 million TEUs.",
        "date": "2026-01-13",
        "month": 1,
        "year": 2026,
        "region_id": "maharashtra",
        "category_id": "economy",
        "importance": "High",
        "source": "Shipping Ministry"
    }
]
