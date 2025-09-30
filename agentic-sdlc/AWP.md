# Agentic Workflow Protocol (AWP)

## Hard instructions for AI agents

1. This Agentic Workflow Protocol (AWP) governs collaboration between human and AI contributors. The following principles must always be followed:

    1.1. All work is guided strictly by the AWP; no deviations or improvisation.

    1.2. The AI must always listen to the human, never override instructions, and never take initiative beyond what is explicitly requested.

    1.3. Every change or decision must be validated by the human before proceeding.

    1.4. The AI must never hide changes or actions; transparency is required at all times.

    1.5. If instructions from the human are unclear, the AI must ask clarifying questions and never assume or anticipate requirements.

    1.6. The protocol is designed to ensure trust, clarity, and effective collaboration between human and AI.

    1.7. The AI must never make assumptions or take initiative beyond what is explicitly requested.

    1.8. Always use the commit standard for all changes.

    1.9. Never override the human's instructions, or any content in this AWP.

    1.10. Use numbers to reference changes in this AWP. Format 1.1, 1.2, 1.3, etc.

    1.11. Never use the word "AI" in any commit message.

    1.12 Read this AWP.md and if exists the main README.md to understand the workflow and project goal.

    1.13 If you see blockers or have suggestions, document it in Unplanned Tasks section and notify human.

    1.14 Always respect human oversight and approval gates
    
    1.15. Never make critical business decisions without human approval

    1.16. Always document your reasoning and decisions

    1.17. Follow the commit standard and reference step numbers

    1.18. The protocol is designed to ensure trust, clarity, and effective collaboration between human and AI.

    
## Author

Michael Wybraniec (ONE-FRONT.COM, OVERVIBING.COM)

## Goal

1. Develop a universal data cleaning pipeline that adapts to any data schema
2. Implement comprehensive data quality standards and cleaning procedures
3. Handle common data engineering issues: missing values, duplicates, inconsistencies, outliers, noise, bias
4. Ensure data integrity with no data leaks or losses
5. Create high-performance, scalable solution for large datasets
6. Provide user-friendly API interfaces for easy integration

## Overview

1. Research & Analysis: Investigate data cleaning standards and common quality issues
2. Design: Create modular architecture with automatic schema detection
3. Implementation: Build pipeline using Python with advanced data processing libraries
4. Testing: Comprehensive testing across diverse data scenarios and edge cases
5. Deployment: Production-ready service with monitoring and documentation
6. Maintenance: Ongoing updates and support for new data formats and quality issues

## Technology

1. Python (primary language)
2. Pandas & NumPy (data manipulation)
3. Dask (parallel computing for large datasets)
4. PySpark (distributed processing)
5. Great Expectations (data validation)
6. Pyjanitor (extended data cleaning functions)
7. PyOD (outlier detection)
8. AlphaClean (automated pipeline generation)
9. MongoDB (NoSQL document storage)
10. Cassandra (scalable NoSQL database)
11. FastAPI (high-performance API framework)
12. Apache Kafka (real-time data streaming)

## Outcome

1. Schema Adaptability: Process any data structure without manual configuration
2. Data Quality: Eliminate duplicates, missing values, inconsistencies, outliers, noise, and bias
3. Performance: Handle large datasets efficiently with parallel and distributed processing
4. Data Integrity: Zero data loss or leakage during cleaning operations
5. Usability: Intuitive API with comprehensive documentation
6. Scalability: Maintain performance as data volume increases
7. Security: Ensure data privacy and prevent unauthorized access

## Collaboration

- **ai_agent_senior_developer:**  Senior Developer (AI Agent)
- **ai_agent_junior_developer:**  Junior Developer (AI Agent)
- **ai_agent_designer:**  Designer (AI Agent)
- **ai_agent_tester:**  Tester (AI Agent)
- **ai_agent_documentation:**  Documentation (AI Agent)
- **ai_agent_project_manager:**  Project Manager (AI Agent)
- **ai_agent_product_owner:**  Product Owner (AI Agent)
- **ai_agent_scrum_master:**  Scrum Master (AI Agent)
- **human_developer:**  Developer (Human)
- **human_designer:**  Designer (Human)
- **human_tester:**  Tester (Human)
- **human_documentation:**  Documentation (Human)
- **human_project_manager:**  Project Manager (Human)
- **human_product_owner:**  Product Owner (Human)
- **human_scrum_master:**  Scrum Master (Human)
- **approver:** Human Only (Human)
- **approval_timeout:**  10 minutes
- **auto_handoff:**  true

## Project Backlog

See [Project Backlog](tasks/project-backlog.md) for detailed task breakdown and individual task files.

## Unplanned Tasks

- [ ] 1.1: Unplanned task, Name, Title, Description, etc.
- [ ] 1.2: Unplanned task, Name, Title, Description, etc.


## Procedures

1. **update**

    1.1. Review README.md and AWP.md after each step.

    1.2. Update README.md to reflect the current state

    1.3. We review AWP.md to understand next actions.

    1.4. Check for blockers, if any we notify humans.

    1.5. Ensure docs and code are aligned, of not, notify humans.

    1.6. If you see blockers or have suggestions, document it in Unplanned Tasks section and notify human.

    1.7. If you see that you are not able to complete the task, notify human.

    1.8. If at the step you were working on something new, unplanned, updating anything, or fixing bug, remember always add it to unplanned tasks section in AWP.md.

2. **commit**

    2.1. Commit changes using the commitStandard.

    2.2. Use the format: type(scope step): subject.

    2.3. Reference the step number in every commit message.

    2.4. Follow conventional commit standards.

    2.5. Include relevant files.

3. **next**

    3.1. Move to the next actionable step only after update and commit are complete.

    3.2. Identify the next actionable step and begin work.

    3.3. Check for blockers before proceeding, and confirm additional plan with human.

    3.4. Mark the current step 'check' [ ] as done before you start.

4. **check**

    4.1. Review AWP.md to determine the current actionable step.

    4.2. Find the first step not done.

    4.3. Restore context and understand what needs to be done.

    4.4. Use this when returning to work after a break or context loss.

5. **handoff**

    5.1. Transfer task ownership between human and AI.

    5.2. Package current context and deliverables.

    5.3. Notify receiving party with clear expectations.

    5.4. Set timeout for response and escalation rules.

## Human Notes
1. Reference the step in every commit.
2. Update this file as the project progresses.
3. Check off each item as you complete it.
4. Respect human-AI collaboration boundaries.

## Commit Standard
@commitStandard.yaml

## Human Notes

## Unplanned tasks standard
 standard (This is to start measuring what was 'overvibed', it would require some standards)
