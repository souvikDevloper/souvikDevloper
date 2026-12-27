<p>
<a href="https://www.linkedin.com/in/souvikdev"><picture>
  <source media="(max-width: 600px)" srcset="https://raw.githubusercontent.com/souvikDevloper/souvikDevloper/main/assets/hero-narrow.svg">
  <img src="https://raw.githubusercontent.com/souvikDevloper/souvikDevloper/main/assets/hero.svg" width="100%" alt="Souvik Ghosh. LLM inference and distributed systems. Open to 2027 new grad roles. Codeforces Grandmaster 2,599, LeetCode 2,824 (top 0.04%), CodeChef 6-star 2,307. Code merged in PyTorch, NVIDIA NemoClaw, DuckDB and Grafana.">
</picture></a>
</p>

I'm a final-year Computer Science student at **IIEST Shibpur**, class of 2027. I build LLM inference and distributed systems, and I fix bugs in the ones everybody uses. I'm looking for new grad roles in **software, ML systems and research**.

<a href="https://www.linkedin.com/in/souvikdev"><img src="https://raw.githubusercontent.com/souvikDevloper/souvikDevloper/main/assets/linkedin.svg" height="38" alt="Connect on LinkedIn"></a>
<a href="mailto:ghoshsouvik9433@gmail.com"><img src="https://raw.githubusercontent.com/souvikDevloper/souvikDevloper/main/assets/email.svg" height="38" alt="Email me"></a>

## Merged upstream

| Project | What I fixed |
|---|---|
| **PyTorch** | An out-of-bounds memory write in `repeat_interleave`, on CPU and CUDA ([221d152](https://github.com/pytorch/pytorch/commit/221d1520eb39d7c8ddb517ad61991ab0a9befd69)) |
| **NVIDIA NemoClaw** | Test runs that couldn't tell a real failure from a machine out of memory or disk ([#7168](https://github.com/NVIDIA/NemoClaw/pull/7168)), plus [three more](https://github.com/NVIDIA/NemoClaw/pulls?q=is%3Apr+author%3AsouvikDevloper+is%3Amerged) |
| **DuckDB** | Parquet filters that silently skipped rows holding a matching NaN ([#23944](https://github.com/duckdb/duckdb/pull/23944)), and broken JSON output for nested values ([#23765](https://github.com/duckdb/duckdb/pull/23765)) |
| **Grafana** | MySQL query tags that were stripped before reaching the database ([#127894](https://github.com/grafana/grafana/pull/127894)) |

In review: a GPU race condition in [FlashInfer](https://github.com/flashinfer-ai/flashinfer/pull/4131) and a faster FP8 path in [TensorRT-LLM](https://github.com/NVIDIA/TensorRT-LLM/pull/15928).

## Selected projects

<p align="center">
<a href="https://github.com/souvikDevloper/InferEngine"><img src="https://raw.githubusercontent.com/souvikDevloper/souvikDevloper/main/assets/inferengine.svg" width="412" alt="InferEngine: an OpenAI-compatible LLM server with its own batching scheduler. Its vLLM gateway keeps 98.8% of raw vLLM throughput."></a>
<a href="https://github.com/souvikDevloper/RaftKV"><img src="https://raw.githubusercontent.com/souvikDevloper/souvikDevloper/main/assets/raftkv.svg" width="412" alt="RaftKV: a replicated key-value store in Go with Raft written from scratch. 51K reads a second at 1.63 ms p99."></a>
<a href="https://github.com/souvikDevloper/nightjar"><img src="https://raw.githubusercontent.com/souvikDevloper/souvikDevloper/main/assets/nightjar.svg" width="412" alt="Nightjar: AI agents that migrated 69 of 75 test files from Jest to Vitest, alone, in 6 hours, for $3.43."></a>
<a href="https://github.com/souvikDevloper/chaar-minute"><img src="https://raw.githubusercontent.com/souvikDevloper/souvikDevloper/main/assets/chaar-minute.svg" width="412" alt="Chaar Minute: when a heart stops, it finds the trained neighbour who can walk there first. 0.5 seconds from SOS to alert."></a>
</p>

**See them run:** Chaar Minute [live, no login](https://d25i0i5c2snk7t.cloudfront.net/judge) or [on video](https://youtu.be/_7CSD_OgUhQ) · Nightjar [on video](https://youtu.be/EGfL44aMGwg)

<details>
<summary><b>How I measured these numbers</b></summary>
<br>

| Project | Result | Setup |
|---|---|---|
| [InferEngine](https://github.com/souvikDevloper/InferEngine#verified-benchmark) | 975.8 tok/s against 987.4 for vLLM alone | Qwen2.5-7B on an A100, `vllm bench serve`, same GPU and requests. vLLM does the batching in this mode |
| [RaftKV](https://github.com/souvikDevloper/RaftKV#verified-performance) | 51,151 reads/s, 1.63 ms p99 | YCSB workload C (read-only), five durable nodes on one laptop |
| [Nightjar](https://github.com/souvikDevloper/nightjar/blob/main/runs/2026-12-23/report.md) | 69 merged, 6 refused, 6 h 6 min, $3.43 | One unattended run on a fork of react-hook-form |
| [Chaar Minute](https://github.com/souvikDevloper/chaar-minute) | 0.45 s and 0.50 s | Two real SOS presses on the live app |

</details>

## Research and experience

- **LLM memory research.** Why reasoning models fail to finish when their KV cache is trimmed, and how to stop it. Paper in preparation.
- **Amazon ML Challenge 2026.** Top 10 in India, in a team of three. We matched 10M messy business records to 1.7M real businesses.
- **Accenture, Software Engineering Intern, May to July 2026.** Supplier-onboarding services in Java and Spring Boot, built so that failed messages are recovered and duplicates do no harm.
- **Competitive programming.** [Codeforces](https://codeforces.com/profile/hpqclab) Grandmaster, [LeetCode](https://leetcode.com/u/souvikdevloper/) Guardian (341st of 897,632), [CodeChef](https://www.codechef.com/users/dump_god) 6-star. Ratings as of 26 December 2026.

## Stack

**Languages:** Python, C/C++, Go, Java, TypeScript, SQL<br>
**ML and GPU:** PyTorch, Hugging Face Transformers, vLLM, CUDA, Triton, LightGBM<br>
**Backend and data:** gRPC, FastAPI, Spring Boot, ClickHouse, DynamoDB, OpenTelemetry<br>
**Cloud and tools:** AWS, Docker, Linux, GitHub Actions, Prometheus
