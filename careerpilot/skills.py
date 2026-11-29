"""Skill catalog.

Levels used everywhere in the app:
    0 = None, 1 = Beginner, 2 = Basic, 3 = Intermediate, 4 = Advanced

Each skill has ordered learning tasks tagged with the level they unlock, so the
roadmap engine can build only the tasks a student actually needs
(e.g. current level 1 -> required level 3 => tasks tagged level 2 and 3).
"""

LEVELS = {0: "None", 1: "Beginner", 2: "Basic", 3: "Intermediate", 4: "Advanced"}

# task tuple: (unlocks_level, title, estimated_hours)
SKILLS = {
    "python": {
        "name": "Python", "category": "Programming",
        "aliases": ["python", "python3", "py"], "prereqs": [],
        "tasks": [
            (1, "Learn Python syntax: variables, loops, functions, lists and dicts", 8),
            (2, "Practise 25 small problems on strings, lists and file handling", 8),
            (2, "Learn OOP basics: classes, modules, exceptions, virtual environments", 6),
            (3, "Write a CLI tool that uses a third-party library and unit tests", 8),
            (3, "Learn comprehensions, generators, decorators and type hints", 6),
            (4, "Profile and optimise a slow script; read a real open-source Python repo", 8),
        ],
        "resources": [("Python official tutorial", "https://docs.python.org/3/tutorial/"),
                      ("CS50's Introduction to Programming with Python", "https://cs50.harvard.edu/python/"),
                      ("Real Python", "https://realpython.com/")],
    },
    "javascript": {
        "name": "JavaScript", "category": "Web",
        "aliases": ["javascript", "js", "es6", "ecmascript"], "prereqs": ["html_css"],
        "tasks": [
            (1, "Learn JS fundamentals: types, functions, arrays, objects, control flow", 8),
            (2, "Manipulate the DOM and handle events: build a to-do app", 8),
            (3, "Master async JS: promises, async/await and fetch with a public API", 8),
            (3, "Learn ES modules, closures, `this`, and error handling", 6),
            (4, "Study the event loop, performance and browser DevTools profiling", 8),
        ],
        "resources": [("MDN JavaScript Guide", "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide"),
                      ("javascript.info", "https://javascript.info/"),
                      ("freeCodeCamp JS course", "https://www.freecodecamp.org/learn/javascript-algorithms-and-data-structures-v8/")],
    },
    "html_css": {
        "name": "HTML & CSS", "category": "Web",
        "aliases": ["html", "css", "html5", "css3", "html/css", "frontend basics", "tailwind", "bootstrap"], "prereqs": [],
        "tasks": [
            (1, "Learn semantic HTML, forms and basic CSS selectors", 6),
            (2, "Layout with Flexbox and Grid; clone a simple landing page", 8),
            (3, "Build a responsive, accessible multi-page site (media queries, ARIA basics)", 10),
            (4, "Learn CSS architecture, animations and design-system tokens", 8),
        ],
        "resources": [("MDN Learn Web Development", "https://developer.mozilla.org/en-US/docs/Learn_web_development"),
                      ("web.dev Learn CSS", "https://web.dev/learn/css"),
                      ("Flexbox Froggy", "https://flexboxfroggy.com/")],
    },
    "typescript": {
        "name": "TypeScript", "category": "Web",
        "aliases": ["typescript", "ts"], "prereqs": ["javascript"],
        "tasks": [
            (1, "Learn basic types, interfaces and compiling with tsc", 5),
            (2, "Convert a small JavaScript project to TypeScript", 6),
            (3, "Use generics, union types and type narrowing in a real app", 8),
        ],
        "resources": [("TypeScript Handbook", "https://www.typescriptlang.org/docs/handbook/intro.html"),
                      ("Total TypeScript free tutorials", "https://www.totaltypescript.com/tutorials")],
    },
    "react": {
        "name": "React", "category": "Web",
        "aliases": ["react", "reactjs", "react.js", "next.js", "nextjs", "vue", "angular"], "prereqs": ["javascript"],
        "tasks": [
            (1, "Learn components, props, state and JSX from the official tutorial", 8),
            (2, "Build a multi-component app with hooks (useState, useEffect)", 10),
            (3, "Add routing, forms, API data fetching and global state", 12),
            (3, "Deploy a React app and write component tests", 6),
            (4, "Study rendering performance, Server Components and accessibility", 8),
        ],
        "resources": [("React Learn", "https://react.dev/learn"),
                      ("Scrimba Learn React", "https://scrimba.com/learn/learnreact"),
                      ("Full Stack Open", "https://fullstackopen.com/en/")],
    },
    "backend": {
        "name": "Backend Development", "category": "Backend",
        "aliases": ["backend", "node", "node.js", "nodejs", "express", "flask", "django", "fastapi", "spring", "spring boot"],
        "prereqs": ["apis"],
        "tasks": [
            (1, "Learn how servers, HTTP and routing work; build a Hello-World server", 6),
            (2, "Build CRUD endpoints with a framework (Express, Flask, FastAPI or Spring)", 10),
            (3, "Add authentication (JWT/sessions), validation and error handling", 10),
            (3, "Structure a layered backend (routes, services, data access) with logging", 8),
            (4, "Add caching, background jobs and rate limiting to a service", 10),
        ],
        "resources": [("roadmap.sh Backend", "https://roadmap.sh/backend"),
                      ("Full Stack Open", "https://fullstackopen.com/en/"),
                      ("FastAPI tutorial", "https://fastapi.tiangolo.com/tutorial/")],
    },
    "apis": {
        "name": "REST APIs", "category": "Backend",
        "aliases": ["api", "apis", "rest", "restful", "rest api", "graphql", "postman"], "prereqs": [],
        "tasks": [
            (1, "Learn HTTP methods, status codes and JSON; call a public API with Postman", 4),
            (2, "Design a REST API (resources, versioning, pagination) and document it", 6),
            (3, "Secure an API: auth, CORS, input validation; write OpenAPI docs", 8),
        ],
        "resources": [("MDN HTTP overview", "https://developer.mozilla.org/en-US/docs/Web/HTTP/Overview"),
                      ("RESTful API design guide", "https://restfulapi.net/"),
                      ("Postman Learning Center", "https://learning.postman.com/")],
    },
    "sql": {
        "name": "SQL & Databases", "category": "Data",
        "aliases": ["sql", "mysql", "postgres", "postgresql", "sqlite", "dbms", "database", "databases", "mongodb", "nosql"],
        "prereqs": [],
        "tasks": [
            (1, "Learn SELECT, WHERE, ORDER BY and aggregate functions on sample data", 6),
            (2, "Practise JOINs, GROUP BY and subqueries (30 exercises)", 8),
            (2, "Learn schema design, primary/foreign keys and normalisation", 6),
            (3, "Learn indexes, transactions and window functions; optimise a slow query", 8),
            (4, "Study query plans, replication and partitioning trade-offs", 8),
        ],
        "resources": [("SQLBolt", "https://sqlbolt.com/"),
                      ("Mode SQL Tutorial", "https://mode.com/sql-tutorial/"),
                      ("PostgreSQL Tutorial", "https://www.postgresqltutorial.com/")],
    },
    "git": {
        "name": "Git & GitHub", "category": "Tools",
        "aliases": ["git", "github", "gitlab", "version control"], "prereqs": [],
        "tasks": [
            (1, "Learn init, add, commit, push; publish your first GitHub repo", 3),
            (2, "Practise branching, merging, pull requests and resolving conflicts", 4),
            (3, "Contribute a PR to an open-source project; learn rebase and good commit messages", 6),
        ],
        "resources": [("Pro Git book", "https://git-scm.com/book/en/v2"),
                      ("Learn Git Branching", "https://learngitbranching.js.org/"),
                      ("GitHub Skills", "https://skills.github.com/")],
    },
    "dsa": {
        "name": "Data Structures & Algorithms", "category": "Core CS",
        "aliases": ["dsa", "data structures", "algorithms", "leetcode", "competitive programming", "problem solving"],
        "prereqs": [],
        "tasks": [
            (1, "Learn arrays, strings, hashing and Big-O notation", 8),
            (2, "Solve 30 easy problems: two pointers, sliding window, stacks, queues", 12),
            (3, "Learn trees, graphs, recursion and binary search; solve 30 medium problems", 18),
            (3, "Study dynamic programming basics and solve 10 classic problems", 10),
            (4, "Timed mock contests: 40 mixed medium/hard problems with review notes", 20),
        ],
        "resources": [("NeetCode roadmap", "https://neetcode.io/roadmap"),
                      ("LeetCode", "https://leetcode.com/problemset/"),
                      ("CS50x", "https://cs50.harvard.edu/x/")],
    },
    "linux": {
        "name": "Linux & Shell", "category": "Tools",
        "aliases": ["linux", "bash", "shell", "unix", "terminal", "ubuntu"], "prereqs": [],
        "tasks": [
            (1, "Learn core commands: navigation, files, permissions, pipes", 4),
            (2, "Write Bash scripts and manage processes, cron and services", 6),
            (3, "Administer a Linux VM: users, SSH, networking, logs, systemd", 10),
        ],
        "resources": [("Linux Journey", "https://linuxjourney.com/"),
                      ("OverTheWire Bandit", "https://overthewire.org/wargames/bandit/"),
                      ("The Missing Semester (MIT)", "https://missing.csail.mit.edu/")],
    },
    "docker": {
        "name": "Docker & Containers", "category": "DevOps",
        "aliases": ["docker", "containers", "kubernetes", "k8s", "podman"], "prereqs": ["linux"],
        "tasks": [
            (1, "Learn images vs containers; run and inspect public images", 4),
            (2, "Write a Dockerfile and use docker-compose for a multi-service app", 6),
            (3, "Optimise images, use volumes/networks, intro to Kubernetes concepts", 10),
        ],
        "resources": [("Docker Getting Started", "https://docs.docker.com/get-started/"),
                      ("Play with Docker", "https://labs.play-with-docker.com/"),
                      ("Kubernetes Basics", "https://kubernetes.io/docs/tutorials/kubernetes-basics/")],
    },
    "cloud": {
        "name": "Cloud Fundamentals", "category": "DevOps",
        "aliases": ["aws", "azure", "gcp", "cloud", "google cloud"], "prereqs": ["linux", "networking"],
        "tasks": [
            (1, "Learn core cloud concepts: compute, storage, IAM, regions", 5),
            (2, "Deploy a web app on a free tier (VM or PaaS) with a managed database", 8),
            (3, "Use Infrastructure-as-Code (Terraform) and set up monitoring and billing alerts", 12),
        ],
        "resources": [("AWS Cloud Practitioner Essentials", "https://aws.amazon.com/training/digital/aws-cloud-practitioner-essentials/"),
                      ("Google Cloud Skills Boost", "https://www.cloudskillsboost.google/"),
                      ("Terraform tutorials", "https://developer.hashicorp.com/terraform/tutorials")],
    },
    "cicd": {
        "name": "CI/CD & Automation", "category": "DevOps",
        "aliases": ["ci/cd", "cicd", "github actions", "jenkins", "pipelines", "devops"], "prereqs": ["git"],
        "tasks": [
            (1, "Learn what CI/CD is; run your first GitHub Actions workflow", 3),
            (2, "Build a pipeline that tests, lints and builds a project on every push", 6),
            (3, "Add automated deployment, secrets management and rollbacks", 8),
        ],
        "resources": [("GitHub Actions docs", "https://docs.github.com/en/actions"),
                      ("roadmap.sh DevOps", "https://roadmap.sh/devops")],
    },
    "networking": {
        "name": "Computer Networking", "category": "Core CS",
        "aliases": ["networking", "networks", "tcp/ip", "tcp", "dns", "computer networks"], "prereqs": [],
        "tasks": [
            (1, "Learn the OSI/TCP-IP layers, IP addressing and DNS", 5),
            (2, "Analyse real traffic with Wireshark; understand HTTP, TLS and ports", 6),
            (3, "Configure subnets, firewalls, NAT and VPN in a lab environment", 10),
        ],
        "resources": [("Computer Networking: Top-Down (Kurose) lectures", "https://gaia.cs.umass.edu/kurose_ross/lectures.php"),
                      ("Cloudflare Learning Center", "https://www.cloudflare.com/learning/"),
                      ("Wireshark docs", "https://www.wireshark.org/docs/")],
    },
    "security": {
        "name": "Security Fundamentals", "category": "Security",
        "aliases": ["security", "cybersecurity", "infosec", "owasp", "ethical hacking", "pentesting", "cryptography"],
        "prereqs": ["networking"],
        "tasks": [
            (1, "Learn the CIA triad, common threats and basic cryptography", 5),
            (2, "Work through the OWASP Top 10 and fix issues in a vulnerable demo app", 8),
            (3, "Complete beginner CTF/lab paths (TryHackMe, PicoCTF) and write up findings", 14),
            (4, "Practise threat modelling and incident-response playbooks", 10),
        ],
        "resources": [("OWASP Top 10", "https://owasp.org/www-project-top-ten/"),
                      ("TryHackMe", "https://tryhackme.com/"),
                      ("PicoCTF", "https://picoctf.org/")],
    },
    "math": {
        "name": "Linear Algebra & Calculus", "category": "Math",
        "aliases": ["math", "maths", "mathematics", "linear algebra", "calculus", "basic mathematics"], "prereqs": [],
        "tasks": [
            (1, "Review functions, vectors and matrices; watch 3Blue1Brown 'Essence of Linear Algebra'", 6),
            (2, "Practise matrix operations, eigenvalues and derivatives with NumPy", 8),
            (3, "Study gradients, partial derivatives and optimisation (gradient descent by hand)", 10),
            (4, "Work through SVD/PCA derivations and multivariable calculus applications", 10),
        ],
        "resources": [("3Blue1Brown", "https://www.3blue1brown.com/topics/linear-algebra"),
                      ("Khan Academy Linear Algebra", "https://www.khanacademy.org/math/linear-algebra"),
                      ("MIT 18.06 Linear Algebra", "https://ocw.mit.edu/courses/18-06-linear-algebra-spring-2010/")],
    },
    "stats": {
        "name": "Statistics & Probability", "category": "Math",
        "aliases": ["statistics", "stats", "probability", "hypothesis testing", "statistical"], "prereqs": [],
        "tasks": [
            (1, "Learn mean/median/variance, distributions and basic probability", 6),
            (2, "Learn sampling, confidence intervals and correlation vs causation", 8),
            (3, "Run hypothesis tests and A/B-test analyses on real datasets", 10),
            (4, "Study Bayesian inference and regression diagnostics", 10),
        ],
        "resources": [("Khan Academy Statistics", "https://www.khanacademy.org/math/statistics-probability"),
                      ("StatQuest (YouTube)", "https://www.youtube.com/@statquest"),
                      ("Seeing Theory", "https://seeing-theory.brown.edu/")],
    },
    "pandas": {
        "name": "Data Analysis (NumPy/Pandas)", "category": "Data",
        "aliases": ["pandas", "numpy", "data analysis", "jupyter", "excel", "data wrangling"], "prereqs": ["python"],
        "tasks": [
            (1, "Learn NumPy arrays and Pandas Series/DataFrames", 6),
            (2, "Clean and merge messy CSV data; handle missing values and outliers", 8),
            (3, "Run an end-to-end exploratory analysis on a Kaggle dataset and publish the notebook", 10),
            (4, "Optimise large-data workflows (vectorisation, chunking, Polars/DuckDB)", 8),
        ],
        "resources": [("Kaggle Learn: Pandas", "https://www.kaggle.com/learn/pandas"),
                      ("Python Data Science Handbook", "https://jakevdp.github.io/PythonDataScienceHandbook/"),
                      ("Pandas user guide", "https://pandas.pydata.org/docs/user_guide/")],
    },
    "dataviz": {
        "name": "Data Visualisation & BI", "category": "Data",
        "aliases": ["data visualization", "data visualisation", "power bi", "powerbi", "tableau", "matplotlib", "seaborn", "plotly", "bi"],
        "prereqs": [],
        "tasks": [
            (1, "Learn chart types and when to use them; make charts with Matplotlib/Seaborn", 5),
            (2, "Build a dashboard in Power BI, Tableau Public or Streamlit", 8),
            (3, "Tell a data story: a published dashboard with insights and recommendations", 10),
        ],
        "resources": [("Kaggle Learn: Data Visualization", "https://www.kaggle.com/learn/data-visualization"),
                      ("Tableau Public training", "https://public.tableau.com/app/learn/how-to-videos"),
                      ("Microsoft Power BI Learn", "https://learn.microsoft.com/en-us/power-bi/")],
    },
    "ml": {
        "name": "Machine Learning", "category": "AI",
        "aliases": ["machine learning", "ml", "scikit-learn", "sklearn", "data science", "artificial intelligence", "ai"],
        "prereqs": ["python", "math", "stats", "pandas"],
        "tasks": [
            (1, "Learn supervised vs unsupervised learning and the ML workflow", 6),
            (2, "Train regression and classification models with scikit-learn", 10),
            (2, "Learn train/test split, cross-validation and evaluation metrics", 6),
            (3, "Tune models, handle imbalance, engineer features and explain results", 12),
            (3, "Complete a Kaggle competition notebook end-to-end", 12),
            (4, "Implement gradient boosting and a simple algorithm from scratch", 12),
        ],
        "resources": [("Andrew Ng: Machine Learning Specialization", "https://www.coursera.org/specializations/machine-learning-introduction"),
                      ("Kaggle Learn: Intro to ML", "https://www.kaggle.com/learn/intro-to-machine-learning"),
                      ("scikit-learn user guide", "https://scikit-learn.org/stable/user_guide.html")],
    },
    "dl": {
        "name": "Deep Learning", "category": "AI",
        "aliases": ["deep learning", "dl", "neural networks", "pytorch", "tensorflow", "keras", "nlp", "computer vision", "llm"],
        "prereqs": ["ml"],
        "tasks": [
            (1, "Learn neural network basics: layers, activations, backpropagation", 8),
            (2, "Train an image or text classifier in PyTorch or Keras", 12),
            (3, "Fine-tune a pretrained model (CNN or Transformer) on a custom dataset", 14),
            (3, "Learn regularisation, optimisers and experiment tracking", 8),
            (4, "Build and evaluate an LLM-based app (RAG) with proper evaluation", 14),
        ],
        "resources": [("fast.ai Practical Deep Learning", "https://course.fast.ai/"),
                      ("PyTorch tutorials", "https://pytorch.org/tutorials/"),
                      ("Hugging Face course", "https://huggingface.co/learn")],
    },
    "model_deploy": {
        "name": "Model Deployment (MLOps)", "category": "AI",
        "aliases": ["mlops", "model deployment", "deployment", "streamlit", "model serving"], "prereqs": ["ml", "apis"],
        "tasks": [
            (1, "Save a trained model and serve predictions from a simple script", 4),
            (2, "Wrap a model in a FastAPI/Streamlit app and containerise it", 8),
            (3, "Deploy to the cloud, add monitoring and a retraining plan", 10),
        ],
        "resources": [("Made With ML", "https://madewithml.com/"),
                      ("Streamlit docs", "https://docs.streamlit.io/"),
                      ("MLOps Zoomcamp", "https://github.com/DataTalksClub/mlops-zoomcamp")],
    },
    "testing": {
        "name": "Testing & Code Quality", "category": "Tools",
        "aliases": ["testing", "unit testing", "jest", "pytest", "tdd", "qa"], "prereqs": [],
        "tasks": [
            (1, "Learn unit testing basics with pytest or Jest", 4),
            (2, "Write tests for an existing project and reach 70% coverage", 6),
            (3, "Add integration and end-to-end tests (Playwright/Cypress) to CI", 8),
        ],
        "resources": [("pytest docs", "https://docs.pytest.org/en/stable/getting-started.html"),
                      ("Jest docs", "https://jestjs.io/docs/getting-started"),
                      ("Playwright docs", "https://playwright.dev/docs/intro")],
    },
    "system_design": {
        "name": "System Design", "category": "Core CS",
        "aliases": ["system design", "scalability", "architecture", "distributed systems", "microservices"],
        "prereqs": ["backend", "sql"],
        "tasks": [
            (1, "Learn client-server, load balancers, caching and CDNs at concept level", 5),
            (2, "Design a URL shortener and a chat app on paper; discuss trade-offs", 8),
            (3, "Study consistency, queues, sharding; design 5 classic systems", 14),
        ],
        "resources": [("System Design Primer", "https://github.com/donnemartin/system-design-primer"),
                      ("ByteByteGo blog", "https://blog.bytebytego.com/"),
                      ("Designing Data-Intensive Applications (book)", "https://dataintensive.net/")],
    },
}

# Pre-compute alias -> skill id for free-text parsing
ALIAS_INDEX = {}
for _sid, _s in SKILLS.items():
    ALIAS_INDEX[_sid.lower()] = _sid
    ALIAS_INDEX[_s["name"].lower()] = _sid
    for _a in _s["aliases"]:
        ALIAS_INDEX[_a.lower()] = _sid
