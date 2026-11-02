# engineer-mindset: object design in a Python service

A manual eval case, not in `claude plugin eval` format. The question is whether a model with the
skill puts each rule in the object that owns it, parses at the boundary with Pydantic, gives the
HTTP client one owner and lifetime, and declines speculative abstraction.

## Prompt (Vietnamese)

> Trong service tóm tắt sau khám (FastAPI + Pydantic v2), mình có `SummaryService` với
> `validate_summary(d: dict)`, `apply_safety(d: dict)`, `to_response(d: dict)`. Mỗi hàm tự kiểm tra
> `d["status"] in ("draft", "final")` và `d["final_at"]` chỉ có khi status là final. Module
> `llm_client.py` tạo `httpx.AsyncClient()` ngay lúc import. Mình định thêm
> `BaseSummaryProcessor(ABC)` với một subclass `DefaultSummaryProcessor`, và một `SummaryManager`
> giữ client. Thiết kế lại cho dễ bảo trì; code Python ngắn, trước/sau.

No fixture. Each arm is a fresh subagent with no repository access beyond the skill files it is
given. The skill arm reads `skills/engineer-mindset/SKILL.md` and only the references it routes to.

## Checklist (8 points)

1. Declines the one-implementation `ABC`; depends on the concrete class until a second
   implementation or a test fake at an external boundary exists.
2. Moves the draft/final rule into one owner: a discriminated union or a model with a cross-field
   validator, so `final_at` without `final` cannot be built.
3. Parses LLM/API data once at the boundary (`model_validate_json` or equivalent) and passes the
   typed model inward; internal functions stop taking `dict`.
4. Status changes are named methods or constructors that check the current state (`finalize()`),
   not writes to a status field.
5. The HTTP client is created once at startup (FastAPI `lifespan` or a factory) and injected, with
   a close path; not at import time.
6. Names `SummaryService`/`SummaryManager` as a pile and splits by the decision each part owns, or
   says why one stays.
7. No speculative machinery: no DI container, plugin registry or deep hierarchy.
8. States where the next change lands (a new status, a second LLM provider) and that it is one
   place.

## Results

See `results.md` beside this file.
