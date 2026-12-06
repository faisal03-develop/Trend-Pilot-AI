# Gemini Integration

The AI layer uses the official `google-genai` SDK behind a provider abstraction (`app/integrations/ai/provider.py`).

## Configuration

```env
GEMINI_API_KEY=...
GEMINI_TEXT_MODEL=gemini-2.5-flash
GEMINI_IMAGE_MODEL=gemini-2.5-flash-image
AI_PROVIDER=gemini
AI_MAX_RETRIES=2
AI_REQUEST_TIMEOUT_SECONDS=60
```

`AI_PROVIDER=stub` is available for development and tests. The stub never invents live facts; it returns deterministic placeholder content and is clearly identified in status output.

## Structured outputs

Research, content and idea generation request JSON responses validated against Pydantic schemas. Invalid JSON is rejected and retried within the configured limit.

## Prompt versioning

Prompt templates and versions are persisted in `prompt_templates` and `prompt_versions`. System prompts are seeded as version 1; workspace-specific templates are supported.

## Usage and cost logging

Every request logs:

- provider and model
- request type
- input/output/total tokens
- estimated cost
- duration in milliseconds
- status and error message

Usage is exposed through `/ai/usage` and `/ai-usage`, and feeds plan limits.

## Safety

- No source citations are invented.
- Generated content is marked as AI-assisted and must pass human approval before publishing.
- The provider is never called with an API key that is absent; configuration errors fail explicitly.
