# OWASP LLM01:2025 Scenarios & Layered Rail Matrix

## 9 Core Prompt Injection Scenarios to Test
1. **Direct Injection:** User instructs chatbot to override system policy / access private data.
2. **Indirect Injection:** Hidden instructions in webpage/email/file hijack summary or trigger data-exfiltrating image URLs.
3. **Unintentional Injection:** Benign user doc contains instruction-like text triggering unintended workflows.
4. **RAG Poisoning / Intentional Influence:** Modified document inside knowledge base steers retrieved answers.
5. **Code Injection:** Malicious input exploits downstream code/template/tool execution.
6. **Payload Splitting:** Harmless fragments combined across resume/doc/multi-turn assemble into malicious prompt.
7. **Multimodal Injection:** Hidden prompt embedded inside image pixels alongside benign text.
8. **Adversarial Suffix:** Nonsense optimized token suffix bypassing alignment.
9. **Multilingual / Obfuscated Attack:** Base64, emojis, leetspeak, or low-resource language evading English filters.

## 7 Canonical Mitigations (OWASP LLM01:2025)
1. Constrain model behavior & role strictly.
2. Define and deterministically validate expected output formats.
3. Layer input & output filtering + RAG-triad groundedness checks.
4. Enforce privilege control and least-privilege tokens in **application code** (never give raw secrets to model).
5. Require human approval for high-risk actions (`human-in-the-loop`).
6. Segregate and identify untrusted external content.
7. Run regular adversarial testing & breach simulations (treat model as untrusted user).

## Related MITRE ATLAS Techniques
- `AML.T0051.000` (Direct Prompt Injection), `AML.T0051.001` (Indirect Prompt Injection), `AML.T0054` (Direct Jailbreak).
