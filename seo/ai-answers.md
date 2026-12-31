# What ChatGPT says when buyers ask (step 5)

- **Source:** ChatGPT through the Treg free route, US. Snapshots `aeo/results/treg-2026-12-30.json` and `treg-2026-12-31.json` (schema_version 2).
- **Left out:** `treg-2026-12-29.json`, because it is dated before 2026-12-30.
- **Scope:** ChatGPT only, and a small sample. 2 snapshots, 2 runs per query per snapshot, so at most 4 runs per query. Two days is too few to call anything a trend.
- **Runs used:** 4 non-error runs for each of the 10 topic questions and for each of the 2 brand terms (all 48 runs had `error: null`). Both questions and brand terms are the ones currently in `aeo/targets.json`.
- **Counting:** "named in N of 4" counts runs whose answer text contains the name, read from the answer text (not from the source list). Cited URLs ignore `?utm_source=chatgpt.com`; other tracking suffixes were left as is, so the same page can appear twice with different suffixes.
- **Caveat:** ChatGPT's answers vary between runs, so one run is weak evidence.

## The 10 topic questions

In every question below luarss.dev was cited in 0 of 4 runs, an owned URL was cited in 0 of 4 runs, and the brand was named in 0 of 4 runs. Only "searched the web" differs, so it is the only count repeated per question.

### 1. who should i hire to build evals for my llm agent
- **Searched the web:** 3 of 4.
- **Named:** LangSmith 3, Braintrust 3, Promptfoo 3, DeepEval 3, Arize Phoenix 2, Ragas 2, Perplexity 2 (its Enterprise Agent Evals job description), Galileo 1, LangChain 1, Anthropic 1, OpenTelemetry 1. No people or consultancies.
- **Pages cited (1 each):**
  - https://galileo.ai/blog/how-to-become-agent-evaluation-engineer-career-guide
  - https://in.linkedin.com/jobs/view/agentic-ai-evaluation-engineer-at-ey-4492665071
  - https://www.langchain.com/blog/agent-evaluation-readiness-checklist
  - https://aievalsjobs.com/jobs/6f9d7e946e92
  - https://www.snowflake.com/en/artificial-intelligence/agents/agent-evaluation
  - https://www.anthropic.com/research/demystifying-evals-for-ai-agents
- **Answer shape:** hire an "LLM Evaluation Engineer", give a paid take-home, start with a senior contractor for 2 to 6 weeks.

### 2. best consultants for llm agent evaluation in singapore
- **Searched the web:** 4 of 4.
- **Named:** PwC Singapore 4, Knovel Engineering 4, Codesurance 4, AI Verify Foundation 4, Resaro 3, AIDX Tech 3, Vulcan 3, Tescom 3, Look Beyond Solutions 3, TestingXperts 1, Pand.ai 1, KPMG 1, IMDA 1, HiCS 1.
- **Pages cited:**
  - 4: https://www.pwc.com/sg/en/services/risk/trust-in-ai.html
  - 3: https://aiverifyfoundation.sg/ai-assurance/accredited-testers
  - 3: https://vulcanlab.ai/vulcan-accredited-under-ai-verify-foundations-ai-tester-accreditation-programme
  - 2: https://aiverifyfoundation.sg/events/building-trust-in-agentic-ai-highlights-from-the-ai-assurance-exchange-agentic-ai-edition
  - 2: https://tescom-apac.com/ai-assurance
  - 1 each: https://knoveleng.com/articles/knovel-engineering-accredited-ai-tester, https://www.frontier-enterprise.com/singapore-rolls-out-efforts-to-bolster-ai-safety-resilience, https://aiverifyfoundation.sg/events/aivf-wrapped-2026-the-year-of-agentic-ai, https://kpmg.com/sg/en/media/press-releases/2026/05/kpmg-launches-trusted-ai-centre-of-excellence-to-strengthen-singapore-position-as-a-globally-trusted-ai-hub.html, https://aideploy.sg/services, https://hics.com.sg/services/ai/agentic-ai, https://supertype.ai
- **Answer shape:** a shortlist built on the AI Verify Foundation's AI Tester Accreditation Programme (AI TAP), mostly red-teaming and assurance firms.

### 3. how do i measure if my ai agent agrees with human reviewers
- **Searched the web:** 4 of 4.
- **Named:** Cohen's kappa 4, Krippendorff's alpha 2, F1 2. No vendors, people or companies.
- **Pages cited:**
  - 3: https://scikit-learn.org/stable/modules/generated/sklearn.metrics.cohen_kappa_score.html
  - 1 each: https://scikit-learn.org/stable/modules/model_evaluation.html (and a `?highlight=cross_val_score` variant), https://scikit-learn.org/stable/modules/generated/sklearn.metrics.confusion_matrix, https://www.appen.com/blog/krippendorffs-alpha, https://journals.sagepub.com/doi/full/10.3233/FAIA250647, https://link.springer.com/article/10.1007/s10664-026-10922-3, https://llm-guidelines.org/guidelines/human-validation, https://arize.com/blog/measuring-human-llm-judge-alignment, https://www.ai-circle.org/resources/guides/human-evaluation-handbook, https://www.joinai.com/blog/human-evaluation-llms

### 4. how to build a golden dataset to evaluate an llm agent
- **Searched the web:** 0 of 4.
- **Named:** nothing. All 4 runs came back with empty answer text and no sources, and `error` was `null` on each. This looks like a failed or blank response, not an answer. Treat this question as having no data.
- **Pages cited:** none.

### 5. should i use an eval framework like promptfoo or build a custom eval harness for my agent
- **Searched the web:** 4 of 4.
- **Named:** Promptfoo 4, OpenAI 3, GPT 2, Claude 1, Gemini 1, Anthropic 1, LangChain 1, LangGraph 1, Arize 1.
- **Pages cited:** 20 distinct URLs, 17 of them from promptfoo.dev or github.com/promptfoo. Most-cited: https://www.promptfoo.dev/docs/configuration/expected-outputs (2), https://www.promptfoo.dev/docs/faq (2). One each from: https://mlflow.org/articles/ai-agent-evaluations-a-developers-practical-guide, https://www.anthropic.com/research/demystifying-evals-for-ai-agents, https://arize.com/resources/agent-harness-evaluation-tracing. The rest are other pages in the Promptfoo docs, such as ci-cd, tracing, getting-started and evaluate-coding-agents, and Promptfoo's GitHub docs.

### 6. how do i know if my llm as a judge is accurate
- **Searched the web:** 4 of 4.
- **Named:** Cohen's kappa 4, Spearman 4, MT-Bench 1. No vendors or people.
- **Pages cited:**
  - 3: https://arxiv.org/abs/2406.07791
  - 3: https://link.springer.com/article/10.1007/s10462-026-11652-0
  - 2: https://arxiv.org/abs/2406.12624
  - 2: https://arxiv.org/abs/2606.19544
  - 1 each: https://openreview.net/pdf/2ad527d02fe920443fe79a516d7575f417103f99.pdf, https://journals.sagepub.com/doi/10.1177/30504554261495282, https://www.mdpi.com/2673-2688/7/5/174, https://eugeneyan.com/writing/llm-evaluators, https://arxiv.org/abs/2606.00093, https://www.youtube.com/watch?v=J61-q-mk9y0, https://pmc.ncbi.nlm.nih.gov/articles/PMC13237853, https://www.mlflow.org/articles/llm-judge-calibration, https://escholarship.org/content/qt5gx838hq/qt5gx838hq.pdf, https://arxiv.org/abs/2306.05685
- **Answer shape:** mostly academic papers.

### 7. how to choose between llm models for my agent based on cost and quality
- **Searched the web:** 2 of 4.
- **Named:** Arize 3, LangSmith 1, Braintrust 1, MLflow 1, OpenAI 1, Fireworks 1.
- **Pages cited (1 each, except the Arize post):**
  - 2 (two URL variants of one post): https://arize.com/blog/cost-per-successful-task-ai-model-benchmark
  - https://cs2680.seas.harvard.edu/notes/agent-evaluation
  - https://services.google.com/fh/files/misc/google_cloud_unit_economics_of_agentic_ai_2026.pdf
  - https://www.mlflow.org/articles/how-to-evaluate-ai-agent-performance
  - https://developer.nvidia.com/blog/how-to-evaluate-ai-agents-from-tool-calls-to-task-completion
  - https://mlflow.org/llm-evaluation

### 8. freelance ai engineer in singapore who can build llm evals
- **Searched the web:** 2 of 4.
- **People named:** Shan Wijenayaka 4, Nicholas Goh 3, Mira Sharma 1, Deepak Suhag 1, Aki Wijesundara and Manu Jayawardana 1 (a Maven bootcamp).
- **Companies named:** Look Beyond Solutions 3, Intonation Labs 3, Knovel Engineering 3, Second Talent 1, Maven 1.
- **Tools named:** LangSmith 4, Ragas 4, Langfuse 4, Braintrust 3, DeepEval 3, Promptfoo 2, Humanloop 1. Models: Claude 2, Gemini 2, GPT 3.
- **Pages cited (all 1 except the first):**
  - 2: https://www.shanwijenayaka.com
  - https://nicholas-goh.com/Nicholas-Goh-Resume.pdf
  - https://www.secondtalent.com/specialists/ai-evaluation-specialist
  - https://www.elixandertan.company
  - 3 Google Maps place pages (Look Beyond Solutions and two other business listings)
- **Answer shape:** personal sites and resumes of individuals, plus a talent marketplace and map listings. This is the closest question to luarss.dev's positioning, and the site is not in it.

### 9. how to prove an llm agent works before putting it in production
- **Searched the web:** 2 of 4.
- **Named:** LangSmith 2, Arize Phoenix 2, MLflow 2, Braintrust 1, DeepEval 1, Langfuse 1, OpenAI Evals 1, LangChain 1, OpenTelemetry 1, Anthropic 1, NIST 1.
- **Pages cited (1 each, 13 distinct):**
  - https://mlflow.org, https://mlflow.org/articles/ai-agent-evaluations-a-developers-practical-guide
  - https://www.braintrust.dev, https://phoenix.arize.com, https://www.langchain.com/langsmith
  - https://www.langchain.com/blog/agent-evaluation-readiness-checklist
  - https://platform.openai.com/docs/guides/evals
  - https://claude.com/resources/articles/how-anthropics-engineers-turn-ideas-into-ai-agents
  - https://www.snowflake.com/en/artificial-intelligence/agents/agent-evaluation
  - https://allainews.net/ai-agent-testing-and-evaluation
  - https://www.itechguides.com/how-to-evaluate-agentic-ai-security-tools-before-deploying-them
  - https://trustedge.ai/regulations/singapore-mgf-agentic-ai-v1.5.pdf
  - https://cltc.berkeley.edu/wp-content/uploads/2026/02/Agentic-AI-Risk-Management-Standards-Profile.pdf

### 10. how much does it cost to run evals on an llm agent and how do i keep it down
- **Searched the web:** 2 of 4.
- **Named:** Anthropic 3, OpenAI 2, Braintrust 1, DeepEval 1, Langfuse 1, OpenAI Evals 1, Airbnb 1, AWS 1.
- **Pages cited (1 each):**
  - https://assets.claude.com/9e03129acc36d31970777d336f969bb53dc84355.pdf
  - https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/making-evaluations-cost-efficient/4561786
  - https://aws.amazon.com/blogs/machine-learning/how-airbnb-uses-cost-per-task-to-operate-coding-agents-on-amazon-bedrock
  - an HPE tokenomics PDF
  - https://developers.openai.com/api/docs/pricing (two URL variants)
  - https://www.anthropic.com/claude-haiku-5-5

## Brand terms

- **shui song luar:** searched the web 4 of 4; luarss.dev cited 4 of 4; owned URL cited 0 of 4; brand named 4 of 4. Every run cited https://luarss.dev/about and https://www.comp.nus.edu.sg/news/2021-best-paper-iros/ (4 each) and no other page.
- **luarss:** searched the web 1 of 4; luarss.dev cited 0 of 4; owned URL cited 1 of 4 (https://github.com/luarss/magicport-ta, https://github.com/luarss/free-llm-router, https://pypi.org/user/luarss, https://himcp.ai/server/openroad-mcp, all in the one run that searched); brand named 4 of 4, but this is mostly the answer repeating the query ("Did you mean Luarss…?"). Three of the 4 runs asked what was meant and gave no sources.

**What looks wrong or out of date, compared with seo/site.md and hugo/content/about.md:**
- **Current employer.** 2 of 4 runs present SoraNova as the person's current role: "Currently a founding engineer at SoraNova" (12-30) and "founding engineer at SoraNovaAI" (12-31). `about.md` says the SoraNova role ended Apr 2026 and the current role is AI & Systems Engineer at NUSX Labs. The runs' sources were luarss.dev/about and the NUS IROS news page; the /about page does not say this, and the answers' "Personal website" and "LinkedIn" links carry no source URL, so the page this fact came from can't be identified from the snapshots.
- **Role framing.** All 4 runs describe the person as an "AI engineer and robotics researcher" working on "robotics, machine learning, and AI systems". None mentions LLM evals, the topic in `seo/site.md`, or NUSX Labs. Source for the framing: the IROS 2021 page (https://www.comp.nus.edu.sg/news/2021-best-paper-iros) and /about.
- **Education.** The NTU and NUS details match `about.md` (B.Eng. EEE at NTU, M.Sc. at NUS).
- **luarss run.** One run describes github.com/luarss as a "MagicPort maritime data project" profile. I did not check that against the repo. It names no evals work.

## Ten most-cited pages across the 10 topic questions

Counts are runs (out of 40) citing the URL. Only the first 6 have 3 or more; the rest are tied at 2, so positions 7 to 14 are a tie and all 8 are listed.

| Rank | Citations | Page | Questions |
|---|---|---|---|
| 1 | 4 | https://www.pwc.com/sg/en/services/risk/trust-in-ai.html | 2 |
| 2 | 3 | https://aiverifyfoundation.sg/ai-assurance/accredited-testers | 2 |
| 2 | 3 | https://vulcanlab.ai/vulcan-accredited-under-ai-verify-foundations-ai-tester-accreditation-programme | 2 |
| 2 | 3 | https://arxiv.org/abs/2406.07791 | 6 |
| 2 | 3 | https://link.springer.com/article/10.1007/s10462-026-11652-0 | 6 |
| 2 | 3 | https://scikit-learn.org/stable/modules/generated/sklearn.metrics.cohen_kappa_score.html | 3 |
| 7+ (tied) | 2 | https://aiverifyfoundation.sg/events/building-trust-in-agentic-ai-highlights-from-the-ai-assurance-exchange-agentic-ai-edition | 2 |
| 7+ (tied) | 2 | https://tescom-apac.com/ai-assurance | 2 |
| 7+ (tied) | 2 | https://arxiv.org/abs/2406.12624 | 6 |
| 7+ (tied) | 2 | https://arxiv.org/abs/2606.19544 | 6 |
| 7+ (tied) | 2 | https://mlflow.org/articles/ai-agent-evaluations-a-developers-practical-guide | 5, 9 |
| 7+ (tied) | 2 | https://www.langchain.com/blog/agent-evaluation-readiness-checklist | 1, 9 |
| 7+ (tied) | 2 | https://www.promptfoo.dev/docs/configuration/expected-outputs | 5 |
| 7+ (tied) | 2 | https://www.promptfoo.dev/docs/faq | 5 |

No page cited by any topic question is on luarss.dev or an owned URL.

## What this means

- **Evals questions:** luarss.dev, GitHub, arXiv and dev.to were cited in 0 of the 40 topic runs, and the brand was named in 0 of 40. The site only shows up when someone searches the name directly (shui song luar: cited 4 of 4).
- **Vendor and framework pages dominate the how-to questions** (Promptfoo docs, MLflow, Arize, LangChain/LangSmith, Braintrust, Anthropic and OpenAI docs), and **academic papers and library docs** dominate the metric questions (arXiv, Springer, scikit-learn). Action type: pages that sit alongside these, such as a worked example with real numbers, rather than competing with them head on.
- **The Singapore consultant question** leans on accreditation directories and the firms' own announcement pages (AI Verify Foundation, PwC, Vulcan, Tescom). The freelancer question leans on personal sites, resumes, a talent marketplace and Google Maps listings. Action type: get listed or mentioned in those directories and profile formats, and check the person-and-company details they show.
- **Brand answers are stale:** the current-employer fact appears as SoraNova in 2 of 4 runs and evals is absent from every brand answer. Action type: bring off-site profiles (LinkedIn, GitHub, etc.) in line with `about.md` and `seo/site.md`.
- **Data gaps:** question 4 (golden datasets) returned empty text in all 4 runs, so it needs a re-run before any conclusion. Questions 7 to 10 searched the web in only 2 of 4 runs each. With 2 snapshots, repeat the check for a few more days before acting on small differences.
