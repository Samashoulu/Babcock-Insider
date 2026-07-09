- Babcock Insider

 An AI powered Retrieval Augmented Generation (RAG) assistant that provides grounded, source backed answers to Babcock University policy questions using official handbook data.

Built with Python, Streamlit, LangChain, FAISS and NVIDIA AI Endpoints, this project explores how Retrieval Augmented Generation (RAG) can improve the reliability of AI systems by retrieving information from trusted documents instead of relying solely on a language model's internal knowledge.



-Project Background

Babcock Insider began as my submission for the Babcock Tech Week Pitchathon, where the challenge was to build a solution capable of solving a real problem within the university community.

And i actually remembered a real problem I noticed. Students often rely on unofficial WhatsApp messages, hearsay, or outdated information when looking for answers to questions about university policies. Whether it was registration procedures, hostel regulations, dress code requirements, or academic rules, finding accurate information usually meant manually searching through a lengthy handbook or asking someone else, who might not always be correct.

At the same time, I was completing NVIDIA's Building RAG Agents learning program (this was a driving factor btw) and wanted to apply those concepts to a practical problem rather than simply reproducing tutorial examples.

The result was Babcock Insider: an assistant designed to answer questions using only information retrieved from the official student handbook, reducing hallucinations by grounding every response in documented university policy.

Although the project did not win the Pitchathon, it became one of the projects that influenced my interest in trustworthy AI systems.

At the time, I had not yet learned Git or GitHub, so the project remained on my local machine after the competition. Over the following months I focused on strengthening my foundations in Linux, Bash, Git, GitHub, cloud technologies and cybersecurity through hands on projects and certification study. Once I became comfortable with proper version control and project organization, I revisited Babcock Insider, cleaned up the codebase, documented the project properly and im finally publishing it.

Looking back, publishing the project months later (i started this project around march) turned out to be just as valuable as building it. It allowed me to revisit earlier decisions, improve the implementation, and better understand the technologies I had used.


- Why I Built This

This project wasn't built simply to make another chatbot.

It was built to answer a question I kept asking myself while learning about Large Language Models:

How can an AI system remain useful without inventing information when it doesn't know the answer?

because honestly that problem was really personal, i remember asking ai models i dont want to name (im not trying to catch a lawsuit idk how this works) about stuff like best characters in a game i play or school stuff like cut off mark to enter babcock and i just get fed all manner of hallucinations and guesswork from its old pretrained database.

Traditional language models are incredibly capable, but they can also generate confident answers that are completely incorrect.

For an organization's policies, that isn't just inconvenient,it can become misleading.

Missing a registration deadline because an AI invented a date is a real problem.

Giving the wrong hostel policy or disciplinary guideline is equally problematic.

Instead of asking the model to "be more accurate (whipping noise)", I wanted to explore an architecture that changed where the model gets its knowledge.

Retrieval Augmented Generation (RAG) offered that solution.

Rather than expecting the model to remember university policies, the application first searches the official handbook for relevant sections, retrieves the most relevant passages, and only then asks the language model to generate a response using that retrieved context.

If the information cannot be found, the assistant is instructed to say so and direct the student to the Student Affairs Office rather than fabricate an answer.

That design choice became the foundation of the project and aligns with my growing interest in building trustworthy AI systems that prioritize accuracy over confidence.

---

-The Problem

Students(especially freshers) frequently need quick answers to questions such as:

 What is the registration deadline?
 What is the university's dress code?
 What are the hostel regulations?
 What happens if a student misses a required payment?
 Which office handles a particular issue?

While all of this information exists inside the official student handbook, the handbook is lengthy and not designed for conversational search.

As a result, students often depend on unofficial explanations from friends, WhatsApp groups, or social media discussions, increasing the likelihood of misinformation.

General purpose AI models don't completely solve this problem because they are not aware of institution specific policies and may confidently generate incorrect answers.

The challenge was therefore not just to build a chatbot it was to build one that could justify its answers using trusted institutional documentation.



-The Solution

Babcock Insider uses a Retrieval-Augmented Generation (RAG) architecture to separate knowledge retrieval from language generation.

Instead of sending a user's question directly to the language model, the application first performs a semantic search over vector representations of the official handbook.

The retrieved handbook sections are then provided to the language model as context before it generates a response.

This means the model is encouraged to answer only from retrieved university documentation rather than relying on general knowledge.

To increase transparency, the application also displays the handbook pages used to generate each answer, allowing users to verify the source themselves.

This approach improves reliability while encouraging users to treat the assistant as a gateway to official documentation rather than a replacement for it.
(this part is very important)


-Key Features

1. Retrieval-Augmented Generation (RAG)
  
  Instead of relying entirely on the language model's internal knowledge, the assistant retrieves relevant sections of the official student handbook before generating a response. This significantly reduces the likelihood of unsupported or fabricated answers.

2. Semantic Search with FAISS

  Questions are matched based on meaning rather than exact keywords. This allows users to ask natural questions without needing to know the exact wording used in the handbook.

3. Grounded Responses

  Every response is generated using retrieved handbook content, ensuring that answers remain tied to official university documentation. this actually prevents ai hallucinations.

4. Source Verification

  Users can expand a source verification panel to view the handbook pages used to generate each response, making the system more transparent and easier to trust.

5. Persistent Vector Database

  The handbook is indexed only once. After the initial indexing process, embeddings are stored locally using FAISS, allowing subsequent launches to load almost instantly without rebuilding the database.

6. Simple Administrative Workflow

  An administrator can rebuild the knowledge base directly from the Streamlit interface whenever the handbook is updated.

7. Responsive Conversational Interface

  Built with Streamlit's chat components to provide a familiar conversational experience while keeping the interface intentionally simple.

-Technology Stack

I intentionally chose technologies that allowed me to understand each stage of a modern Retrieval Augmented Generation pipeline instead of relying on an all-in-one framework.


 Python:  The primary language used throughout the project because of its mature AI ecosystem and extensive library support. 

 Streamlit:  Allowed me to build an interactive interface quickly without needing frontend frameworks, which allowed me to focus on understanding the RAG pipeline itself.

 LangChain: I used this to orchestrate the retrieval pipeline, prompt templates and document processing while exposing myself to common AI application design patterns.

 NVIDIA AI Endpoints:  this provided access to Mistral Large 3 and NVIDIA Embeddings without managing GPU infrastructure locally and aligned with the concepts introduced in NVIDIA's Building RAG Agents course.

 FAISS: I used this as the local vector database to perform efficient semantic similarity search across handbook chunks. It was lightweight, easy to integrate and appropriate for a single document application.

 PyPDFLoader: This extracted text from the official handbook while preserving useful metadata such as page numbers for citation. 

 RecursiveCharacterTextSplitter:This broke the handbook into overlapping chunks to improve retrieval quality while preserving context between sections.

 python dotenv:This kept sensitive API keys outside the source code and prepared the project for version control.

 Git & GitHub: I introduced this later while revisiting the project, allowing me to version, document and publish the application properly after completing the initial implementation.


- How It Works

From a user's perspective, asking a question appears simple. Behind the scenes, however, several steps occur before an answer is generated.

1. The handbook is processed

During the first run, the application loads the official student handbook using PyPDFLoader.

The document is converted into individual pages while preserving metadata such as page numbers.


2. The handbook is divided into smaller sections

Large Language Models perform better when working with focused pieces of text rather than entire documents.

To achieve this, the handbook is split into overlapping chunks using `RecursiveCharacterTextSplitter`.

Each chunk is approximately 1000 characters long with a 200 character overlap to preserve context across neighbouring sections.


3. Embeddings are generated

Each chunk is transformed into a numerical vector using NVIDIA Embeddings.

Unlike traditional keyword search, embeddings capture semantic meaning.

This allows questions such as:

"What happens if I miss registration?"

to retrieve information even if the handbook never uses that exact wording.

4. FAISS creates a searchable vector database

The generated embeddings are stored locally inside a FAISS index.

Rather than recreating embeddings every time the application starts, the database is saved and loaded on subsequent launches, reducing startup time significantly.


5. A student asks a question

When a question is submitted through the Streamlit interface, the application converts that question into its own embedding.

FAISS compares this embedding against every handbook chunk and retrieves the sections with the highest semantic similarity.


6. Context is sent to the language model

Instead of asking the model to answer from memory, the retrieved handbook passages are included in the prompt.

The language model therefore answers using institutional documentation rather than unsupported assumptions.

This retrieval step is what distinguishes a RAG application from a conventional chatbot.

7. The response is returned

The assistant generates its answer and presents the handbook references used during retrieval.

Providing these references allows users to verify the original source themselves, increasing transparency and trust.

- Why this architecture matters

One of the most valuable lessons I took away from this project is that building AI systems is often less about selecting the most powerful model and more about designing the flow of information.

Rather than trying to make an LLM "know everything", this architecture gives it access to the right information at the right time.

That design philosophy has influenced how I think about building reliable AI systems and is something I want to continue exploring as Im moving towards cloud engineering, cloud security and secure AI infrastructure.

- Installation

This project was developed using Python and Streamlit. The following steps reproduce the environment used during development.

Prerequisites

- Python 3.11 or later
- Git
- An NVIDIA API Key

Clone the Repository


git clone https://github.com/Samashoulu/Babcock-Insider.git
cd Babcock-Insider


Create a Virtual Environment

so yh the first version of this project was developed using globally installed packages (one of the mistakes Ill talk about later in this README), but ive updated the repository to use a proper virtual environment.


python -m venv .venv


Activate it

.venv\Scripts\activate


Install Dependencies


pip install -r requirements.txt

Create a `.env` file in the project root.

NVIDIA_API_KEY=your_api_key_here

Add the Handbook

Place the official student handbook inside:

data/

The file should be named:

Babcock_Handbook.pdf

Run the Application

streamlit run app.py

When the application opens,

Click

Index / Reload Handbook

The first run may take a minute because the handbook is being processed and converted into vector embeddings.

Once indexing completes, the FAISS database is stored locally.

Future launches load the existing index almost instantly though

- Errors & Challenges Encountered

The application itself is relatively small, but building it exposed me to many practical problems that aren't covered in tutorials at all.

1. LangChain Package Restructuring

One of the biggest challenges came from changes within the LangChain ecosystem.

Many tutorials referenced imports that no longer existed by the time I started debugging the application.

things like:

- `langchain-community`
- `langchain-classic`
- `langchain-core`
- `langchain-text-splitters`

As a result, imports that worked in older examples produced errors in newer versions.

Rather than simply copying different code until it worked, I spent time understanding why the packages had been separated and how the new structure fit together.

That experience taught me an important lesson about AI development:

AI frameworks evolve rapidly, so understanding documentation is often more valuable than memorising code.e experience

2. Python Environment Management

When i was building the project, I had a very modest experience with Python environments.

so what happened was that I created a virtual environment, but i  didn't fully understand how it worked.

I accidentally installed every package globally instead of inside the virtual environment.

Eventually when i realized why i had so many errors and why the packages i very obviously installed already was saying i havent installed shi shi, I just abandoned the virtual environment entirely and used the global like that.

Only later, while learning Git, Python project structure and software development practices, did I understand why isolated environments matter.

Revisiting this project gave me the opportunity to correct that mistake by documenting dependencies properly and making the application reproducible.

---

3. File Path Problems

As the project became more organised, I moved assets into dedicated folders like:

assets/

and

data/

This immediately introduced file path errors because the application still expected files to exist in their original locations.

Updating the code to use consistent project-relative paths made the project easier to share and maintain.



4. Port Conflicts

While testing the Streamlit application, I encountered a situation where the default development port was already in use.

Learning how to identify running processes and restart the application became part of my development workflow(i didnt know all i had to do was press ctrl+c to terminate T.T).

5. Learning Git After the Project Was Finished

When I originally built Babcock Insider, I didn't know how to use Git or GitHub.

The project remained on my laptop for months because I simply didn't know how to publish it properly.
but after beginning my cloud engineering and cybersecurity learning roadmap i returned to organise the repository, improve the documentation and finally make the project public.

because of that delay, i was able  to learn from that project 10* more.

- Lessons Learned

Looking back, this project taught me far more than Retrieval Augmented Generation.

It became a practical introduction to software engineering, documentation, reproducibility and maintaining AI applications.

Some of my biggest takeaways were:

- AI applications are only as trustworthy as the information they retrieve.

- Good project organisation becomes increasingly important as applications grow.

- Environment management is essential for reproducible software.

- Building a working application is only one part of software development. Documenting, maintaining and sharing it are equally important.

* Enterprise Evolution

Although Babcock Insider was designed around a single university handbook, the architecture reflects ideas that can be applied to much larger knowledge systems.

One of the parts I enjoyed most while building this project was realizing that the underlying architecture isn't limited to answering university policy questions. The same design pattern could be adapted to organizations that need trustworthy access to internal knowledge without exposing confidential information or relying on unsupported AI responses.

Instead of changing the application itself, what you would have to do is just replacing local components with enterprise grade infrastructure.

- Document Management

Babcock Insider indexes a single PDF stored locally.


data/Babcock_Handbook.pdf


In an enterprise environment, documents would instead come from continuously updated sources such as:

- SharePoint
- Confluence
- Azure Blob Storage
- Amazon S3
- Google Cloud Storage
- Internal document management systems

Instead of manually clicking Index Handbook, an automated ingestion pipeline could monitor these sources for changes and rebuild the vector index whenever new documents become available.

- Vector Database

This project uses FAISS because it is lightweight and simple to deploy, which makes it good for local deployment.
For larger deployments containing hundreds of thousands or millions of documents, FAISS would be replaced by a managed vector databases like:

- Pinecone
- Qdrant
- Milvus
- Azure AI Search

These platforms support distributed indexing, horizontal scaling and high availability, making them far more suitable for production environments.


-Model Hosting

This project uses NVIDIA AI Endpoints to access Mistral Large 3.

For organizations handling confidential information, external API endpoints wont satisfy security or compliance requirements.

An enterprise deployment would host models privately using technologies like:

- NVIDIA NIM
- Azure AI Foundry
- Azure OpenAI Service
- Self hosted open source models

- Authentication and Authorization

Every user currently has access to the same information because the student handbook is public.

Within an organization, different employees should have access to different knowledge.(principle of least priviledge hehe)

Future implementations can integrate with identity providers like:

- Microsoft Entra ID (Azure Active Directory)
- Okta
- Auth0

- Security

My long term interest is securing AI systems.

If this project evolved beyond a university assistant, security would become just as important as retrieval quality.

how i would implement security into this project: 

- Secret management through Azure Key Vault instead of local .env files.
- Encrypted document storage.
- Audit logging for every retrieval request.
- User authentication.
- Document level permissions.
- Prompt injection protection.
- Input validation.
- Output filtering.
- Rate limiting.
- Monitoring and alerting.

- Cloud Deployment

I would definitely revisit this project when ive really gone into cloud and ive started making cloud projects

These additions would transform the application from a local prototype into a cloud-native AI service capable of supporting many concurrent users.

- Demo

The repository has screenshots demonstrating the application interface.

I also added a demo video.

Looking back, I'm happy that I didn't  leave the project on my laptop after the Pitchathon becaus honestly i was devastated with my loss. 


 Author

Samuel Asaolu

Cloud Engineering • Cloud Security • Building Secure AI Systems

GitHub: https://github.com/Samashoulu

LinkedIn: linkedin.com/in/samuel-asaolu-97a25b3a8
