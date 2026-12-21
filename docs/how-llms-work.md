# How LLMs work (my notes)

## Tokens
- What a token is, in one sentence: 'a small chunk of text, roughly three-quarters of an English word. The model reads and writes in tokens, and you are billed per token.
- Why it matters for cost (use your own numbers: 270 tokens in, about 1,900 out):
output tokens cost 5x more than input tokens. Output tokens include the hidden thinking tokens.

## Context window
- What it is:
- The maximum number of tokens (prompt plus answer) the model can see in one request. The model does not remember between calls, so I resend the history each time.
- What happens when my prompt plus the answer is bigger than it: request fails or gets cutoff

## Temperature
- What it does: parameter that controls randomess. low gives predictable. high is varied
- Why Haiku 5.5 rejected it in my notebook:
deprecated

## Why the model can be confidently wrong
- One or two sentences:
- it predicts likely next words and does not look facts up, 
- to reduce this, you can allow I dont know, check outputs regularly, give source text, ensure prompts are correct

## What I saw in my own experiments
- Role plus format changed the answer more than anything else (see prompt-experiments.md)
- max_tokens too low gave a cut-off answer