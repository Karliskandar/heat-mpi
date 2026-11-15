# Project: Parallel 2D Heat Diffusion with MPI

## Required AI logging rules

For every interaction with an AI tool:

1. Append an entry to llm_log/LOG.md recording:
   - Date and time
   - Team member
   - AI tool and model
   - Complete user prompt (verbatim)
   - Complete AI response (verbatim)
   - Files created or modified, with line ranges

2. Never modify or delete previous log entries.

3. Commit the log together with code changes.

4. If full responses cannot be recorded automatically,
   save the complete conversation transcript manually.

## Development rules

- Follow the official heat_mpi_project.pdf specification.
- Use C++17 or later.
- Explain all implementation decisions.
- Verify numerical correctness before optimization.
- Never assume MPI code is correct without testing.
- All team members must understand the submitted code.