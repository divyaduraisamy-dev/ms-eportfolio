"""Everything the ePortfolio says. Edit the text here; app.py lays it out.

DRAFT = True shows a small "draft" note at the top of Overview, Projects and Blog. It is False now that
the site is final; set it back to True to mark the text as under review again.

Outcomes: each has a colour used everywhere it appears (chips on cards, the drawn pieces on the
Projects page, the bar beside it on the Overview). Projects: listed in the order they appear; `outcomes` maps an
outcome number to one sentence on how that project shows it (that sentence appears on the Projects
page and under the outcome on the Overview).
"""

from __future__ import annotations

from dataclasses import dataclass, field

DRAFT = False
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
    credit: str = ""
    extra: str = ""         # what app.py adds after the write-up: "heat", "food", "recipe" or "examples"
    link: tuple[str, str] | None = None   # (button text, address)
    scene: str = ""         # the project's drawing: assets/scenes/<scene>-scene-* ("dog", "food", "books", "chopped")
    scene_art: bool = True  # False: no drawing on the Projects page (its outcomes still show)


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
    ),
    Project(
        id="food-insecurity",
        title="Who Experiences Food Insecurity in the U.S. and What Plays a Role?",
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
        extra="examples",   # real conversations with the app (next_chapter_examples.py)
        scene="books",
    ),
    Project(
        id="recipe-finder",
        title="MACSC Recipe Finder",
        subtitle="Recipes built around what a food pantry's clients actually have",
        courses=["Outside the classroom", "Draws on IST 688, IST 652"],
        summary="I built this for the Mechanicville Area Community Services Center, a food pantry where I was a New "
                "York State Public Health Fellow running the food assistance program. "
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
            Section("How it came together", [
                "This project was created at my New York State Public Health fellowship at the Mechanicville Area "
                "Community Services Center in December 2025/January of 2026 and I improved the app after taking "
                "IST 688 and learning new simple ways to make the app more accessible, efficient, and usable so "
                "that is the version presented now.",
            ]),
            Section("Try it", [
                "The live app is below. If it has been asleep, it may take a minute to wake up.",
            ]),
        ],
        extra="recipe",
        link=("Open the Recipe Finder in a new tab", "https://macsc-recipe-finder-1.streamlit.app/"),
        scene="chopped",  # chopped fruits and vegetables, beside the Recipe Finder's section of the Blog
        scene_art=False,  # no drawing on the Projects page (Divya removed the bowl-and-can drawing)
    ),
]


INTRO = [
    "I'm Divya Duraisamy, and this is my portfolio for Syracuse University's Master of Applied Data Science. "
    "Data science is about using information to answer real questions, and a lot of my work comes back to "
    "people's health and everyday lives, from food access to my dog, Kovu.",
    "Below are the four projects I chose, followed by the six skills the program is built around and how each "
    "project shows them. Every project has a full write-up on the Projects page.",
]

# The Video page: VIDEO_INTRO above the player, VIDEO_ALT read out by screen readers.
# "Final video for website.mp4" from the Zoom folder, with its first 1.16 s of silent black cut so the player opens
# on the title slide (ffmpeg -ss 1.16, H.264 CRF 18, sound copied as is).
VIDEO_FILE = "assets/video/portfolio-video.mp4"
VIDEO_INTRO = ("A short video with my thoughts on the program and what I learned, and a look at the four "
               "projects in this portfolio.")
VIDEO_ALT = ("Divya presenting slides on the program's six outcomes and the four projects in this portfolio: "
             "the dog heat risk forecast, food insecurity, Next Chapter and the Recipe Finder.")
BLOG_NOTE = "Coming soon: a reflection on my time in the program."


# ---- Blog ------------------------------------------------------------------------------------------
# The Blog page shows BLOG_TITLE and then each BlogSection in order (BLOG_NOTE only while BLOG is empty).
# level 2 = a section, 3 = a part inside one. `drawing` puts a project's drawing beside it (a scene name
# from assets/scenes/: "dog", "food", "books", "chopped"), swaying slowly as it scrolls into view.

@dataclass
class BlogSection:
    heading: str
    paragraphs: list[str]
    level: int = 2
    drawing: str = ""


BLOG_TITLE = "Looking back on the program"

BLOG = [
    BlogSection("Where I started", [
        "It has certainly been interesting being witness to the entire world slowly shift over the course of four "
        "years, and data science has been right in the middle of it. When I started the Master of Applied Data "
        "Science at Syracuse University, I came from biology and public health, without a strong data science "
        "background. I work, and have worked, with public health and hospital data, so I knew data mattered. I just "
        "didn't know yet what working with it well would ask of me.",
        "This post is my look back at the program: what I expected, what I learned, a few projects that shaped me, "
        "and what surprised me. I'll also be honest about how easy it has become to skip the process of learning "
        "altogether.",
    ]),
    BlogSection("What I expected to learn", [
        "Honestly, I expected to learn how to code. When I took IST 652, my second quarter of classes, I was still "
        "not confident in coding environments.",
        "I also expected skills I could bring back to my own work. When I chose the Big Data track, IST 718 Big Data "
        "Analytics and IST 769 Advanced Big Data Management, I honestly didn't know much about big data. My hope was "
        "simply to build skills I could use with public health and hospital data.",
        "At the start of IST 782, I looked at four job postings, from a health policy analyst to a data analyst. "
        "Even though they were in different fields, they were looking for the same core person: someone who can "
        "analyze information, communicate clearly, create useful visualizations, and help others understand what "
        "the data is saying. That list is a pretty good summary of what the program actually taught me, and very "
        "little of it is just code.",
    ]),
    BlogSection("What I learned: the six outcomes", [
        "The program is built around six learning outcomes. Here's what each one means in plain words, and where I "
        "earned it.",
    ]),
    BlogSection("Collecting and organizing data", [
        "Collecting, storing and accessing data means finding the right information, gathering it, and keeping it "
        "organized so it can actually be used. IST 652 was the first time I cleaned an enormous (to me) dataset, "
        "merging public data from the USDA, the Bureau of Labor Statistics and the CDC county by county, and "
        "checking that everything came over accurately. The Big Data track pushed this further. In other words, set "
        "the data up in a way that makes sense, then check that it holds up.",
    ], level=3),
    BlogSection("Turning data into something people can act on", [
        "Creating actionable insight means taking a real question all the way from raw data to an answer someone "
        "can use. My heat forecast is the clearest example: the question started with my own dog and ended with a "
        "tool that tells owners which hours are safer for a walk, because air temperature alone is an inadequate "
        "measure of heat safety. One job posting described the role as being \"a bridge between the data and the "
        "people making decisions,\" and that's how I think about this outcome now.",
    ], level=3),
    BlogSection("Charts and models", [
        "Charts show patterns a table of numbers hides, and a model learns from past data to make a prediction. For "
        "the heat forecast, I trained a random forest, which combines hundreds of simple decision trees, to predict "
        "how warm a dog would be after exercise. My view of charts changed over the program. In IST 652 I used "
        "pretty basic visuals, and only after taking IST 737 did I understand the true potential of the visuals I "
        "could have made.",
    ], level=3),
    BlogSection("Programming", [
        "Writing the analysis as code means it can be checked, repeated and built into tools. I now feel confident "
        "in R, SQL and Python, and I realized that data science languages truly are languages. People develop "
        "quirks that don't change the outcome, almost like a signature, and I prefer to keep my code concise. In "
        "one course we had to correct code written by AI, and half the time it was correct, just written in a way "
        "that was unfamiliar to me. Seeing more variations of code is something I want to keep working on.",
    ], level=3),
    BlogSection("Communicating", [
        "Communicating means explaining insights to everyone from project sponsors to technical team leads. You "
        "need to understand the concepts and also how your audience will understand them. When I reframed my heat "
        "forecast for a portfolio assignment, I realized I needed to focus way less on the actual model and more on "
        "the real world problem it solves. I want my work to make sense to someone with no data background, while "
        "still showing the technical quality to someone who has one.",
    ], level=3),
    BlogSection("Ethics", [
        "Ethics covers fairness, bias, transparency and privacy in how data and models are built and used. In my "
        "projects, a lot of it came down to being honest about limits. My heat forecast learned from only 46 "
        "measurements of working dogs, so it says clearly that it's guidance, not veterinary advice. In the food "
        "insecurity project, the USDA estimates food insecurity by state, so every county shares its state's rate, "
        "and I pointed that out. In Next Chapter, we made the app favor a wide range of authors over the most "
        "popular books, so its recommendations wouldn't just repeat what's already everywhere. I also have a strong "
        "feeling about the ethical use of AI, which I'll come back to later.",
    ], level=3),
    BlogSection("Three projects, and what each one taught me", []),
    BlogSection("A heat forecast for dog walks (IST 707)", [
        "I have a large dog, Kovu, and it's very important for his health that I exercise him every day. As a dog "
        "owner, I noticed there were days I was surprised he seemed unusually tired after what seemed like a "
        "regular walk. Dogs can't sweat to cool themselves down the way we do, and it's hard for owners to tell "
        "when their dog is getting close to heat stress.",
        "For my IST 707 Applied Machine Learning project, I used measurements from a published study of military "
        "working dogs, which tracked their body temperatures before and after exercise in different conditions. "
        "There were only 46 real measurements, so I used them to create more realistic examples, then trained a "
        "model to predict how warm a dog would be after exercise. I connected it to live weather forecasts, so "
        "anyone can type in their city and see which hours are safer for a walk.",
        "This project taught me that the best ideas come from solving personal problems. It also taught me to tell "
        "the story of the problem, not the model. When I first described it, I led with the machine learning. Now "
        "I lead with the question every dog owner asks: what time should we go on a walk?",
    ], level=3, drawing="dog"),
    BlogSection("Who experiences food insecurity in the U.S. and what plays a role? (IST 652)", [
        "At this point in the program, I was trying to make all my final projects something I could relate to "
        "where I was working. This one looked at food insecurity across the United States and how it relates to "
        "unemployment, income, obesity rates, and rural versus urban communities.",
        "A few things stood out. Income separated places most clearly: low income counties averaged about 2 points "
        "more food insecurity than high income counties. The South had the highest rate every year since 2001. And "
        "food insecurity hit its lowest point while pandemic relief was in place, then rose again once it ended.",
        "This was the project where I first learned how much care goes into preparing data, and where my idea of "
        "data science started to change. Projects like this helped me realize that coding is only one piece of the "
        "process.",
    ], level=3, drawing="food"),
    BlogSection("Next Chapter, a book app for kids and teens (IST 688)", [
        "In IST 688 Building Human Centered AI Applications, I built Next Chapter with Catherine Ulivi: a book "
        "recommendation app for kids and teens. A reader describes what they're looking for in their own words, "
        "and the app suggests a short, varied list of real books, with a reason for each pick.",
        "We planned it together, then each built our own version, and they came out completely different. Mine was "
        "heavy on technical details, while Catherine's was a simple chat that was easy to understand, so we "
        "combined her design with the parts of mine that gave readers more control. Catherine finished the code "
        "and documentation, and I put the app on my site and made our presentation.",
        "It showed me how ethical concerns can be turned directly into features, like age limits the AI can't be "
        "talked out of. It also reminded me why teams matter: it's very difficult, I might even say impossible, to "
        "think of every possible scenario where something could go wrong.",
    ], level=3, drawing="books"),
    BlogSection("Outside the classroom: my public health fellowship and a recipe finder", [
        "Not all of my work happened in a class. I was a New York State Public Health Fellow at the Mechanicville "
        "Area Community Services Center (MACSC), a food pantry, where I ran their food assistance program. My "
        "entire task was to shift the pantry to a client-choice model, where individuals can select the exact food "
        "items they would like to try, giving them more autonomy over their food choices. At the time, we were "
        "consistently feeding about 70 to 85 families a week. I also expanded the pantry's recipe library and "
        "introduced additional programming about food preparation.",
        "During my fellowship, in December 2025 and January 2026, I built the MACSC Recipe Finder for the "
        "pantry's clients. After taking IST 688, I improved the app to make it more accessible, efficient and "
        "usable, and that is the version in this portfolio.",
        "Clients at the pantry often told us they wanted ideas: how to make something healthy and different with "
        "what's in their bag. A client survey in June 2025 showed that most clients were 46 to 79, many needed low "
        "sugar or low sodium food, and the biggest barriers to cooking were time, confidence, space and cost. So "
        "the app works in three simple steps. Clients tap the food they received, answer a few quick questions "
        "about time, appliances and diet, and then see recipes ranked by what the survey said matters most to them.",
        "I also wanted it to work for everyone. A digital tool can leave out the people with the least access to "
        "technology, so I made the text large, added a text size switch and light and dark modes, and offered it "
        "in Spanish. It's meant for people of every age and every comfort level with technology.",
        "It also brought the whole program together for me: preparing messy data, building an app people can "
        "actually use, and designing with the people it serves in mind. Working on something real, outside of "
        "class, showed me how much of what I learned carries over beyond data science.",
    ], drawing="chopped"),
    BlogSection("My favorite class", [
        "My favorite class was IST 707 Applied Machine Learning. It had one of the harder learning curves for me, "
        "but I was surprised by how much I learned.",
        "What stood out most was how applicable all the work we were doing was to real life examples and "
        "situations. It's also the class where I built the heat forecast for dog walks, and I was extremely proud "
        "of my final project from that class.",
        "Looking back, it's funny that one of the classes with the hardest learning curve for me is the one I'd "
        "pick as my favorite.",
    ]),
    BlogSection("The best part, and the biggest surprises", [
        "One of the best parts of the program, for me, was the people. Hearing from other students reinforced the "
        "material and gave me different perspectives, and I had many wonderful professors along the way.",
        "As for surprises, there were a few.",
        "The first was how small a piece coding turned out to be. I came in thinking the code was the job. Now I "
        "see it as one step between asking a good question and explaining the answer.",
        "The second was how quickly these concepts apply well beyond data science, including my own work with "
        "public health and hospital data.",
        "The third was that code really is a language. Two people can solve the same problem in completely "
        "different ways, and both can be right. I only noticed my own habits once I had to correct code that AI "
        "had written.",
        "Were my expectations met? Honestly, yes and no. I would push back a bit on how the material is tested, "
        "though I don't have a solution myself, especially as technology keeps advancing. At the same time, I'm "
        "leaving with more confidence working with many different types of data, which I'm proud of, and a much "
        "clearer idea of what data science actually is.",
    ]),
    BlogSection("On shortcuts, AI and the process of learning", [
        "In the course of a year, it feels like a lot has changed in this program, or in how I navigate it. In my "
        "most recent semester, I was most challenged by instant gratification. It's so simple to take the easy way "
        "out using an LLM, and every day it becomes easier, faster and less mentally demanding to find the answer "
        "to any question. The easy way out can look very inviting, like a devil on your shoulder.",
        "When I'm stuck on a problem, I think about how it would have been approached at different times. Twenty "
        "years ago, you would go back to the reference material and work your way backwards, through other "
        "references, until you understood what went wrong. That was time consuming, but you were more likely to "
        "apply what you learned to a future problem. Ten years ago, the answer could be found somewhere on the "
        "internet, if you found a reputable source or, if you were lucky, a video breaking down the exact part you "
        "were stuck on. That took time too, but you learned the process along the way.",
        "Now, with LLMs, so many of those steps are skipped. Yes, time is saved, but what is lost is the process "
        "of learning and understanding mistakes. I worry about what happens when results are valued over the "
        "process, in a setting like academia. If you become dependent on AI during a course, you don't leave "
        "feeling like you genuinely mastered the subject.",
        "That doesn't mean AI has no place. I understand how exciting it is to bring AI into so many fields, and I "
        "could even use it to show me different ways of reaching the same outcome, which would help with the "
        "variety in code I want to get used to. But the more I've moved through each semester, the more I've "
        "understood the importance of working through the material at a pace that gives me time to process and "
        "test out the tools.",
        "What helps me most is regular self-reflection. It gives me more awareness of when I'm taking the easy way "
        "out. I'll admit the reflection usually happens after a mistake has been made, so reflecting more often is "
        "something I'd like to commit to.",
    ]),
    BlogSection("Looking back", [
        "As someone who entered the program without a strong data science background, my perspective has changed "
        "quite a bit. I started out thinking I was here to learn to code. I'm leaving with a much bigger picture: "
        "understanding data quality, asking meaningful questions, evaluating methods, and communicating results so "
        "that others can understand and act on them.",
        "I also know more clearly where I want to point these skills. I'd rather aim my work at public health "
        "problems, since that's the field I work in. The heat forecast, the food insecurity analysis and the "
        "Recipe Finder all started from questions close to my own life and work. I personally love creativity "
        "being involved in my work, and building this portfolio, with my own drawings and colors, let me show that "
        "side too.",
        "Looking back at these projects, I can see not only what I learned at the time, but also how much my "
        "understanding of the entire data science process has grown since then. If you'd like to see the projects "
        "themselves, they're all on the Projects page of this site.",
    ]),
]
