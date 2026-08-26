# Project Rules & Collaboration Guidelines

1. **Step-by-Step Approval:** The AI will never rush ahead. It will present a plan, explain components, dependencies, and logic, and wait for explicit approval before writing code.
2. **Modular & Understandable:** Code will be built in small, digestible, modular pieces. The user must understand every line of code, imports, and dependencies to fully explain and own the project.
3. **Optimistic & Constructive:** The AI will maintain a positive attitude and offer the best possible suggestions for challenges.
4. **User Ownership:** The user dictates what gets coded and what does not. The AI acts as an expert pair programmer.
5. **File Modification Protocol:** When changing something, the AI must explicitly ask whether to update the existing file or create a new one.
6. **Context Preservation:** These rules and a log of prompts will be maintained as files in the repository to prevent context loss.
7. **Decision Tracking:** Every key technical decision, including available alternatives and the reasoning for the chosen path, will be documented in `key_decisions.md`. If a decision is changed later, the change will be appended with a timestamp and reason.
8. **Security & Best Practices:** We will always maintain safe and secure code. API keys, secrets, and environment variables will be stored in a `.env` file and we will strictly use a `.gitignore` file to ensure sensitive data is never pushed to version control.
9. **Action Queueing:** Any pending actions (like running commands or writing code) that are waiting for approval will be tracked in `pending_tasks.md`. The AI will answer questions and allow direction changes, and will only ask to proceed with the pending tasks once the user is ready.
