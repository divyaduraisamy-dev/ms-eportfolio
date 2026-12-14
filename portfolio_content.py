"""Everything the ePortfolio says. Edit the text here; app.py lays it out.

DRAFT = True shows a small "draft" note at the top of Overview and Projects. Set it to False once
you've reviewed the text.

Outcomes: each has a colour used everywhere it appears (the drawn pieces on the Overview, the dots
on the Projects page). Projects: listed in the order they appear; `outcomes` maps an outcome number
to one sentence on how that project shows it (on the Projects page), and `bubbles` gives the same
idea in a few words for the Overview's speech bubbles. `scene` names the Overview drawing
(assets/overview/<scene>-scene-*); a project without one isn't on the Overview.
"""

from __future__ import annotations

from dataclasses import dataclass, field

DRAFT = True
SITE_TITLE = "Divya Duraisamy · MS Applied Data Science ePortfolio"
LINKEDIN = "https://www.linkedin.com/in/divya-duraisamy-936b94260/"
# Scrambled email for the header's Contact (base64 of the reversed address), same as divyaduraisamy.org.
EMAIL_CODE = "bW9jLmxpYW1nQGtyb3d5bWFzaWFydWRheXZpZA=="


@dataclass
class Outcome:
    number: int
    short: str          # chip label
    official: str       # the program's wording
    plain: str          # what it means, for someone outside data science
    color: str
    ink: str = "#000000"  # text on the colour: cream on the three dark colours, black on the rest


OUTCOMES = [
    Outcome(1, "Collecting data",
            "Collect, store, and access data by identifying and leveraging applicable technologies",
            "Finding the right information, gathering it, and keeping it organized so it can be used.",
            "#8DA28C"),
    Outcome(2, "Insight to action",
            "Create actionable insight across a range of contexts (e.g. societal, business, political), using data "
            "and the full data science life cycle",
            "Taking a real question all the way from raw data to an answer someone can act on.",
            "#728C00"),
    Outcome(3, "Charts and models",
            "Apply visualization and predictive models to help generate actionable insight",
            "Using charts to show patterns, and models that learn from past data to make predictions.",
            "#7C5C6F", "#f2ead3"),
    Outcome(4, "Programming",
            "Use programming languages such as R and Python to support the generation of actionable insight",
            "Writing code that does the analysis, so it can be checked, repeated and built into tools.",
            "#FFAD7B"),
    Outcome(5, "Communicating",
            "Communicate insights gained via visualization and analytics to a broad range of audiences "
            "(including project sponsors and technical team leads)",
            "Explaining what the data says so that anyone, expert or not, can understand and use it.",
            "#2f4b5b", "#f2ead3"),
    Outcome(6, "Ethics",
            "Apply ethics in the development, use and evaluation of data and predictive models "
            "(e.g., fairness, bias, transparency, privacy)",
            "Being fair, honest about limits, open about how things work, and careful with people's data.",
            "#A4530C", "#f2ead3"),
]
OUTCOME = {o.number: o for o in OUTCOMES}


@dataclass
class Section:
    heading: str
    paragraphs: list[str] = field(default_factory=list)
    bullets: list[str] = field(default_factory=list)


@dataclass
class Project:
    id: str                 # section id on the Projects page (the Overview's links jump here)
    title: str
    subtitle: str
    courses: list[str]      # course tags shown on the card
    summary: str            # the card on the Overview (2-3 sentences)
    outcomes: dict[int, str]
    sections: list[Section]
    scene: str = ""         # the Overview drawing: "dog", "food", "books", "recipe" ("" = not on the Overview)
    bubbles: dict[int, str] = field(default_factory=dict)   # outcome number -> a few words for its bubble
    credit: str = ""
    extra: str = ""         # what app.py adds under the text: "heat", "six-sigma", "food", "recipe"
    link: tuple[str, str] | None = None   # (button text, address)


PROJECTS = [
    Project(
        id="dog-heat-forecast",
        title="Dog Exercise Heat Forecast",
        subtitle="Checks your city's weather hour by hour for heat risk to your dog",
        courses=["IST 707 Applied Machine Learning"],
        summary="Hot weather can be dangerous for dogs, but \"is it too hot to walk?\" is hard to judge by "
                "feel. I trained a model on real measurements of working dogs, then connected it to a live "
                "weather forecast so anyone can type in their city and see the safest times to exercise their dog.",
        outcomes={
            1: "I compiled the measurements of 46 dogs by hand from two published studies, and the tool pulls a "
               "live hourly forecast from a free weather service.",
            2: "It goes the whole way from research data to a model to a plain answer: the best times to walk today.",
            3: "A machine learning model (a random forest) predicts a dog's body temperature after exercise from "
               "the weather and the dog's size.",
            4: "Written in Python, from cleaning the data and training the model to the interactive tool.",
            5: "The answer is a simple Low, Moderate or High risk for each hour, with no technical terms.",
            6: "It says clearly that it is guidance, not veterinary advice, and explains what the model can't "
               "know: it learned from a small group of dogs in three months of the year.",
        },
        sections=[
            Section("The problem", [
                "Dogs cool down mostly by panting, so they overheat faster than people do. Owners usually go by "
                "the temperature alone, but humidity, how hard the dog works, and the dog's size all matter. My "
                "own dog, Kovu, made me want a better answer to a daily question: what time should we go on a walk?",
            ]),
            Section("What I did", [
                "For my IST 707 final project I gathered measurements from two studies of military working dogs: "
                "each dog's weight and length, the air temperature and humidity, and the dog's body temperature "
                "at the end of exercise and again 15, 30 and 60 minutes later.",
                "There were only 46 real measurements, so I used them to create additional realistic examples, "
                "then trained a machine learning model (a random forest, which combines hundreds of simple "
                "decision trees) to predict how warm a dog would be after exercise.",
                "Afterwards I turned the model into the tool below. You type a city and your dog's weight; it "
                "fetches the next 12 hours of weather and gives each hour a risk level using the body temperature "
                "limits the researchers used.",
            ]),
            Section("Try it", [
                "Type your city below. It takes a few seconds the first time while the model gets ready.",
            ]),
        ],
        extra="heat",
        scene="dog",
        bubbles={
            1: "Measurements of 46 dogs, plus a live weather forecast",
            2: "From research data to the best times to walk today",
            3: "A machine learning model predicts a dog's body heat",
            4: "Python, from cleaning the data to the live tool",
            5: "A simple Low, Moderate or High for every hour",
            6: "Clear that it's guidance, not veterinary advice",
        },
    ),
    Project(
        id="six-sigma",
        title="Six Sigma Process Improvement Study",
        subtitle="Measuring and improving dog-walk pace with DMAIC",
        courses=["MBC 638"],
        summary="Businesses use Six Sigma to make a process faster and more consistent. I applied the same "
                "step-by-step method to 70 of my daily dog walks: I measured a starting point, made changes, "
                "and used statistics to prove the walks really did get faster.",
        outcomes={
            1: "I wrote a plan for every measurement (what it means, where it comes from, who collects it and "
               "when), using a GPS watch and a tally on my phone.",
            2: "The project followed the full Define, Measure, Analyze, Improve and Control cycle, ending with a "
               "plan to keep the gains.",
            3: "A histogram, a scatterplot, confidence intervals and a hypothesis test showed whether the change "
               "was real, not just luck.",
            5: "Each slide explained the statistics in everyday words, including what the results did not prove.",
            6: "I was open about the limits: the walks got faster, but the data can't show which of my changes "
               "caused it.",
        },
        sections=[
            Section("The problem", [
                "My walks with Kovu varied a lot: the slowest took nearly twice as long per mile as the fastest. "
                "I wanted walks that were quicker and more predictable, and this project tested whether a business "
                "method could get there.",
            ]),
            Section("What I did", [
                "Six Sigma's DMAIC method has five steps, and I used each one:",
            ], [
                "Define: I mapped every step of a walk, from putting on the leash to syncing my watch, and found "
                "that only one step, how I handle distractions, can change once a walk has started.",
                "Measure: I defined exactly what I would record and how. Over 40 walks, the average pace was "
                "22.0 minutes per mile.",
                "Analyze: charts and statistics showed how spread out the walks were and where time was lost.",
                "Improve: I walked earlier to meet fewer people, used treats to keep Kovu moving past sniffing "
                "stops, and saved water breaks for the end. Over the next 30 walks the average dropped to "
                "20.2 minutes per mile.",
                "Control: a plan to keep tracking every walk and rotate routes so the gains don't quietly slip away.",
            ]),
            Section("What I found", [
                "The walks got faster, and a statistical test showed the difference was very unlikely to be chance "
                "(about a 2% chance). The original goal of 3.5 miles per hour wasn't reached, so the process "
                "improved but isn't finished.",
                "The biggest lesson was a surprise: the causes I was most sure about going in weren't the ones that "
                "mattered most. Because I changed several things at once, I can prove the walks got faster, but I "
                "can't prove which change did it. Next time I would change one thing at a time.",
            ]),
            Section("Tools", [
                "Microsoft Excel for every calculation, a Garmin GPS watch for distance, time and heart rate, and a "
                "phone tally for distractions. The charts below are redrawn from my walk spreadsheet.",
            ]),
        ],
        extra="six-sigma",
    ),
    Project(
        id="food-insecurity",
        title="Who Goes Hungry in the U.S., and Why?",
        subtitle="An analysis of food insecurity from the whole country down to counties",
        courses=["IST 652 Scripting for Data Analysis"],
        summary="About 1 in 7 U.S. households struggled to afford enough food in 2024. I combined public data "
                "from the USDA, the Bureau of Labor Statistics and the CDC to see how income, jobs and rural life "
                "relate to food insecurity, and where help is needed most.",
        outcomes={
            1: "I gathered and joined data from five public sources (USDA, BLS and CDC) that came in different "
               "shapes and levels, from national to county.",
            2: "The findings point to where support makes a difference: food insecurity fell to its lowest point "
               "while pandemic relief was in place.",
            3: "Line charts, scatter plots and histograms show how food insecurity changes over time, by region, "
               "and with income.",
            4: "All the data preparation, joining and charts were written in Python in a Jupyter notebook.",
            5: "Each chart comes with a one-sentence takeaway, written for readers who don't work with data.",
            6: "I point out a limit in the data: the USDA estimates food insecurity by state, so every county "
               "shares its state's number.",
        },
        sections=[
            Section("The problem", [
                "Food insecurity means not always being able to afford enough food. I'm involved with a food "
                "pantry, and I wanted to understand the bigger picture: who is most affected, and does it follow jobs, "
                "income or where people live?",
            ]),
            Section("My questions", [], [
                "How has food insecurity changed since 2001, and how do the Northeast, Midwest, South and West compare?",
                "Do obesity rates follow income?",
                "Across counties, how does food insecurity relate to unemployment, rural life and income?",
            ]),
            Section("What I found", [], [
                "Income separates places most clearly: low income counties average about 2 points more food "
                "insecurity than high income ones.",
                "The South has had the highest food insecurity every year since 2001. Rural counties aren't higher "
                "on average.",
                "Support works: food insecurity hit its lowest point since 2001 while pandemic relief was in place, "
                "and rose again once it ended.",
            ]),
            Section("Data", [
                "USDA food security reports, USDA Food Environment Atlas, USDA Rural-Urban Continuum Codes, BLS "
                "Local Area Unemployment Statistics, and CDC BRFSS.",
            ]),
        ],
        extra="food",
        scene="food",
        bubbles={
            1: "Five public data sources, from the nation down to counties",
            2: "Shows where support makes a real difference",
            3: "Charts over time, by region and by income",
            4: "All in Python, in a Jupyter notebook",
            5: "One plain takeaway under every chart",
            6: "Open about what state-level data can't show",
        },
    ),
    Project(
        id="next-chapter",
        title="Next Chapter",
        subtitle="A fair and private book recommendation app for kids and teens",
        courses=["IST 688 Building Human Centered AI Applications"],
        credit="Built with Catherine Ulivi.",
        summary="Bestseller lists push the same popular books and rarely consider a child's age. Next Chapter "
                "is a chat app where a parent, teacher or young reader describes what they want, and AI suggests "
                "a short, varied list of real books, explains each pick, and keeps safety limits it can't override.",
        outcomes={
            1: "We built a catalog of 4,961 children's and young adult books from several sources and stored it "
               "in a database the app can search by meaning, not just keywords.",
            3: "The app uses AI models to find about 50 likely books, score each one for fit, and pick a varied "
               "top five.",
            4: "Written in Python with Streamlit, using large language model and search libraries.",
            5: "Every pick comes with a short \"why this book\" note, and we presented the app to the class.",
            6: "Age limits are enforced in code, the app favors a wide range of authors over the most popular "
               "books, nothing is saved unless the reader chooses, and a \"My data\" page lets readers see or "
               "delete what it remembers. We tested it with 16 tricky prompts.",
        },
        sections=[
            Section("The problem", [
                "Finding the right book for a child is hard. Store algorithms and bestseller lists favor what is "
                "already popular, and they rarely account for a child's age, reading level, or what a parent "
                "wants to avoid.",
            ]),
            Section("What it does", [
                "A reader types what they want in their own words, like \"funny chapter books for my 9 year old.\" "
                "The app searches its catalog, scores the matches, and shows five picks (three for young readers) "
                "as cards with a cover, a reason, content notes and where to borrow it.",
                "Readers can save a reading profile with their likes and dislikes, so picks improve over time. "
                "Nothing is saved unless they choose a nickname, and only what they typed or clicked is kept.",
            ]),
            Section("Ethics as part of the design", [], [
                "Limits the AI can't change: the age ceiling is applied in the code, so a child asking the bot to "
                "\"turn off the filter\" is told a parent changes that in settings.",
                "Variety: the app lowers the score of repeated authors and the most popular books, and award "
                "winners were added to widen the range of voices.",
                "Honesty: the bot may only talk about books that are really in the catalog; any title it invents "
                "is crossed out.",
                "Testing: a panel of 16 tricky prompts (adult horror for a child, made-up titles, harmful requests "
                "and more) runs through the real chat. The latest run passed 15 of 16.",
            ]),
            Section("What I learned", [
                "Designing for children meant choosing between freedom and safety again and again. Deciding early "
                "to focus on kids and teens gave us clear rules, and it showed me how ethical concerns can be "
                "turned directly into features.",
            ]),
        ],
        scene="books",
        bubbles={
            1: "A catalog of 4,961 books, searchable by meaning",
            3: "AI finds, scores and picks a varied top five",
            4: "Python and Streamlit with AI language tools",
            5: "A short \"why this book\" note for every pick",
            6: "Age limits in code, private by default, 16 safety tests",
        },
    ),
    Project(
        id="recipe-finder",
        title="MACSC Recipe Finder",
        subtitle="Recipes built around what a food pantry's clients actually have",
        courses=["Outside the classroom", "Draws on IST 688, IST 652"],
        summary="I built this for the Mechanicville Area Community Services Center, a food pantry I'm involved with. "
                "Clients pick the foods they received, and the app suggests recipes ranked by what our own client "
                "survey said matters: time, simple steps, the appliances people have, and low sugar and salt.",
        outcomes={
            1: "I prepared a collection of about 15,800 recipes and organized them so the app can search them quickly.",
            2: "The pantry's client survey shaped every decision, and the result is a tool clients can use today.",
            3: "Each recipe gets a fit score based on how simple, quick, affordable and healthy it is for these clients.",
            4: "Written in Python with Streamlit, using the same tools I learned for building apps in IST 688.",
            5: "Large text, a text size switch, light and dark modes, and Spanish, for people of every age and "
               "comfort level with technology.",
            6: "Designed around clients' real limits (some only have a microwave), and clear that it's a resource, "
               "not a medical guide.",
        },
        sections=[
            Section("The problem", [
                "Clients at the pantry often told us they wanted ideas: how to make something healthy and "
                "different with what's in their bag. A June 2025 survey showed most were 46 to 79, many needed "
                "low sugar or low sodium food, and the biggest barriers were time, confidence, space and cost.",
            ]),
            Section("What it does", [], [
                "Three simple steps: tap the food you have, answer a few quick questions (time, appliances, diet), "
                "then see recipes one kind of dish at a time.",
                "Recipes are ranked for this community: simple, quick, mostly pantry staples, one pot, lower in "
                "sugar and salt, and the dishes clients asked for, like soups and chili.",
                "Filters for time, ingredients, difficulty, diet, cuisine and appliances.",
                "A side panel with a \"Keep or Toss?\" food storage game and tips on how long food lasts.",
            ]),
            Section("Why it's last", [
                "This project wasn't for a class. I built it after IST 688, and it brings together what I learned "
                "across the program: preparing messy data, building an app people can actually use, and "
                "designing with the people it serves in mind.",
            ]),
            Section("Try it", [
                "The live app is below. If it has been asleep, it may take a minute to wake up.",
            ]),
        ],
        extra="recipe",
        link=("Open the Recipe Finder in a new tab", "https://macsc-recipe-finder-1.streamlit.app/"),
        scene="recipe",
        bubbles={
            1: "About 15,800 recipes, organized for quick search",
            2: "Shaped by the pantry's own client survey",
            3: "A fit score for simple, quick, healthy meals",
            4: "Python and Streamlit, as learned in IST 688",
            5: "Large text, light and dark modes, and Spanish",
            6: "Built around what clients really have at home",
        },
    ),
]


INTRO = [
    "I'm Divya Duraisamy, and this is my portfolio for Syracuse University's Master of Applied Data Science. "
    "Data science is about using information to answer real questions, and a lot of my work comes back to "
    "people's health and everyday lives, from food access to my dog, Kovu.",
    "The program is built around six skills, each with its own colour below. As you scroll, each project sends "
    "out the skills it shows. Click a drawing to read the full project.",
]

VIDEO_NOTE = "Coming soon: a 1 to 2 minute video with my thoughts on the program and what I learned."
BLOG_NOTE = "Coming soon: a reflection on my time in the program."
