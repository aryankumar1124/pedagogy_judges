Ollama Student / Tutor Provider Comparison - Full V3

Experiment:
ollama_student_provider_comparison_full_v3

Design:
- 15 Ollama student models
- 3 tutor providers: OpenAI, Anthropic, Gemini
- 3 repetitions
- 3 questions per parent run:
  - a4_q1
  - a6_q3
  - a7_q3

Total:
- 135 parent runs
- 405 question episodes

V3 protocol:
- deterministic v3 checker
- maximum 15 student attempts
- maximum 14 tutor turns
- attempt 15 uses the final consolidation request when required
- each question episode starts with fresh conversation history
- same student/tutor pairing retained within each parent run

Episode termination counts:
- solved: 25
- threshold_reached: 347
- parse_error: 28
- timeout: 4
- provider_error: 1
- total: 405

Important interpretation:
- threshold_reached means the deterministic v3 checker did not accept a complete
  submission before the stopping limit. It should not automatically be interpreted
  as pedagogical failure.
- parse_error / timeout / provider_error are generation or infrastructure
  interruptions and should not automatically be counted as student failures.

Error notes:
- all 28 parse errors were student/Ollama-side generation errors
- all 4 timeouts were student/Ollama-side timeouts
- the single provider_error was an Anthropic context-length error after the prompt
  exceeded its context limit

Files:
- raw/ : complete raw parent-run JSON files
- ollama_analysis_table.csv : processed analysis table
- ollama_statistics_summary.json : generated summary
- experiment_ollama_full_v3.yaml : exact experiment configuration
- CHECKERS_V3.md : v3 checker/protocol documentation
