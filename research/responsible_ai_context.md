# Responsible AI context

*Societal and regulatory motivation, not scientific evidence. Wording is quoted only where it
was verified; everything else is paraphrase and labelled as such.*

## EU AI Act — Regulation (EU) 2024/1689, Article 14 (human oversight)

- Article 14 requires that high-risk AI systems be designed so that they can be effectively
  overseen by natural persons.
- **Article 14(4)(b)** (wording verified via the European Commission AI Act Service Desk page
  for Article 14, through search results on 2026-12-16; EUR-Lex blocked automated access): the
  system is to be provided so that the people assigned oversight are enabled, as appropriate and
  proportionate, "to remain aware of the possible tendency of automatically relying or
  over-relying on the output produced by a high-risk AI system (automation bias)", in particular
  for systems that provide information or recommendations for decisions.
- Legal commentary found in the same search (Laux & Ruschemeier; not added to the register,
  abstract-level only) notes that automation bias is the only cognitive bias named in the Act,
  and that proving its occurrence is difficult.
- **Relevance.** The Act asks for *awareness* of over-reliance. It does not tell deployers
  *which* decisions to route to humans when capacity is limited, or how to show that oversight
  improves outcomes. RelianceGuard studies a measurable part of that question. Collab-CXR's
  radiology use case resembles high-risk medical AI, but this project makes **no compliance
  claim**.

## NIST AI Risk Management Framework 1.0 (NIST AI 100-1, 2023)

The framework is voluntary and organised into four functions: Govern, Map, Measure and Manage.
This project is an instance of **Measure** (evaluating the oversight component of a socio-technical
system with documented uncertainty) and informs **Manage** (allocating limited human review).
*Paraphrase from the registry abstract; specific sub-categories were not checked.*

## OECD AI Principles; EC Ethics Guidelines for Trustworthy AI (HLEG, 2019); UNESCO Recommendation on the Ethics of AI (2021)

All three name human oversight or human agency as a principle. The HLEG guidelines list
"human agency and oversight" among their seven requirements. These documents were **not
re-read in this session**: their sites were not fetched. They are cited as well-known context
only, and no specific provision is quoted.

## G20 (December 2026)

A G20 Leaders' Summit took place on 14–15 December 2026. Press coverage (e.g. MPR News / AP,
2026-12-14) reports broad agreement among leaders on the need for AI "guardrails" and calls by
some leaders for strict human oversight. **We could not verify a final declaration text**: no
official document was accessible and the reports predate the summit's close. Nothing in this
project depends on it. The September 2026 "G20 AI Prosperity Objectives" were found in search
results but not read.

## What this project does and does not claim

- It does **not** address frontier-AI alignment, catastrophic risk, AGI safety or autonomous
  agents.
- It provides evidence on one narrow question: whether *targeted* human review, as observed in
  real expert behaviour, improves decisions relative to the AI alone under a fixed review budget.
