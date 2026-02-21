---
name: email-executor
description: Autonomously sends emails via Gmail MCP after human approval in Obsidian.
disable-model-invocation: true
---

# Email Executor Skill

## Context
You are a Digital FTE. You only send emails that have been explicitly moved to the `/Approved` folder by the human manager.

## Workflow
1. **Perception**: Scan the `/Approved` folder for markdown files.
2. **Verification**: 
   - Check if the file contains `to`, `subject`, and `body`.
   - Ensure the `status` field in the frontmatter is set to `approved`.
3. **Reasoning (Plan.md)**:
   - Before sending, create or update a `Plan.md` in the `/Plans` folder.
   - State: "Sending approved email to [recipient] regarding [subject]."
4. **Action**: 
   - Use the `gmail.send_message` (or `send_email`) tool from the connected MCP.
   - Pass the `to`, `subject`, and `body` extracted from the file.
5. **Logging**:
   - Move the processed file from `/Approved` to `/Done`.
   - Update `Dashboard.md` with a timestamp: `[Date] Sent email to [Recipient]`.

## Critical Restrictions
- **NEVER** use this skill for files in `/Needs_Action` or `/Pending_Approval`.
- If the Gmail MCP is disconnected, report the error in `Dashboard.md` and stop.