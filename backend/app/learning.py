"""What to learn for each skill: topics, study hours, free resources and a mini project.

Plain data, so weekly plans work without an AI key. To add a skill, add one line to CATALOGUE
(and its links to RESOURCES). tests/test_career.py checks that nothing is missing, and
tools/check_links.py checks that every link still opens."""

# key | title | address. Everything here is free to study; some sites charge for a certificate or a paid tier.
RESOURCES_TEXT = """
pytut | Python: official tutorial | https://docs.python.org/3/tutorial/
kpython | Kaggle Learn: Python | https://www.kaggle.com/learn/python
kpandas | Kaggle Learn: Pandas | https://www.kaggle.com/learn/pandas
kml | Kaggle Learn: Intro to Machine Learning | https://www.kaggle.com/learn/intro-to-machine-learning
kdeep | Kaggle Learn: Intro to Deep Learning | https://www.kaggle.com/learn/intro-to-deep-learning
kcv | Kaggle Learn: Computer Vision | https://www.kaggle.com/learn/computer-vision
kviz | Kaggle Learn: Data Visualization | https://www.kaggle.com/learn/data-visualization
ksql | Kaggle Learn: Intro to SQL | https://www.kaggle.com/learn/intro-to-sql
mlcc | Google: Machine Learning Crash Course | https://developers.google.com/machine-learning/crash-course
genaib | Microsoft: Generative AI for Beginners | https://github.com/microsoft/generative-ai-for-beginners
agentsb | Microsoft: AI Agents for Beginners | https://github.com/microsoft/ai-agents-for-beginners
mcpb | Microsoft: MCP for Beginners | https://github.com/microsoft/mcp-for-beginners
mcp | Model Context Protocol: documentation | https://modelcontextprotocol.io
hfllm | Hugging Face: LLM Course | https://huggingface.co/learn/llm-course
hfagents | Hugging Face: AI Agents Course | https://huggingface.co/learn/agents-course
promptg | Prompt Engineering Guide | https://www.promptingguide.ai
lcdocs | LangChain and LangGraph: documentation | https://docs.langchain.com
lcacad | LangChain Academy | https://academy.langchain.com
oaidocs | OpenAI: API documentation | https://platform.openai.com/docs
oaicook | OpenAI Cookbook | https://cookbook.openai.com
bedrock | Amazon Bedrock: documentation | https://docs.aws.amazon.com/bedrock/
awssb | AWS Skill Builder | https://skillbuilder.aws
awshands | AWS: hands-on tutorials | https://aws.amazon.com/getting-started/hands-on/
llmzoom | DataTalks.Club: LLM Zoomcamp | https://github.com/DataTalksClub/llm-zoomcamp
dezoom | DataTalks.Club: Data Engineering Zoomcamp | https://github.com/DataTalksClub/data-engineering-zoomcamp
mlopszoom | DataTalks.Club: MLOps Zoomcamp | https://github.com/DataTalksClub/mlops-zoomcamp
mlflow | MLflow: documentation | https://mlflow.org/docs/latest/
azuretrain | Microsoft Learn: Azure training | https://learn.microsoft.com/en-us/training/azure/
azuredocs | Azure: documentation | https://learn.microsoft.com/en-us/azure/
pptrain | Microsoft Learn: Power Platform training | https://learn.microsoft.com/en-us/training/powerplatform/
padocs | Power Apps: documentation | https://learn.microsoft.com/en-us/power-apps/
flowdocs | Power Automate: documentation | https://learn.microsoft.com/en-us/power-automate/
csdocs | Copilot Studio: documentation | https://learn.microsoft.com/en-us/microsoft-copilot-studio/
dvdocs | Dataverse: documentation | https://learn.microsoft.com/en-us/power-apps/maker/data-platform/
d365docs | Dynamics 365: documentation | https://learn.microsoft.com/en-us/dynamics365/
spdocs | SharePoint: documentation | https://learn.microsoft.com/en-us/sharepoint/
pbidocs | Power BI: documentation | https://learn.microsoft.com/en-us/power-bi/
csharp | C#: documentation and tutorials | https://learn.microsoft.com/en-us/dotnet/csharp/
aspnet | ASP.NET Core: documentation | https://learn.microsoft.com/en-us/aspnet/core/
gcp | Google Cloud: training | https://cloud.google.com/learn/training
gcpdocs | Google Cloud: documentation | https://cloud.google.com/docs
fastapi | FastAPI: tutorial | https://fastapi.tiangolo.com/tutorial/
pytorch | PyTorch: tutorials | https://docs.pytorch.org/tutorials/
learnpt | Learn PyTorch for Deep Learning | https://www.learnpytorch.io
tf | TensorFlow: tutorials | https://www.tensorflow.org/tutorials
sklmooc | Inria: scikit-learn course | https://inria.github.io/scikit-learn-mooc/
skl | scikit-learn: user guide | https://scikit-learn.org/stable/user_guide.html
fastai | fast.ai: Practical Deep Learning | https://course.fast.ai
spacy | Advanced NLP with spaCy | https://course.spacy.io
opencv | OpenCV: Python tutorials | https://docs.opencv.org/4.x/d6/d00/tutorial_py_root.html
docker | Docker: get started | https://docs.docker.com/get-started/
k8s | Kubernetes: tutorials | https://kubernetes.io/docs/tutorials/
khanstat | Khan Academy: Statistics and Probability | https://www.khanacademy.org/math/statistics-probability
openintro | OpenIntro Statistics (free book) | https://www.openintro.org/book/os/
sqlbolt | SQLBolt: interactive lessons | https://sqlbolt.com
pandas | pandas: getting started | https://pandas.pydata.org/docs/getting_started/
exceljet | Exceljet: formulas and guides | https://exceljet.net
excel | Microsoft: Excel help and training | https://support.microsoft.com/en-us/excel
tableau | Tableau: free training videos | https://www.tableau.com/learn/training
tabpub | Tableau Public | https://public.tableau.com
spark | PySpark: getting started | https://spark.apache.org/docs/latest/api/python/getting_started/
airflow | Airflow: tutorials | https://airflow.apache.org/docs/apache-airflow/stable/tutorial/
kafka | Confluent Developer: Kafka courses | https://developer.confluent.io
snow | Snowflake: documentation | https://docs.snowflake.com
dbx | Databricks: documentation | https://docs.databricks.com
dbtlearn | dbt Learn | https://learn.getdbt.com
dbt | dbt: documentation | https://docs.getdbt.com
mdn | MDN: Learn web development | https://developer.mozilla.org/en-US/docs/Learn_web_development
mdnjs | MDN: JavaScript Guide | https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide
jsinfo | The Modern JavaScript Tutorial | https://javascript.info
fcc | freeCodeCamp: curriculum | https://www.freecodecamp.org/learn/
odin | The Odin Project | https://www.theodinproject.com
fso | University of Helsinki: Full Stack Open | https://fullstackopen.com/en/
webdev | web.dev: Learn | https://web.dev/learn
react | React: Learn | https://react.dev/learn
ts | TypeScript Handbook | https://www.typescriptlang.org/docs/handbook/intro.html
next | Next.js: Learn | https://nextjs.org/learn
angular | Angular: tutorials | https://angular.dev/tutorials
vue | Vue: interactive tutorial | https://vuejs.org/tutorial/
node | Node.js: Learn | https://nodejs.org/en/learn
django | Django: first app tutorial | https://docs.djangoproject.com/en/stable/intro/
djgirls | Django Girls Tutorial | https://tutorial.djangogirls.org
flask | Flask: tutorial | https://flask.palletsprojects.com/en/stable/tutorial/
pg | PostgreSQL: tutorial | https://www.postgresql.org/docs/current/tutorial.html
pgex | PostgreSQL Exercises | https://pgexercises.com
mysql | MySQL: tutorial | https://dev.mysql.com/doc/refman/8.4/en/tutorial.html
gitbook | Pro Git (free book) | https://git-scm.com/book/en/v2
gitbranch | Learn Git Branching | https://learngitbranching.js.org
postman | Postman Learning Center | https://learning.postman.com
micro | Microservices.io: patterns | https://microservices.io
azmicro | Microsoft: microservices architecture | https://learn.microsoft.com/en-us/azure/architecture/microservices/
java | Dev.java: Learn Java | https://dev.java/learn/
javamooc | University of Helsinki: Java Programming | https://java-programming.mooc.fi
spring | Spring: guides | https://spring.io/guides
gotour | A Tour of Go | https://go.dev/tour/
gobyex | Go by Example | https://gobyexample.com
redis | Redis: documentation | https://redis.io/docs/latest/
mongo | MongoDB University | https://learn.mongodb.com
flutter | Flutter: documentation and codelabs | https://docs.flutter.dev
rn | React Native: get started | https://reactnative.dev/docs/getting-started
expo | Expo: tutorial | https://docs.expo.dev/tutorial/introduction/
android | Android Basics with Compose | https://developer.android.com/courses/android-basics-compose/course
kotlin | Kotlin: documentation | https://kotlinlang.org/docs/home.html
swiftui | Apple: SwiftUI tutorials | https://developer.apple.com/tutorials/swiftui
hws | Hacking with Swift: 100 Days of SwiftUI | https://www.hackingwithswift.com/100/swiftui
ubuntu | Ubuntu: command line for beginners | https://ubuntu.com/tutorials/command-line-for-beginners
bandit | OverTheWire: Bandit (Linux practice) | https://overthewire.org/wargames/bandit/
netacad | Cisco Networking Academy | https://www.netacad.com
cflearn | Cloudflare Learning Center | https://www.cloudflare.com/learning/
tform | HashiCorp: Terraform tutorials | https://developer.hashicorp.com/terraform/tutorials
gha | GitHub Actions: documentation | https://docs.github.com/en/actions
ghskills | GitHub Skills | https://skills.github.com
jenkins | Jenkins: tutorials | https://www.jenkins.io/doc/tutorials/
ansible | Ansible: getting started | https://docs.ansible.com/ansible/latest/getting_started/
prom | Prometheus: documentation | https://prometheus.io/docs/introduction/overview/
grafana | Grafana: tutorials | https://grafana.com/tutorials/
trail | Salesforce Trailhead | https://trailhead.salesforce.com
hubspot | HubSpot Academy | https://academy.hubspot.com
scrum | The Scrum Guide | https://scrumguides.org
atagile | Atlassian: Agile Coach | https://www.atlassian.com/agile
atuni | Atlassian University | https://university.atlassian.com
istqb | ISTQB: syllabi | https://istqb.org
tau | Test Automation University | https://testautomationu.applitools.com
selenium | Selenium: documentation | https://www.selenium.dev/documentation/
playwright | Playwright: get started | https://playwright.dev/docs/intro
owasp | OWASP Top Ten | https://owasp.org/www-project-top-ten/
psw | PortSwigger: Web Security Academy | https://portswigger.net/web-security
thm | TryHackMe (free rooms) | https://tryhackme.com
splunk | Splunk: documentation | https://docs.splunk.com
attack | MITRE ATT&CK | https://attack.mitre.org
svpg | Silicon Valley Product Group: articles | https://www.svpg.com/articles/
nng | Nielsen Norman Group: articles | https://www.nngroup.com/articles/
openlearn | The Open University: OpenLearn | https://www.open.edu/openlearn/
saylor | Saylor Academy | https://www.saylor.org
swayam | SWAYAM (Government of India) | https://swayam.gov.in
nptel | NPTEL courses | https://nptel.ac.in
figma | Figma: help and courses | https://help.figma.com
figres | Figma: resource library | https://www.figma.com/resource-library/
lawsux | Laws of UX | https://lawsofux.com
ps | Adobe: Photoshop tutorials | https://www.adobe.com/learn/photoshop
ai | Adobe: Illustrator tutorials | https://www.adobe.com/learn/illustrator
davinci | DaVinci Resolve: free training | https://www.blackmagicdesign.com/products/davinciresolve/training
seo | Google: SEO Starter Guide | https://developers.google.com/search/docs/fundamentals/seo-starter-guide
ahrefs | Ahrefs Academy | https://ahrefs.com/academy
skillshop | Google Skillshop | https://skillshop.withgoogle.com
gahelp | Google Analytics: help | https://support.google.com/analytics
mailchimp | Mailchimp: marketing guides | https://mailchimp.com/resources/
techwrite | Google: Technical Writing courses | https://developers.google.com/tech-writing
govuk | GOV.UK: content design guide | https://www.gov.uk/guidance/content-design
osmkt | OpenStax: Principles of Marketing | https://openstax.org/details/books/principles-marketing
osmgmt | OpenStax: Principles of Management | https://openstax.org/details/books/principles-management
osacc | OpenStax: Financial Accounting | https://openstax.org/details/books/principles-financial-accounting
osfin | OpenStax: Principles of Finance | https://openstax.org/details/books/principles-finance
pon | Harvard Program on Negotiation | https://www.pon.harvard.edu
tally | TallyPrime: help | https://help.tallysolutions.com
gst | GST portal: tutorials | https://tutorial.gst.gov.in
itax | Income Tax Department (India) | https://www.incometax.gov.in
epfo | EPFO (India) | https://www.epfindia.gov.in
sap | SAP Learning | https://learning.sap.com
damo | Aswath Damodaran: valuation classes | https://pages.stern.nyu.edu/~adamodar/
mitctl | MIT Center for Transportation and Logistics | https://ctl.mit.edu
diksha | DIKSHA (Government of India) | https://diksha.gov.in
cpp | LearnCpp | https://www.learncpp.com
php | PHP: manual and tutorial | https://www.php.net/manual/en/tutorial.php
laravel | Laravel: documentation | https://laravel.com/docs
rails | Ruby on Rails: getting started | https://guides.rubyonrails.org/getting_started.html
graphql | GraphQL: Learn | https://graphql.org/learn/
snowdev | ServiceNow Developer | https://developer.servicenow.com
hfdocs | Hugging Face: documentation | https://huggingface.co/docs
"""

# skill | hours | topics separated by ; | resource keys | mini project :: what to build and show
CATALOGUE_TEXT = """
Python | 24 | Data types, functions and modules; Files, errors and virtual environments; Classes and type hints; Testing with pytest | pytut, kpython | Expense analyser :: A command-line tool that reads a bank CSV, groups spending by category and prints a monthly report, with tests and a README.
Java | 28 | Syntax, methods and collections; Object-oriented design; Exceptions, streams and lambdas; Unit tests with JUnit | java, javamooc | Library manager :: A console app to lend and return books, using interfaces, collections and JUnit tests.
JavaScript | 24 | Variables, functions and arrays; The DOM and events; Promises, async and fetch; Modules and debugging | mdnjs, jsinfo | Live search page :: A page that calls a public API, shows results as you type, and handles loading, empty and error states.
TypeScript | 12 | Types, interfaces and unions; Generics; Narrowing and strict mode; Typing API responses | ts, fso | Typed API client :: Convert a small JavaScript project to strict TypeScript and write down three bugs the types caught.
C# | 24 | Syntax, methods and collections; Classes, interfaces and records; LINQ and async; Unit tests with xUnit | csharp, fcc | Invoice generator :: A console app that reads orders, applies tax rules and writes invoices, with xUnit tests.
C++ | 32 | Syntax, references and pointers; Classes and RAII; The standard library; Memory and debugging | cpp, nptel | Text search engine :: Index a folder of text files and return ranked matches from the command line.
.NET | 24 | Web API with ASP.NET Core; Dependency injection and configuration; Entity Framework Core; Authentication and tests | aspnet, csharp | Task API :: A REST API with login, a database and Swagger docs, plus integration tests.
Go | 20 | Syntax, structs and interfaces; Errors and packages; Goroutines and channels; HTTP servers and tests | gotour, gobyex | Uptime checker :: A service that checks 20 websites at once and serves the results as JSON.
PHP | 20 | Syntax and forms; Object-oriented PHP; Databases with PDO; Laravel basics | php, laravel | Booking site :: A small booking site with login and an admin list, built in Laravel.
Ruby on Rails | 24 | Ruby basics; Models and migrations; Controllers and views; Tests and deployment | rails, odin | Event board :: A Rails app where people sign up, post events and join them.
Kotlin | 28 | Kotlin basics; Compose layouts and state; Navigation and view models; Room and network calls | android, kotlin | Habit tracker :: An Android app that saves habits offline and shows weekly progress.
Swift | 28 | Swift basics; SwiftUI views and state; Navigation and data flow; Network calls and storage | swiftui, hws | Reading list app :: An iOS app that searches books from an API and saves favourites.
Flutter | 28 | Dart basics; Widgets and layouts; State management; APIs and local storage | flutter, fcc | Expense tracker app :: A Flutter app with add, edit, charts and offline storage.
React Native | 24 | Components and styling; Navigation; Device features; API calls and offline data | rn, expo | Local places app :: An app that lists places near the user, with saved favourites and a detail screen.
React | 24 | Components, props and state; Effects and data fetching; Forms and routing; Tests and performance | react, fso | Job board UI :: A filterable job list with a detail page, form checks and tests, deployed on a free host.
Angular | 26 | Components and templates; Services and dependency injection; Routing and forms; RxJS and HTTP | angular, mdn | Admin dashboard :: A dashboard with login, a table that filters and sorts, and reactive forms.
Vue | 20 | Templates and reactivity; Components and props; Router and state; Fetching data and tests | vue, mdn | Recipe finder :: A Vue app that searches recipes, saves favourites and works on mobile.
Next.js | 16 | App router and layouts; Server and client components; Data fetching and caching; Deployment and metadata | next, react | Blog with a dashboard :: A site with public posts, an admin area and a database, deployed online.
HTML/CSS | 16 | Semantic HTML and forms; Flexbox and grid; Responsive design; Accessibility | mdn, webdev | Product page rebuild :: Design and build an original product page that works from phone to desktop and passes an accessibility check.
Node.js | 20 | Modules, npm and the event loop; Express APIs; Databases and validation; Auth, errors and tests | node, odin | Link shortener :: An API that creates short links, counts clicks and limits abuse, with tests.
Spring Boot | 24 | REST controllers; Data access with JPA; Security and validation; Tests and packaging | spring, java | Order service :: A Spring Boot API with JPA, validation, JWT login and integration tests.
Django | 22 | Models, views and templates; Admin and forms; Auth and permissions; Tests and deployment | django, djgirls | Community notice board :: A Django site with accounts, posts, comments and moderation.
Flask | 12 | Routes and templates; Blueprints and configuration; Database access; Tests and deployment | flask, fcc | Feedback collector :: A Flask app that collects feedback, tags it and exports a CSV.
FastAPI | 14 | Routes and Pydantic models; Dependencies and auth; Database access; Tests, docs and deployment | fastapi, docker | Notes API :: A FastAPI service with login, search and automated tests, running in Docker.
REST APIs | 12 | HTTP methods, status codes and headers; Resource design and pagination; Auth and rate limits; Testing and documenting an API | mdn, postman | API design and test pack :: Design a small booking API, build two endpoints and publish a Postman collection that tests them.
GraphQL | 12 | Schemas and types; Queries and mutations; Resolvers and batching; Errors and security | graphql, fso | Movie graph :: A GraphQL API over a movie dataset, with a small page that queries it.
Microservices | 20 | When to split a system; Service contracts and messaging; Failure handling and tracing; Data ownership and deployment | micro, azmicro | Order and payment services :: Two services that talk through a queue and recover when one of them is down.
SQL | 18 | SELECT, WHERE and sorting; Joins and grouping; Subqueries, CTEs and window functions; Indexes and table design | sqlbolt, ksql | Sales questions report :: Load a public sales dataset and answer 15 business questions, with a short note on each query.
PostgreSQL | 14 | Setup, types and constraints; Joins, CTEs and window functions; Indexes and EXPLAIN; Transactions and backups | pg, pgex | Slow query clinic :: Load a large table, find three slow queries, fix them and show the before and after timings.
MySQL | 12 | Setup, types and keys; Joins and grouping; Indexes and EXPLAIN; Users and backups | mysql, sqlbolt | Shop database :: Design a shop schema, fill it with sample data and write ten reports.
MongoDB | 12 | Documents and collections; Queries and updates; Aggregation; Schema design and indexes | mongo, node | Review store :: Store product reviews and build an aggregation that ranks products.
Redis | 8 | Data types; Caching and expiry; Rate limiting; Queues and persistence | redis, docker | Cache an API :: Add Redis caching and rate limiting to an API and measure the difference.
AWS | 26 | IAM and billing alarms; EC2, S3 and VPC basics; Lambda and API Gateway; Databases, monitoring and cost | awssb, awshands | Serverless file processor :: Upload a file to S3, process it with Lambda, store results in DynamoDB, and draw the architecture.
Azure | 26 | Accounts, resource groups and identity; App Service and Functions; Storage and databases; Monitoring and cost | azuretrain, azuredocs | Cloud feedback form :: A web form on App Service with a Function, a database, monitoring and a cost estimate.
Google Cloud | 24 | Projects, IAM and billing; Cloud Run and Functions; Storage and BigQuery; Monitoring and cost | gcp, gcpdocs | Data API on Cloud Run :: A containerised API on Cloud Run that reads from BigQuery.
Docker | 12 | Images and containers; Writing a Dockerfile; Compose and volumes; Smaller, safer images | docker, fcc | Containerise an app :: Run an API, database and web page with one compose command, and cut the image size.
Kubernetes | 24 | Pods, deployments and services; Configuration and secrets; Scaling and rollouts; Debugging a cluster | k8s, docker | Zero-downtime release :: Deploy an app to a local cluster, roll out a new version, then roll it back.
Terraform | 14 | Providers and resources; Variables and outputs; State and modules; Plans in a pipeline | tform, awshands | Environment as code :: Create a small network, server and storage bucket with a reusable module, then destroy it cleanly.
CI/CD | 12 | Pipelines and triggers; Automated tests and builds; Secrets and environments; Deployment and rollback | gha, ghskills | Full pipeline :: A pipeline that tests, builds and deploys a small app on every push to main.
Linux | 14 | Files, permissions and processes; Text tools and shell scripts; Services and logs; SSH and basic security | ubuntu, bandit | Server health script :: A shell script that checks disk, memory and services, and writes a daily report.
Git | 6 | Commits and history; Branches and merges; Pull requests; Undoing mistakes | gitbook, gitbranch | Contribute properly :: Run a small project with branches, pull requests and a resolved merge conflict.
Jenkins | 10 | Jobs and agents; Declarative pipelines; Credentials and plugins; Notifications and backups | jenkins, gitbook | Jenkins pipeline :: A Jenkinsfile that builds, tests and publishes an app, with a failure alert.
Ansible | 10 | Inventory and ad-hoc commands; Playbooks; Roles and variables; Vault and testing | ansible, ubuntu | Server setup playbook :: A playbook that turns a clean machine into a working web server.
Monitoring | 12 | Metrics, logs and traces; Prometheus queries; Grafana dashboards; Alerts that matter | prom, grafana | Watch an app :: Add metrics to an API, build a dashboard, and trigger one useful alert.
Networking | 18 | IP addresses and subnets; DNS, HTTP and TLS; Routing, firewalls and load balancers; Troubleshooting tools | netacad, cflearn | Network design :: Design a small office or cloud network with a subnet plan, firewall rules and a troubleshooting guide.
Machine Learning | 28 | Regression and classification; Training, validation and overfitting; Feature work and metrics; Trees and ensembles | mlcc, kml | Churn predictor :: Predict which customers leave, compare three models, and explain the result to a manager in one page.
Deep Learning | 28 | Neural networks and training; Regularisation and tuning; CNNs; Transformers | fastai, kdeep | Image classifier with error analysis :: Train a classifier on your own small dataset and write up what it gets wrong.
Generative AI | 14 | How generative models work; Prompts, tokens and context; Limits, safety and cost; Choosing a use case | genaib, mlcc | Use case brief and demo :: Pick a real office problem, build a small generative AI demo and list its costs and risks.
LLMs | 20 | Tokens, embeddings and transformers; Calling a model API; Structured output and tool calls; Evaluation and cost | hfllm, llmzoom | Document question bot with tests :: A tool that answers questions on a document and scores itself against 30 written answers.
RAG | 18 | Chunking and embeddings; Vector search and hybrid search; Grounded answers with citations; Measuring retrieval quality | llmzoom, lcdocs | Policy assistant :: Answer questions over 50 or more documents with citations, and report accuracy before and after one improvement.
LangChain | 12 | Models, prompts and output parsers; Retrievers and tools; Memory and streaming; Tracing and tests | lcdocs, lcacad | Research helper :: An app that searches, summarises and cites sources, with traces for every step.
LangGraph | 14 | Graphs, state and nodes; Tools and routing; Memory and human approval; Tests and deployment | lcacad, lcdocs | Support triage agent :: A graph that sorts tickets, drafts replies and waits for a person to approve.
AI Agents | 16 | Tool use and planning; Memory and state; Multi-agent patterns; Guardrails and evaluation | agentsb, hfagents | Job research agent :: An agent that researches a company from public pages, with limits on cost, steps and tools.
Prompt Engineering | 8 | Clear instructions and examples; Structured output; Breaking tasks into steps; Testing prompts | promptg, genaib | Prompt test bench :: Compare four prompts on 25 cases and show which one wins and why.
OpenAI API | 8 | Text generation and streaming; Structured output; Tool calling; Errors, limits and cost | oaidocs, oaicook | Invoice reader :: Turn messy invoices into checked JSON, with retries and a cost log.
Amazon Bedrock | 12 | Model access and IAM; Calling models from Python; Knowledge bases; Guardrails and cost | bedrock, awssb | Bedrock knowledge assistant :: A chat API over your own documents using Bedrock, with guardrails switched on.
Hugging Face | 12 | Models, datasets and Spaces; Pipelines; Fine-tuning basics; Publishing a demo | hfllm, hfdocs | Published demo :: Fine-tune a small text classifier and publish it as a public Space with a model card.
MCP | 8 | Servers, clients and tools; Building a server; Resources and prompts; Security and testing | mcp, mcpb | Your own MCP server :: A server that gives an AI assistant safe, read-only access to a small database.
PyTorch | 20 | Tensors and autograd; Datasets and training loops; Transfer learning; Saving and serving a model | learnpt, pytorch | Train and serve :: Train a model, track the runs and serve it behind an API.
TensorFlow | 18 | Keras models; Data pipelines; Transfer learning; Saving and serving a model | tf, kdeep | Plant disease detector :: Train an image model with Keras and serve it in a small web page.
scikit-learn | 14 | Pipelines and preprocessing; Model selection; Cross-validation and tuning; Reading errors | sklmooc, skl | House price pipeline :: One pipeline from raw data to tuned model, with a clear baseline comparison.
NLP | 18 | Text cleaning and tokenising; Classification and entities; Embeddings and transformers; Evaluation | spacy, hfllm | Review analyser :: Find topics and sentiment in 1,000 product reviews and check accuracy by hand on a sample.
Computer Vision | 20 | Images and filters; Classification; Object detection; Data labelling and evaluation | kcv, opencv | Shelf counter :: Detect and count objects in photos you took, and report precision and recall.
MLOps | 22 | Tracking experiments; Packaging and serving; Pipelines and automation; Monitoring and retraining | mlopszoom, mlflow | Model with a release process :: Track, register, deploy and monitor one model, with an automated retrain.
Vector Databases | 8 | Embeddings and distance; Indexes; Filters and hybrid search; Updating and scaling | llmzoom, pg | Semantic search :: Search 5,000 items by meaning, with filters, and compare it with keyword search.
Pandas/NumPy | 14 | Loading and cleaning data; Filtering and grouping; Joins and reshaping; Speed and arrays | kpandas, pandas | Messy data clean-up :: Clean a public dataset, log every decision, and answer five questions with it.
Statistics | 20 | Averages, spread and distributions; Sampling and confidence; Hypothesis tests; Regression | khanstat, openintro | A/B test write-up :: Analyse a public A/B test dataset and write a one-page recommendation.
Spark | 18 | DataFrames and lazy execution; Joins and aggregations; Partitions and performance; Streaming basics | spark, dezoom | Big file analysis :: Process several gigabytes of public trip data and halve the job time by tuning it.
Airflow | 12 | DAGs and operators; Schedules and retries; Sensors and connections; Alerts and tests | airflow, dezoom | Daily data pipeline :: A scheduled pipeline that fetches, checks and loads data, and alerts on failure.
Kafka | 14 | Topics, partitions and offsets; Producers and consumers; Schemas; Failure handling | kafka, dezoom | Live orders stream :: Send events through Kafka and keep a live total per product.
Snowflake | 10 | Warehouses and storage; Loading data; Roles and cost; Time travel and sharing | snow, dezoom | Mini warehouse :: Load a public dataset during the free trial, model it and report on cost.
Databricks | 14 | Notebooks and clusters; Delta tables; Jobs and workflows; Governance | dbx, spark | Bronze to gold :: Build a three-layer pipeline from raw files to a reporting table.
ETL | 18 | Extracting from files and APIs; Cleaning and validation; Loading and incremental updates; Scheduling and logging | dezoom, airflow | Weather pipeline :: Pull data from an API every day, check it, and load only what changed.
dbt | 10 | Models and sources; Tests and docs; Incremental models; Project structure | dbtlearn, dbt | Tested data models :: Turn raw tables into tested, documented models with a lineage graph.
Power BI | 18 | Loading and Power Query; Data models; DAX measures; Report design and sharing | pbidocs, pptrain | Sales performance report :: A three-page report with a proper data model, ten measures and a short user guide.
Tableau | 16 | Connecting data; Charts and maps; Calculations; Dashboards and stories | tableau, tabpub | Public dashboard :: Publish one dashboard on Tableau Public that answers a clear question.
Excel | 14 | Tables, sorting and clean data; Lookups and logic formulas; Pivot tables and charts; Power Query and checks | exceljet, excel | Budget and actuals workbook :: A workbook that loads monthly data, compares it with budget and flags problems.
Data Analysis | 18 | Framing the question; Cleaning and exploring; Choosing charts; Telling the story | kviz, kpandas | Decision memo :: Answer a real question with public data in one page, two charts and a recommendation.
Power Apps | 20 | Canvas apps and formulas; Model-driven apps; Connecting data; Sharing, delegation and performance | pptrain, padocs | Asset request app :: An app to request, approve and track office equipment, with roles and an offline-friendly screen.
Power Automate | 14 | Triggers and actions; Conditions and loops; Approvals; Error handling and monitoring | flowdocs, pptrain | Approval flow that never fails silently :: An approval flow with retries, error alerts and a run log.
Copilot Studio | 14 | Topics and generative answers; Knowledge sources; Actions and flows; Testing and publishing | csdocs, pptrain | HR helper agent :: An agent that answers policy questions and raises a leave request through a flow.
Dataverse | 14 | Tables and relationships; Security roles; Business rules; Solutions and environments | dvdocs, pptrain | Data model for a service desk :: Tables, roles and rules for a service desk, packed as a solution.
Dynamics 365 | 22 | The main apps and data; Customising forms and views; Business process flows; Plug-ins and integration | d365docs, pptrain | Lead to order process :: Customise a trial environment to move a lead to an order with checks.
SharePoint | 12 | Sites, lists and libraries; Permissions; Pages and web parts; Links with Power Platform | spdocs, pptrain | Team knowledge hub :: A site with a tagged document library, permissions and a search page.
Salesforce | 26 | Objects, fields and security; Flows; Reports and dashboards; Apex and Lightning basics | trail, mdnjs | Recruiting app :: A custom app with objects, a flow, a dashboard and one Lightning component.
ServiceNow | 22 | Platform and tables; Forms and workflows; Scripting; Service catalogue | snowdev, mdnjs | Onboarding catalogue item :: A catalogue item that starts tasks for IT, HR and facilities.
SAP | 24 | What the main modules do; Navigation and master data; A full purchase or sales process; Reports | sap, openlearn | Process walkthrough :: Document one full business process with screenshots or diagrams, controls and common errors.
Selenium | 14 | Locators and waits; Page objects; Test data and reports; Running in a pipeline | selenium, tau | Shop test suite :: Automate ten checks on a demo shop with page objects and a report.
Playwright | 12 | Locators and assertions; Fixtures; API and visual checks; Traces and pipelines | playwright, tau | End-to-end test suite :: Test sign-up to checkout on a demo site in three browsers, run on every push.
Manual Testing | 14 | Test design techniques; Writing test cases; Bug reports; Exploratory testing | istqb, tau | Test pack for a real site :: A test plan, 30 cases and five clear bug reports for a public demo site.
Test Automation | 16 | What to automate; Framework structure; API and UI tests; Stable tests in a pipeline | tau, playwright | Small test framework :: A framework with UI and API tests, reports and a pipeline, and a note on what you left manual.
Cybersecurity | 24 | Threats and risk; Identity and access; Common web weaknesses; Incident response | thm, owasp | Home lab report :: Set up a practice lab, find three weaknesses in it, fix them and write the report.
SIEM | 14 | Log sources; Searches and dashboards; Detection rules; Triage | splunk, attack | Detection rules :: Load sample logs, write five detections, and map each one to MITRE ATT&CK.
Penetration Testing | 26 | Scope, permission and ethics; Mapping an application; Common web flaws in practice labs; Reporting | psw, owasp | Practice lab report :: Complete ten PortSwigger labs and write one professional report with fixes.
Figma | 14 | Frames and auto layout; Components and variants; Prototypes; Handover | figma, figres | Component kit :: A small kit of buttons, inputs and cards, used in a three-screen prototype.
UI Design | 20 | Layout, type and colour; Visual hierarchy; Design systems; Accessibility | figres, lawsux | Redesign case study :: Redesign one confusing screen and explain each decision with before and after.
UX Research | 16 | Research questions; Interviews; Usability tests; Turning notes into findings | nng, openlearn | Five-person usability test :: Test a public app with five people and present the top three findings.
Photoshop | 14 | Layers and masks; Retouching; Type and composition; Export for print and web | ps, openlearn | Campaign set :: One idea adapted into a poster, a banner and three social posts.
Illustrator | 14 | Shapes and pen tool; Type and logos; Icons; Print-ready files | ai, openlearn | Brand starter kit :: A logo, icon set and one-page brand guide for an invented local business.
Video Editing | 16 | Cuts and pacing; Sound; Colour and titles; Export formats | davinci, openlearn | One-minute story :: Shoot and edit a one-minute video with clean sound and captions.
Product Management | 22 | Finding real problems; Prioritising; Writing requirements; Measuring results | svpg, atagile | Product case study :: Pick an app, find one real user problem, and write the brief, mock-up and success measure.
Project Management | 20 | Scope and stakeholders; Plans and estimates; Risks and changes; Reporting and closing | atagile, openlearn | Project pack :: A charter, plan, risk log and status report for one realistic project.
Agile/Scrum | 8 | Roles and events; Backlogs and stories; Estimating and boards; Retrospectives | scrum, atagile | Run a two-week sprint :: Run a real sprint on a personal project, with a board, review and retrospective.
Jira | 6 | Projects and issues; Boards and workflows; JQL searches; Dashboards | atuni, atagile | Team workspace :: Set up a project with a workflow, five filters and a dashboard on the free plan.
Business Analysis | 20 | Finding the real need; Process maps; User stories and acceptance checks; Data and gap analysis | openlearn, atagile | Process improvement pack :: Map one process as it is and as it should be, with requirements and expected savings.
Stakeholder Management | 8 | Mapping people and interests; Clear updates; Handling disagreement; Running decisions | openlearn, osmgmt | Stakeholder plan :: A stakeholder map, update template and decision log for a project you know.
SEO | 16 | How search works; Keyword research; On-page and technical checks; Measuring results | seo, ahrefs | Site audit :: Audit a small site, fix five issues and record the change over a month.
Google Ads | 14 | Account structure; Keywords and match types; Ads and landing pages; Bidding and measurement | skillshop, hubspot | Campaign plan :: A full search campaign plan with keywords, ads, budget and expected results.
Social Media Marketing | 12 | Audience and channels; Content plans; Community; Reading the numbers | hubspot, osmkt | 30-day content plan :: Plan and run 30 days on one page and report what worked.
Content Writing | 14 | Knowing the reader; Structure and plain language; Editing; Writing for search | techwrite, govuk | Writing portfolio :: Three pieces: a how-to guide, a product page and an email, each with a short brief.
Email Marketing | 10 | Lists and consent; Subject lines and copy; Automation; Testing and reports | hubspot, mailchimp | Welcome series :: A three-email welcome series with a test plan and success measures.
Google Analytics | 12 | Events and conversions; Reports; Explorations; Campaign tracking | skillshop, gahelp | Measurement plan :: Set up tracking on a small site and write a one-page monthly report.
Marketing Strategy | 16 | Segments and positioning; Value proposition; Channel plan and budget; Measuring results | osmkt, hubspot | Launch plan :: A launch plan for a small local product, with audience, message, budget and targets.
Sales | 14 | The sales process; Discovery questions; Demos and objections; Closing and follow-up | hubspot, openlearn | Sales playbook :: A discovery script, objection answers and a follow-up sequence, tested in three role plays.
Lead Generation | 10 | Ideal customer; Finding and checking leads; Outreach messages; Tracking response | hubspot, openlearn | Outreach experiment :: Research 25 suitable businesses, write two messages and compare the reply rates.
CRM | 10 | Contacts, companies and deals; Pipelines; Automation; Reports | hubspot, trail | Working pipeline :: Set up a free CRM with a pipeline, sample deals and a forecast report.
Negotiation | 8 | Preparing and alternatives; Interests, not positions; Trading; Difficult moments | pon, openlearn | Negotiation file :: Prepare one real negotiation with your limits, options and trades, then review how it went.
Account Management | 10 | Account plans; Reviews; Renewals and growth; Handling problems | hubspot, openlearn | Account plan :: A one-year plan for one sample customer, with goals, risks and a review deck.
Customer Support | 10 | Listening and tone; Solving and escalating; Help desk tools; Service measures | hubspot, openlearn | Support kit :: Ten reply templates, five help articles and an escalation guide.
Customer Success | 10 | Onboarding; Health scores; Reviews; Reducing churn | hubspot, openlearn | Onboarding plan :: A 60-day onboarding plan with milestones and a simple health score.
Recruitment | 12 | Job briefs; Sourcing; Structured interviews; Offers and fairness | openlearn, osmgmt | Hiring pack :: A job brief, search plan, interview scorecard and candidate messages for one role.
HR Operations | 14 | Employee records and onboarding; Policies; Leave and grievances; HR reports | openlearn, osmgmt | Onboarding pack :: A first-30-days plan, policy checklist and records tracker.
Payroll | 12 | Pay structure; Statutory deductions; Monthly run and checks; Payslips and records | epfo, itax | Sample payroll :: A payroll sheet for ten sample employees, with deductions, checks and payslips. Confirm rates on the official sites.
Accounting | 24 | Double entry; Journals and ledgers; Trial balance and adjustments; Financial statements | osacc, saylor | Books for a small shop :: Record a month of sample transactions and produce the statements.
Tally | 12 | Company and ledgers; Vouchers; Stock and GST entries; Reports | tally, gst | Tally practice company :: Set up a sample company, enter 40 vouchers and export the reports.
GST/Taxation | 16 | Registration and rates; Invoices and input credit; Returns; Common mistakes | gst, itax | Return file :: Prepare the working papers for one sample GST return. Confirm rules on the official portal.
Financial Modelling | 20 | Clean model structure; Forecasting; Three linked statements; Valuation and scenarios | damo, osfin | Company model :: A three-statement model of a listed company with three scenarios and a one-page view.
Financial Analysis | 18 | Reading statements; Ratios and trends; Budget and variance; Presenting findings | osfin, damo | Company comparison :: Compare two listed companies over five years and explain the difference in two pages.
Auditing | 16 | Audit process and risk; Controls; Sampling and evidence; Reporting | saylor, osacc | Control review :: Test the controls in one sample process and write the findings.
Supply Chain | 18 | Demand and inventory; Transport and warehousing; Planning; Measures and risk | mitctl, nptel | Inventory plan :: Calculate reorder points for 20 sample items and show the cash saved.
Procurement | 12 | Needs and specifications; Comparing suppliers; Contracts; Supplier performance | openlearn, nptel | Supplier comparison :: A tender pack, scoring sheet and recommendation for one sample purchase.
Operations Management | 18 | Process mapping; Capacity and scheduling; Quality; Measures | osmgmt, nptel | Bottleneck study :: Map and time one real process, find the bottleneck and propose a fix with numbers.
Teaching | 14 | Lesson goals; Explaining and questioning; Checking understanding; Classroom management | openlearn, diksha | Recorded lesson :: Plan and record a 15-minute lesson with a short quiz, and review it honestly.
Curriculum Design | 14 | Learner needs; Outcomes and sequence; Activities and assessment; Review | openlearn, swayam | Short course :: Design a four-session course with outcomes, activities and an assessment.
Data Entry | 6 | Typing accuracy; Spreadsheet basics; Validation; Checking work | excel, exceljet | Clean data file :: Enter 200 sample records with validation rules and measure your error rate.
"""


def _rows(text: str) -> list[list[str]]:
    return [[p.strip() for p in line.split(" | ")] for line in text.strip().splitlines()]


RESOURCES = {key: {"title": title, "url": url} for key, title, url in _rows(RESOURCES_TEXT)}
CATALOGUE = {}
for _name, _hours, _topics, _keys, _project in _rows(CATALOGUE_TEXT):
    _title, _build = _project.split(" :: ")
    CATALOGUE[_name] = {
        "hours": int(_hours), "topics": [t.strip() for t in _topics.split(";")],
        "resources": [RESOURCES[k.strip()] for k in _keys.split(",")], "project": {"title": _title, "build": _build},
    }

# Having the first skill is fair evidence of a working knowledge of the others.
IMPLIES = {
    "RAG": ["LLMs", "Generative AI"], "LangChain": ["LLMs", "Generative AI"], "LangGraph": ["LLMs", "Generative AI", "AI Agents"], "OpenAI API": ["LLMs", "Generative AI"],
    "Amazon Bedrock": ["LLMs", "Generative AI"], "AI Agents": ["LLMs", "Generative AI"], "LLMs": ["Generative AI"], "FastAPI": ["Python", "REST APIs"], "Django": ["Python"], "Flask": ["Python"],
    "Pandas/NumPy": ["Python"], "PyTorch": ["Python", "Deep Learning", "Machine Learning"], "TensorFlow": ["Python", "Deep Learning", "Machine Learning"], "scikit-learn": ["Python", "Machine Learning"],
    "Deep Learning": ["Machine Learning"], "Spring Boot": ["Java"], "React": ["JavaScript"], "Next.js": ["React", "JavaScript"], "Angular": ["TypeScript", "JavaScript"], "Vue": ["JavaScript"],
    "Node.js": ["JavaScript"], "TypeScript": ["JavaScript"], "React Native": ["React", "JavaScript"], "PostgreSQL": ["SQL"], "MySQL": ["SQL"], "Kubernetes": ["Docker"],
    "Selenium": ["Test Automation"], "Playwright": ["Test Automation"], "Power BI": ["Data Analysis"], "Tableau": ["Data Analysis"], "Salesforce": ["CRM"], "Dynamics 365": ["CRM"],
}
# Learn the second list before the first skill, when both are in a plan.
FIRST = {
    "LLMs": ["Python", "Generative AI"], "RAG": ["Python", "LLMs"], "LangChain": ["Python", "LLMs"], "LangGraph": ["LangChain", "LLMs"], "AI Agents": ["LLMs", "RAG"], "Machine Learning": ["Python", "Statistics"],
    "Deep Learning": ["Machine Learning"], "Networking": ["Linux"], "AWS": ["Linux", "Networking"], "Docker": ["Linux"], "Kubernetes": ["Docker"], "CI/CD": ["Git", "Linux", "Docker"], "React": ["HTML/CSS", "JavaScript"],
    "Spring Boot": ["Java", "SQL"], ".NET": ["C#", "SQL"], "Microservices": ["REST APIs", "SQL"], "ETL": ["Python", "SQL"], "Test Automation": ["Manual Testing"], "Power Automate": ["Power Apps"], "Power Apps": ["Dataverse"],
    "Node.js": ["JavaScript"], "TypeScript": ["JavaScript"], "Next.js": ["React"], "Generative AI": [],
}
