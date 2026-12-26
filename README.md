<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/souvikDevloper/souvikDevloper/main/assets/hero-narrow-dark.svg">
  <source media="(max-width: 600px)" srcset="https://raw.githubusercontent.com/souvikDevloper/souvikDevloper/main/assets/hero-narrow-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/souvikDevloper/souvikDevloper/main/assets/hero-dark.svg">
  <img src="https://raw.githubusercontent.com/souvikDevloper/souvikDevloper/main/assets/hero-light.svg" width="100%" alt="Souvik Ghosh, drawn as a KV cache: every slot fills, then everything but the name is evicted. I work on what LLMs should remember, and what they can forget.">
</picture>

I'm a final-year Computer Science student at **IIEST Shibpur**, class of 2027. I build LLM inference and distributed systems, and I fix bugs in the ones everybody uses. I'm looking for 2027 new grad roles in **software, ML systems and research**.

<a href="https://www.linkedin.com/in/souvikdev"><img src="https://raw.githubusercontent.com/souvikDevloper/souvikDevloper/main/assets/linkedin.svg" height="40" alt="Connect on LinkedIn"></a>
<a href="mailto:ghoshsouvik9433@gmail.com"><img src="https://raw.githubusercontent.com/souvikDevloper/souvikDevloper/main/assets/email.svg" height="40" alt="Email me"></a>

## Things I built

<p align="center">
<a href="https://github.com/souvikDevloper/RaftKV"><img src="https://raw.githubusercontent.com/souvikDevloper/souvikDevloper/main/assets/raftkv.svg" width="412" alt="RaftKV: a key-value store in Go, with Raft written from scratch. 51.2K reads a second at 1.63 ms p99 on five nodes."></a>
<a href="https://github.com/souvikDevloper/InferEngine"><img src="https://raw.githubusercontent.com/souvikDevloper/souvikDevloper/main/assets/inferengine.svg" width="412" alt="InferEngine: an OpenAI-compatible LLM server. Its vLLM-backed path keeps 98.8% of raw vLLM throughput on an A100."></a>
<a href="https://github.com/souvikDevloper/TraceFlow"><img src="https://raw.githubusercontent.com/souvikDevloper/souvikDevloper/main/assets/traceflow.svg" width="412" alt="TraceFlow: a tracing backend that keeps every slow or failed request and samples the rest. Takes in 128.8K spans a second."></a>
<a href="https://github.com/souvikDevloper/kvbridge"><img src="https://raw.githubusercontent.com/souvikDevloper/souvikDevloper/main/assets/kvbridge.svg" width="412" alt="KVBridge: moves a small model's KV cache into a bigger one, 3x faster than prefill. Its own quality gates still say no."></a>
<a href="https://github.com/souvikDevloper/nightjar"><img src="https://raw.githubusercontent.com/souvikDevloper/souvikDevloper/main/assets/nightjar.svg" width="412" alt="Nightjar: AI agents that moved 69 test files from Jest to Vitest alone in six hours, and refused the 6 they couldn't prove."></a>
<a href="https://github.com/souvikDevloper/chaar-minute"><img src="https://raw.githubusercontent.com/souvikDevloper/souvikDevloper/main/assets/chaar-minute.svg" width="412" alt="Chaar Minute: when a heart stops, it finds the trained neighbour who can walk there first. Real SOS to alert in 0.5 seconds."></a>
</p>

<details>
<summary><b>How I measured these numbers</b></summary>
<br>

| Project | Result | Setup |
|---|---|---|
| [RaftKV](https://github.com/souvikDevloper/RaftKV#verified-performance) | 51,151 reads/s, 1.63 ms p99 | YCSB workload C (read-only), five durable nodes on one laptop |
| [InferEngine](https://github.com/souvikDevloper/InferEngine#verified-benchmark) | 975.8 tok/s against 987.4 for vLLM alone | Qwen2.5-7B on an A100, `vllm bench serve`, same GPU and requests |
| [TraceFlow](https://github.com/souvikDevloper/TraceFlow#verified-performance) | 128,833 spans/s, 99.12% delivered | OpenTelemetry `telemetrygen` over gRPC for 10 seconds |
| [KVBridge](https://github.com/souvikDevloper/kvbridge/blob/main/docs/PAPER.md) | 3.07x faster than prefill | Qwen3 0.6B to 1.7B on a T4. It failed both quality gates, so I don't claim it is ready to serve |
| [Nightjar](https://github.com/souvikDevloper/nightjar/blob/main/runs/2026-12-23/report.md) | 69 merged, 6 refused, 6 h 6 min, $3.43 | One unattended run on a fork of react-hook-form |
| [Chaar Minute](https://github.com/souvikDevloper/chaar-minute) | 0.45 s and 0.50 s | Two real SOS presses on the [live app](https://d25i0i5c2snk7t.cloudfront.net) |

</details>

## Code I got merged

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/souvikDevloper/souvikDevloper/main/assets/upstream-narrow-dark.svg">
  <source media="(max-width: 600px)" srcset="https://raw.githubusercontent.com/souvikDevloper/souvikDevloper/main/assets/upstream-narrow-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/souvikDevloper/souvikDevloper/main/assets/upstream-dark.svg">
  <img src="https://raw.githubusercontent.com/souvikDevloper/souvikDevloper/main/assets/upstream-light.svg" width="100%" alt="Merged pull requests: 1 in PyTorch, 4 in NVIDIA NemoClaw, 2 in DuckDB, 1 in Grafana.">
</picture>

| | What I fixed |
|---|---|
| **PyTorch** | An out-of-bounds memory write in `repeat_interleave`, on CPU and CUDA ([#188971](https://github.com/pytorch/pytorch/pull/188971)) |
| **NVIDIA NemoClaw** | Test runs that couldn't tell a real failure from a machine out of memory or disk ([#7168](https://github.com/NVIDIA/NemoClaw/pull/7168)), and three more ([#7466](https://github.com/NVIDIA/NemoClaw/pull/7466), [#8535](https://github.com/NVIDIA/NemoClaw/pull/8535), [#9101](https://github.com/NVIDIA/NemoClaw/pull/9101)) |
| **DuckDB** | Parquet filters that skipped rows holding a matching NaN ([#23944](https://github.com/duckdb/duckdb/pull/23944)), and JSON output for nested VARIANT values ([#23765](https://github.com/duckdb/duckdb/pull/23765)) |
| **Grafana** | MySQL query tags that were stripped before reaching the database ([#127894](https://github.com/grafana/grafana/pull/127894)) |

In review: a GPU barrier race in [FlashInfer](https://github.com/flashinfer-ai/flashinfer/pull/4131) and a faster FP8 path in [TensorRT-LLM](https://github.com/NVIDIA/TensorRT-LLM/pull/15928).

## Competitive programming

<p align="center">
<a href="https://leetcode.com/u/souvikdevloper/"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/souvikDevloper/souvikDevloper/main/assets/leetcode-dark.svg"><img src="https://raw.githubusercontent.com/souvikDevloper/souvikDevloper/main/assets/leetcode-light.svg" width="270" alt="LeetCode Guardian, rating 2,824, ranked 341st of 897,632, top 0.04%"></picture></a>
<a href="https://codeforces.com/profile/hpqclab"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/souvikDevloper/souvikDevloper/main/assets/codeforces-dark.svg"><img src="https://raw.githubusercontent.com/souvikDevloper/souvikDevloper/main/assets/codeforces-light.svg" width="270" alt="Codeforces Grandmaster, rating 2,599"></picture></a>
<a href="https://www.codechef.com/users/dump_god"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/souvikDevloper/souvikDevloper/main/assets/codechef-dark.svg"><img src="https://raw.githubusercontent.com/souvikDevloper/souvikDevloper/main/assets/codechef-light.svg" width="270" alt="CodeChef 6-star, peak rating 2,307, 48th in India"></picture></a>
</p>

Ratings as of 26 December 2026.

## Research and experience

- **Amazon ML Challenge 2026.** Top 10 team in India. We matched 10M messy business records to 1.7M real businesses and scored 0.9905 on the public leaderboard.
- **Accenture, May to July 2026.** Software Engineering Intern. I built supplier-onboarding services in Java and Spring Boot that handle 1M messages a day.
- **KV-cache eviction in reasoning models.** Which tokens a model can drop while it thinks. Paper in preparation.
- **AI feedback on speech.** How an AI coach should respond when speech recognition gets a word wrong. Study in preparation.

## Toolbox

<picture>
  <source media="(max-width: 600px)" srcset="https://raw.githubusercontent.com/souvikDevloper/souvikDevloper/main/assets/toolbox-narrow.svg">
  <img src="https://raw.githubusercontent.com/souvikDevloper/souvikDevloper/main/assets/toolbox.svg" width="100%" alt="Product: TypeScript, React, Node.js, Java, Spring Boot, FastAPI. Cloud: AWS Lambda, Step Functions, Bedrock, DynamoDB, Docker. Systems: Go, gRPC, Raft, ClickHouse, PostgreSQL, Redis, OpenTelemetry. Models: Python, PyTorch, Transformers, vLLM, LoRA, RAG, LightGBM. GPU: CUDA, Triton, C++, KV caching, continuous batching.">
</picture>
