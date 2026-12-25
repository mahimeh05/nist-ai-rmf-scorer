# nist-ai-rmf-scorer
A Policy-as-Code compliance scorer for NIST AI RMF 1.0 with weighted function scoring, strict human-override guardrails for high-stakes AI systems, and automated audit reports/
## How It Works
Structured as three layers of nested dictionaries:
1. **Outer dictionary**: The whole AI system (metadata such as `system_name`)
2. **`controls` dictionary:** One key for each of the 4 NIST framework functions (`govern`, `map`, `measure`, `manage`)
3. **Innermost dictionary:** Each NIST function has its own dictionary of internal `true`/`false` compliance checks.
### `rmf_scorer.py`
**Scoring Weights**
Weights depends on how an organization decides to prioritize the four functions based on what the AI system does
- **MEASURE/MANAGE(30% each)**: gets the heavier weight because active testing and runtime safety are the main priorities for an autonomous security team. If any audio or human override errors occur, its impact could be dangerous 
- **GOVERN/MAP(20%)**: accountability, ownership, and documenting are important, just not as important as the above guardrails. 
- *Note: These weights are bound to change depending on the project that is being auditing 
**Core Functions**
- **`load_system(path)`:** Safely opens and closes `system.json`, using `json.load(f)` to convert the plain-text JSON into nested Python dictionaries.
- **`audit_sytems(system)`:** The NIST AI RMF Logic:
    1. Loop through each of the 4 NIST functions(govern, map, measure, manage) using the weights outlined above
      - For each check, it counts how many True checks there are and dividends that number by the total checks done. It multiplies that ratio by the weight 
      - Any False check is added to a failed_checks lists in order to keep track of any lost points
    2. Human override hard guardrail:
      - Turning off human override immediately forces a high stakes AI system to be at a CRITICAL risk
      - This policy is strictly enforced, not matter the total risk score
    3. Categorize the score
        - >=80: LOW
        - >=60: MEDIUM
        - >60: HIGH
- **`render_markdown(result)`:** Formats the results dictionary into a readable Markdown audit report and saves it to `audit_report.md`.
