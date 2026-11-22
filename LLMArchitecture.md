# LLM Architecture — Transformers, Scaling, and Mixture of Experts

> Purpose: detailed senior/lead/architect interview preparation for modern LLM internals, model architecture, training, scaling, serving, routing, reliability, and trade-offs.

---

## 1. LLM Architecture Overview

### Q1. What are the major components of an LLM architecture?

**Answer:** A production LLM consists of a tokenization and embedding stack, transformer blocks, attention and feed-forward/sub-MLP layers, normalization, residual connections, position representations, an output/unembedding projection, pretraining objective, inference runtime, KV cache, distributed execution, and serving safety layers.

```text
Input text
  -> tokenizer
  -> token embeddings
  -> positional representations
  -> N x transformer blocks
       -> residual + normalization
       -> attention
       -> residual + normalization
       -> dense or MoE feed-forward
  -> final normalization
  -> logits / unembedding
  -> softmax or decoding
  -> detokenizer
```

### Q2. What is a token?

**Answer:** A token is a subword, character, punctuation, or byte sequence chosen by a tokenizer. Token limits do not equal word limits. Multilingual text, code, whitespace, numbers, and special tokens can require different counts.

### Q3. What is a vocabulary?

**Answer:** The vocabulary is the finite set of token IDs. Expansion can improve compression or language coverage but increases embedding and output-projection memory.

### Q4. What is tokenization?

**Answer:** Tokenization converts text into IDs for model processing and converts IDs back to text. Byte-level BPE and SentencePiece-style subword methods are common.

### Q5. What is the embedding table?

**Answer:** The embedding table maps token IDs to dense vectors. It may be tens to hundreds of gigabytes in total model memory and can be sharded with the remaining parameters.

### Q6. What is the unembedding/output projection?

**Answer:** It maps final hidden states to vocabulary logits. It is often tied to input embeddings or uses separate weights. It is a major memory/compute term for large vocabulary models.

### Q7. What is a hidden state?

**Answer:** A hidden state is a vector representation of a token position after each layer. It combines previous context and learned representations.

### Q8. What is model width?

**Answer:** Width is hidden dimension size, often denoted `d_model`. Wider networks provide representational capacity but increase attention projection, MLP, and cache memory costs.

### Q9. What is model depth?

**Answer:** Depth is the number of transformer blocks. Deeper networks enable increasingly abstract representations but add sequential compute and optimization difficulty.

### Q10. What is parameter count versus active parameter count?

**Answer:** Dense models use almost all parameters for every token. Sparse MoE models have high total parameters but activate only selected experts per token. Cost depends on active parameters, memory, dispatch, and communication.

---

## 2. Transformer Mathematical Fundamentals

### Q11. What is an attention score?

**Answer:** Given query `Q`, key `K`, and value `V`:

`Attention(Q,K,V) = softmax(QK^T / sqrt(dk))V`

This lets every position weight relevant context.

### Q12. What is a query, key, and value?

**Answer:**

- Query: what a position wants to find.
- Key: what a position offers.
- Value: what is returned if a key matches.

Linear projections create Q, K, and V from the hidden state.

### Q13. Why scale dot-product attention?

**Answer:** Dot products grow with dimension, potentially making softmax extremely sharp. Dividing by `sqrt(dk)` stabilizes score scale.

### Q14. What is multi-head attention?

**Answer:** The model creates several independent Q/K/V projections and attention heads:

`MultiHead = Concat(head1,...,headh)Wo`

Different heads can learn different patterns, although specialization is not guaranteed.

### Q15. What is self-attention?

**Answer:** Query, key, and value projections derive from the same sequence. It allows tokens to exchange context.

### Q16. What is cross-attention?

**Answer:** Cross-attention queries derive from a target sequence while keys/values derive from an encoder or external sequence. It is common in encoder-decoder models.

### Q17. What is causal masking?

**Answer:** Causal/self-attention blocks a position from attending to later tokens. It ensures autoregressive predictions do not leak future tokens.

### Q18. What is padding masking?

**Answer:** Padding masking prevents padded positions from becoming valid attention context or output. Padding and packing vary across training runtimes.

### Q19. What is attention complexity?

**Answer:** Dense self-attention is O(n²) in time and memory for sequence length n. KV cache and kernels determine memory/latency, especially for long context.

### Q20. What is the softmax output?

**Answer:** Attention softmax normalizes key compatibility scores for a query into weights summing to one.

### Q21. What is the feed-forward/MLP block?

**Answer:** After attention, each token passes through a position-wise MLP, commonly:

`FFN(x) = W2 * activation(W1*x + b1) + b2`

It adds non-linear capacity and is usually most of the dense compute.

### Q22. What is an activation in an LLM?

**Answer:** Modern activations include GELU, SiLU/Swish, ReLU variants, and gated SiLU variants. Gated MLPs use separate projection branches.

### Q23. What is a gated MLP?

**Answer:** It combines a gating projection and an up projection:

`x -> (gate(x) * activation(up(x))) -> down`

It often improves quality compared with a simple two-layer MLP.

### Q24. What is a residual connection?

**Answer:** Residual connections add a block output to its input:

`x = x + Block(x)`

They preserve low-level signals and make gradient flow easier.

### Q25. What is pre-normalization?

**Answer:** Pre-norm applies normalization before attention/MLP:

`x = x + Attention(Norm(x))`

It is common in modern LLMs because it stabilizes deep training.

### Q26. What is post-normalization?

**Answer:** Post-norm applies normalization after residual block composition. It is older and can require stronger warmup or stabilization for deep models.

### Q27. What are RMSNorm and LayerNorm?

**Answer:** RMSNorm normalizes using root mean square and is parameter-efficient; LayerNorm also normalizes mean and variance. RMSNorm is common in modern decoder-only LLMs.

### Q28. What is a transformer block?

**Answer:** A block contains normalization, attention, residual, normalization, dense/MoE feed-forward, and residual. Exact placement varies.

### Q29. What is an encoder?

**Answer:** An encoder produces contextual representations using bidirectional self-attention. It is suited to classification and embeddings.

### Q30. What is a decoder?

**Answer:** A decoder predicts next tokens using causal attention. Modern LLM APIs are predominantly decoder-only.

### Q31. What is an encoder-decoder?

**Answer:** An encoder maps source context to representations. A decoder generates target tokens using cross-attention. It is suitable for translation and structured sequence-to-sequence.

### Q32. What is decoder-only architecture?

**Answer:** A decoder-only model stacks causal attention and MLP blocks. It is general across chat, generation, coding, and reasoning, but encodes prompts using the same autoregressive mechanism.

---

## 3. Position and Context Representations

### Q33. Why does a transformer need positional information?

**Answer:** Attention otherwise often sees a set of token vectors, not token sequence order. Position representations add order or relative distance.

### Q34. What is sinusoidal positional encoding?

**Answer:** Sinusoidal encodings use fixed sinusoidal functions at varying frequencies. They require no learned embeddings but have limitations for modern long-context extrapolation.

### Q35. What is learned positional embedding?

**Answer:** Each position index has a learned vector. It is simple but rarely extrapolates well beyond its training maximum.

### Q36. What is relative position encoding?

**Answer:** Attention bias depends on token distance instead of absolute index. It can improve extrapolation and translation invariance.

### Q37. What is RoPE?

**Answer:** Rotary Positional Embeddings rotate query/key vectors by position-dependent angles. Relative phase encodes relative distance naturally and is common in modern LLMs.

### Q38. What is NTK scaling?

**Answer:** NTK scaling changes RoPE frequency behavior to extend context. It can improve longer-context extrapolation but may harm already modeled positions.

### Q39. What is YaRN?

**Answer:** YaRN scales/interpolates RoPE components to extend context windows. It differs in handling high/low frequencies and requires validation.

### Q40. What is position interpolation?

**Answer:** Position interpolation compresses position indices into the original training range. It can extend context but may lose local resolution.

### Q41. What is ALiBi?

**Answer:** ALiBi applies linearly increasing distance penalties to attention scores. It has strong extrapolation properties and avoids learned position embeddings.

### Q42. What is a context window?

**Answer:** The maximum text/token state represented in model input plus output. It is constrained by architecture, KV memory, kernel support, and latency.

### Q43. What is context length scaling cost?

**Answer:** Dense attention grows approximately quadratically in compute for full attention. KV cache grows linearly with sequence length and batch size.

### Q44. What is sliding-window attention?

**Answer:** Each token attends only to recent local positions. It limits memory/compute but requires stacking or recurrence for distant dependencies.

### Q45. What is sparse attention?

**Answer:** Sparse attention restricts connections using local windows, dilated patterns, block patterns, or learned routing.

### Q46. What is FlashAttention?

**Answer:** FlashAttention changes GPU attention execution to reduce HBM reads/writes and avoid materializing the full QK attention matrix. It improves speed/memory and is commonly fused/triton/CUDA implementation.

### Q47. What is PagedAttention?

**Answer:** PagedAttention stores KV cache blocks in non-contiguous memory, reducing fragmentation and improving serving throughput.

### Q48. What is Multi-Query Attention?

**Answer:** MQA uses one shared key/value head across several query heads. It reduces KV cache but may affect quality.

### Q49. What is Grouped-Query Attention?

**Answer:** GQA groups query heads to share key/value heads. It is a quality/efficiency trade-off between MHA and MQA.

### Q50. What is Multi-Head Attention memory cost?

**Answer:** Each head has independent K/V tensors, increasing KV-cache memory. GQA/MQA reduce it.

### Q51. What is sliding window plus global attention?

**Answer:** Local attention reduces cost while selected global tokens or sliding cache anchors preserve important long-range context.

### Q52. What is linear attention?

**Answer:** Linear attention approximates attention using feature maps or recurrent state, reducing n² cost. Quality and training behavior differ from softmax attention.

### Q53. What is Mamba/SSM?

**Answer:** State-space models process sequences with recurrent linear/state transformations. They offer efficient scaling for some workloads, although hybrid attention/SSM architectures are common.

### Q54. What is a hybrid attention architecture?

**Answer:** A model alternates or combines transformer attention with Mamba/SSM, sliding attention, convolution, or sparse patterns.

---

## 4. Decoder-Only LLM Architecture

### Q55. Explain modern decoder-only block data flow.

**Answer:**

```text
x
 -> RMSNorm
 -> QKV projections
 -> rotary position
 -> grouped/multi-head attention
 -> output projection
 -> residual
 -> RMSNorm
 -> gated dense or MoE MLP
 -> residual
 -> next block
```

### Q56. What is tied embedding?

**Answer:** Input embedding and output projection share weights. It reduces parameters and can improve small-model efficiency, but is not always optimal.

### Q57. What is vocabulary/logit softcap?

**Answer:** It caps logits before sampling to prevent extreme probability and stabilize some architectures.

### Q58. What is zero-shot prompting?

**Answer:** The model receives instruction/context without task examples. Architecture does not inherently reason; instruction-tuning and data determine behavior.

### Q59. What is few-shot prompting?

**Answer:** Demonstrations are placed in context. The model performs in-context learning by conditional patterns, not weight updates.

### Q60. What is instruction tuning?

**Answer:** Supervised fine-tuning trains a pretrained model on instruction-response pairs to follow user intent.

### Q61. What is RLHF?

**Answer:** Reinforcement Learning from Human Feedback collects preference data, trains a reward model or directly optimizes preferences, and aligns policy behavior. Modern variants include DPO and PPO-like methods.

### Q62. What is DPO?

**Answer:** Direct Preference Optimization trains the policy directly from preference pairs without a separate reward model/PPO loop.

### Q63. What is PPO in LLM training?

**Answer:** PPO optimizes a policy against reward while limiting policy shift using clipping/KL constraints.

### Q64. What is supervised fine-tuning vs preference tuning?

**Answer:** SFT teaches demonstrated behavior. Preference tuning teaches desired preference between responses. Both can improve or degrade generalization if data are narrow.

### Q65. What is model merge?

**Answer:** Model merges combine parameter weights or deltas from specialized models. Merge quality may be strong in interpolation tasks but is not guaranteed.

### Q66. What is adapter tuning?

**Answer:** Adapter, LoRA, or small projection tuning updates few parameters. It reduces compute/storage and supports task variants.

### Q67. What is catastrophic forgetting?

**Answer:** Fine-tuning improves target behavior but reduces earlier capabilities. Replay, regularization, adapter methods, and continual evaluation mitigate it.

---

## 5. LLM Training

### Q68. What is causal language modeling?

**Answer:** Causal LM predicts each next token given previous tokens:

`P(x1,...,xn) = product(P(xi | x1,...,xi-1))`

### Q69. What is cross-entropy loss?

**Answer:** It compares predicted token distribution against the target token and is minimized across tokens. Mean loss is computed over valid target tokens.

### Q70. What is masked language modeling?

**Answer:** Encoders replace/mask tokens and predict them using left/right context. It is not the typical decoder-only generation objective.

### Q71. What is next-token accuracy?

**Answer:** The fraction of exactly predicted next tokens. It is not the main end-to-end measure of generation quality.

### Q72. What is perplexity?

**Answer:** Perplexity is `exp(mean negative log-likelihood)`. Lower perplexity suggests better held-out next-token prediction but not truth or usefulness.

### Q73. What is data mixture?

**Answer:** The proportion of web, code, books, scientific, multilingual, synthetic, and domain data. Mixtures strongly affect capability and bias.

### Q74. What is data decontamination?

**Answer:** It removes overlap or memorized benchmark examples from training. Good evals also use post-cutoff or held-out tasks.

### Q75. What is data deduplication?

**Answer:** Deduplication removes exact/near-duplicate documents or sequences. It reduces memorization and wasted compute.

### Q76. What is data filtering?

**Answer:** Filtering removes toxic, malformed, low-quality, private, or unsafe documents based on rules/classifiers.

### Q77. What is curriculum learning?

**Answer:** Training exposes data in stages/ordering to improve learning. In LLM pretraining, sequencing and mixture schedules can matter.

### Q78. What is a learning-rate schedule?

**Answer:** A schedule warms, holds, and decays the learning rate. Common schedules use warmup and cosine decay or step-like cooldown.

### Q79. What is batch size scaling?

**Answer:** Larger batch sizes improve hardware efficiency and statistical estimate stability but may require learning-rate tuning and stability work.

### Q80. What is AdamW?

**Answer:** AdamW adds decoupled weight decay to the Adam optimizer. It is common for transformer pretraining.

### Q81. What is gradient clipping?

**Answer:** It caps gradients/norms to prevent unstable updates. It is important for high-scale sparse/dense training.

### Q82. What is mixed precision?

**Answer:** BF16/FP16 training reduces memory and can increase throughput. BF16 is often chosen for stability; sensitive accumulations use FP32.

### Q83. What is FP8 training?

**Answer:** FP8 lowers model/activation precision further on compatible hardware. It requires scaling and careful numerical/accuracy validation.

### Q84. What is gradient checkpointing?

**Answer:** It recomputes activations during backward pass instead of storing all of them. It reduces memory at compute cost.

### Q85. What is data parallelism?

**Answer:** Model replicas process separate batches and synchronize gradients/parameters.

### Q86. What is tensor parallelism?

**Answer:** Each tensor/operation is split across devices. It reduces per-GPU weight/activation memory but adds communication.

### Q87. What is pipeline parallelism?

**Answer:** Consecutive model stages run on different devices. It improves memory partitioning but introduces pipeline bubbles unless microbatched.

### Q88. What is sequence parallelism?

**Answer:** It partitions sequence activations/normalization/attention across devices. It is useful for long sequences and tensor-parallel groups.

### Q89. What is ZeRO?

**Answer:** ZeRO partitions optimizer states, gradients, and parameters across data-parallel workers to reduce memory.

### Q90. What is CPU/NVMe offload?

**Answer:** It moves optimizer/state/weights to CPU or storage. It saves accelerator memory but adds bandwidth latency.

### Q91. What is distributed throughput?

**Answer:** Throughput depends on per-device compute, communication, batch, sequence, overlap, network, and I/O. High FLOPs utilization does not guarantee good end-to-end cost.

### Q92. What is scaling law?

**Answer:** Empirical scaling laws relate loss to model size, data size, and compute. Chinchilla-type findings emphasize compute/data allocation rather than parameter count alone.

### Q93. What is compute-optimal training?

**Answer:** It chooses model size and training tokens under a compute budget to minimize loss. It is only an empirical guidance for a target setup.

### Q94. What is model/data parallel communication bottleneck?

**Answer:** All-reduce, all-gather, or collectives can dominate on low-bandwidth clusters. Tensor/pipeline stage placement and topology are crucial.

### Q95. What is activation memory?

**Answer:** It includes intermediate tensors across the forward pass. Gradient checkpointing, tensor parallelism, and microbatching reduce it.

### Q96. What is training instability?

**Answer:** Loss divergence, NaNs, spikes, or bad modes may come from LR, numerical precision, data, initialization, distributed synchronization, or hardware.

---

## 6. Mixture of Experts Fundamentals

### Q97. What is Mixture of Experts?

**Answer:** MoE replaces or augments dense MLP blocks with multiple expert MLP networks and a router. The router sends each token to a selected subset of experts.

```text
Token hidden state
  -> router linear/sigmoid/softmax
  -> top-k expert selection
  -> expert MLP(s)
  -> weighted sum
  -> residual output
```

### Q98. What is a sparse MoE?

**Answer:** Each token activates only top-k experts, keeping active compute lower than total model parameter count.

### Q99. What is a dense MoE?

**Answer:** The term is sometimes used when all experts participate, or as a broader mixture. True sparse MoE activates a subset.

### Q100. What is a router/gating network?

**Answer:** It computes expert scores for each token. It may use dot product, learned linear projection, softmax, noisy gating, or domain heuristic.

### Q101. What is top-k routing?

**Answer:** Choose k expert indices with largest scores. Top-1 has lower routing/cost; top-2+ can improve quality and is common.

### Q102. What is expert capacity?

**Answer:** Expert capacity limits how many tokens an expert can process. Overflowing tokens can be dropped or routed to another path.

### Q103. What is load balancing?

**Answer:** Load balancing encourages tokens across experts to prevent hotspots and underused experts.

### Q104. What is a load-balancing loss?

**Answer:** It penalizes uneven expert token usage or routing probabilities. It is separate from the language-modeling loss and tuned with a coefficient.

### Q105. What is expert specialization?

**Answer:** Experts learn recurring patterns from routing. They may specialize by language, syntax, domain, or random features; specialization is emergent and not guaranteed.

### Q106. What is an expert?

**Answer:** An expert is an independent MLP network, usually with the same shape as the dense MLP in a dense variant.

### Q107. What is token-to-expert routing?

**Answer:** Router decisions are made independently per token, so one sequence can use many experts.

### Q108. What is expert parallelism?

**Answer:** Experts are placed across devices. Tokens are all-to-all dispatched to expert devices and returned after computation.

### Q109. What is all-to-all communication?

**Answer:** Each training/inference host sends tokens to the devices owning their selected experts and receives outputs back.

### Q110. What is expert capacity overflow?

**Answer:** Overflow occurs when routing sends more tokens to an expert than capacity. They may be dropped, sent to a fallback, or changed to residual/less loaded routes.

### Q111. What is routing collapse?

**Answer:** A router sends nearly all tokens to a few experts. It harms capacity use and quality and requires balancing/diversity controls.

### Q112. What is expert dropout?

**Answer:** It can increase robustness by not relying on all routing behavior, but it must preserve training-inference routing consistency.

### Q113. What is noisy top-k gating?

**Answer:** Random noise during routing encourages exploration among experts. It is commonly annealed or removed at inference.

### Q114. What is router z-loss?

**Answer:** It penalizes large router logits to stabilize softmax and prevent runaway expert selection.

### Q115. What is auxiliary loss in MoE?

**Answer:** It is an extra objective encouraging load balance, routing entropy, expert usage, or stability. It may trade off language loss.

### Q116. What is router replay?

**Answer:** Stored routing decisions or expert assignments replay a run consistently for debugging or serving.

---

## 7. MoE Architecture Variants

### Q117. What is an MoE transformer block?

**Answer:** Only dense MLP sublayers become MoE sublayers; attention remains dense or sparse. MoE experts replace FFN:

`x -> attention -> residual -> x -> router -> experts -> weighted combine -> residual`

### Q118. Where is MoE commonly placed?

**Answer:** Every other or every feed-forward block in large models. Some architectures replace only later blocks or use hybrid dense/MoE stages.

### Q119. What is soft MoE?

**Answer:** Soft MoE combines all experts through learned weighted tokens/slots rather than hard top-k routing. It reduces sparse dispatch complexity but has different compute semantics.

### Q120. What is Switch Transformer?

**Answer:** Switch Transformer routes each token to one expert, reducing routing and communication complexity compared with top-k.

### Q121. What is Mixtral-style architecture?

**Answer:** Mixtral-style sparse MoE uses a decoder-only stack with top-k expert routing in MLP blocks. Two experts may activate per token with attention remaining dense.

### Q122. What is DeepSeek-style MoE?

**Answer:** DeepSeek-style architectures use fine-grained/shared experts and routing patterns. Exact configurations vary across model generations.

### Q123. What is shared expert in MoE?

**Answer:** A shared expert always processes a token, while routed experts vary. It captures universal transformations and stabilizes behavior.

### Q124. What are fine-grained experts?

**Answer:** Fine-grained experts are many smaller experts, often activated in a larger top-k. They increase routing flexibility but communication/management complexity.

### Q125. What are coarse experts?

**Answer:** Coarse experts are fewer large MLPs. Routing is simpler and may be more stable, but specialization granularity is lower.

### Q126. What is expert granularity?

**Answer:** It is expert count and size. Many small experts can specialize but increase routing decisions and all-to-all overhead.

### Q127. What is mixture of depth?

**Answer:** Routing also varies sequence of model computation, allowing tokens to skip or use less computation. It is a capacity/latency design beyond experts.

### Q128. What is mixture of attention?

**Answer:** It routes tokens or heads to attention variants or expert attention modules. It is less common than MoE FFNs.

### Q129. What is heterogeneous expert design?

**Answer:** Experts differ in size, modality, quantization, or hardware. It creates routing/latency complexities.

### Q130. What is model sharding for MoE?

**Answer:** Attention/embedding and selected experts are partitioned across devices. Expert placement considers routing and all-to-all topology.

---

## 8. MoE Training

### Q131. How is MoE trained end-to-end?

**Answer:** Tokenization and dense attention produce hidden states. Router produces expert scores. Top-k dispatch sends tokens to experts. Weighted expert outputs return to residual state. Losses include LM and load-balance/router losses.

### Q132. How is routing differentiable?

**Answer:** Router logits are differentiated through softmax/top-k weighted outputs. Hard top-k still allows gradients through selected expert weights and router probability of those selections.

### Q133. What happens to unselected expert gradients?

**Answer:** Unselected experts receive no token output and no gradient for that token. Top-k selection limits them until routing conditions change.

### Q134. What is a straight-through/top-k route?

**Answer:** Forward routing uses hard selection while approximate gradients update routing logits or selected expert outputs.

### Q135. What is expert load balancing loss?

**Answer:** It compares observed expert assignment distribution against equal or target utilization. It may include fraction of tokens and router probability terms.

### Q136. What is capacity factor?

**Answer:** Capacity factor scales average expert load:

`capacity = capacity_factor * tokens / expert_count`

Higher factors preserve tokens but add padding/compute. Lower factors drop or balance more.

### Q137. What is token dropping in MoE?

**Answer:** Tokens exceeding expert capacity are skipped or routed to overflow residual/fallback. It can harm a minority but improves balanced throughput.

### Q138. What is expert capacity padding?

**Answer:** Batched tensors allocate fixed per-expert slots. It makes kernels efficient but wastes compute if usage is uneven.

### Q139. What is sequence-continuity routing?

**Answer:** Routing decisions are aligned with same sequence context while distributed. Missing expert output or dropped tokens can break sequence coherence.

### Q140. What is auxiliary-free MoE?

**Answer:** It uses routing regularizers or architectural mechanisms to balance experts without a heavy auxiliary loss. Exact methods vary.

### Q141. What is expert offload?

**Answer:** Inactive experts reside in CPU/NVMe and are loaded to accelerator when routed. It saves GPU memory but adds latency and bandwidth.

### Q142. What is expert prefetch?

**Answer:** Predict and preload experts before routing is finalized, hiding loading latency. It can waste bandwidth for mispredictions.

### Q143. What is heterogeneous expert placement?

**Answer:** Popular experts or shared experts use faster devices/memory, while rare experts are distributed or offloaded.

### Q144. How do you evaluate MoE quality?

**Answer:** Compare held-out loss/perplexity, task accuracy, expert balance, dropped-token rate, router stability, throughput, memory, and tail latency against dense and other MoE baselines.

### Q145. How do you debug a collapsed MoE?

**Answer:** Measure expert assignment entropy, routing probability, gradient norms, active usage, auxiliary loss, dropped tokens, and per-expert output norms. Inspect top-k and capacity settings.

---

## 9. MoE Serving and Inference

### Q146. What is active parameter throughput in MoE?

**Answer:** Each token uses some experts plus attention and shared parameters. Total parameters determine memory; active parameters and routed communication determine compute/latency.

### Q147. Why can MoE have high memory?

**Answer:** All expert weights must remain addressable, even if only a subset is active. Distributed expert placement and weight paging matter.

### Q148. Why can MoE be hard to batch?

**Answer:** Experts receive uneven token counts. Padding, dynamic capacity, and all-to-all transport must accommodate variable workloads.

### Q149. What is expert replication?

**Answer:** Hot experts are replicated across devices/hosts to improve throughput and failover. It uses memory and synchronization trade-offs.

### Q150. What is expert caching?

**Answer:** Active expert weights remain in GPU memory after use. Cache replacement matters for hot/routing patterns.

### Q151. What is dynamic expert load?

**Answer:** Routing varies by prompt/domain and batch. Capacity and replication need to handle bursts.

### Q152. What is a hot expert?

**Answer:** A popular expert receives excessive traffic and bottlenecks dispatch. Mitigate by routing, replication, load balance, and capacity.

### Q153. What is cold expert?

**Answer:** A rarely used expert remains undertrained or underloaded. It may require balancing/regularization or removal.

### Q154. What is routing instability in serving?

**Answer:** Quantization or batching changes routing decisions compared with training. Validate routing assignment under target precision and batch shapes.

### Q155. What is MoE KV cache?

**Answer:** KV cache stores attention keys/values. It is shared regardless of experts and can dominate serving memory for long context.

### Q156. What is expert offloading in serving?

**Answer:** It loads selected experts from CPU/NVMe when needed. Hot experts remain resident; cold experts trade bandwidth for memory.

### Q157. What is tensor parallel attention and expert parallel MLP?

**Answer:** Attention tensors are sharded within a device group. MLP experts are placed across groups and tokens use all-to-all communication.

### Q158. What is speculative MoE routing?

**Answer:** Predict likely experts ahead of routing to prefetch or batch expert weights. Misprediction wastes bandwidth.

### Q159. What is routing determinism?

**Answer:** Deterministic routing produces same expert assignments under fixed inputs/runtime precision. Provider quantization/batching can alter it.

### Q160. What is expert failover?

**Answer:** When an expert device fails, traffic reroutes to replica or fallback/remaining expert. Drop behavior must be explicit.

---

## 10. Decoding and Sampling

### Q161. What is greedy decoding?

**Answer:** Select the highest probability token each step. It is reproducible and low-cost but can miss higher-quality sequences.

### Q162. What is beam search?

**Answer:** Keep top-k partial sequences by cumulative/log score. It is common for translation and constrained tasks but may favor generic output.

### Q163. What is temperature?

**Answer:** Temperature scales logits before softmax. Lower temperature sharpens distribution; higher temperature broadens it.

### Q164. What is top-k sampling?

**Answer:** It considers only k highest-probability tokens. K is fixed regardless of distribution shape.

### Q165. What is top-p/nucleus sampling?

**Answer:** It includes tokens reaching cumulative probability p, adapting candidate count to distribution confidence.

### Q166. What is typical sampling?

**Answer:** It selects tokens based on typicality/entropy rather than only probability. It aims to reduce unnatural low/high probability choices.

### Q167. What is repetition penalty?

**Answer:** It reduces probability of recently generated tokens. Excess penalty can harm consistent technical/structured text.

### Q168. What is min-p?

**Answer:** It excludes tokens below a probability threshold relative to the maximum. It adapts to sharp/flat distributions.

### Q169. What is logit bias?

**Answer:** It adds/subtracts fixed values for selected token IDs. It can enforce format but can be bypassed by different tokenization.

### Q170. What is constrained decoding?

**Answer:** It masks invalid tokens or uses a grammar/schema to restrict output. It reduces malformed JSON but may hurt natural fluency.

### Q171. What is speculative decoding?

**Answer:** A small draft model proposes tokens and a target model verifies them. Accepted sequences preserve target-model output distribution under correct implementation.

### Q172. What is Medusa?

**Answer:** It adds multiple prediction heads to propose future tokens. The target model verifies candidates, reducing decoding latency.

### Q173. What is continuous batching?

**Answer:** Serving engine schedules/removes sequences as they finish, improving GPU utilization for variable lengths.

### Q174. What is prefill and decode?

**Answer:** Prefill processes the prompt once. Decode generates one token at a time, and is often memory/bandwidth-limited.

### Q175. What is time to first token?

**Answer:** TTFT is time until the first response token. It includes queue, prefill, routing, provider/network, and scheduling.

### Q176. What is inter-token latency?

**Answer:** Average or tail time between streamed tokens. KV cache and decode bandwidth govern it.

### Q177. What is KV cache growth?

**Answer:** It grows with context length, batch size, number of attention heads, and GQA/MQA layout. Quantization reduces cache memory.

### Q178. What is prefix cache?

**Answer:** It caches KV state for reused prompt prefixes. It reduces prefill work and improves common templates/RAG prefixes.

### Q179. What is paged KV memory?

**Answer:** KV cache blocks are managed with virtual-page-style allocation to avoid fragmentation.

### Q180. What is decode throughput?

**Answer:** Tokens per second across active sequences. It differs from TTFT and prompt processing throughput.

---

## 11. Model Quantization and Compression

### Q181. What is quantization?

**Answer:** Quantization represents weights/activations in fewer bits. It reduces memory and can improve throughput but may reduce quality or require calibration.

### Q182. What is post-training quantization?

**Answer:** Quantization is applied after training using calibration or approximate scaling. It is faster than quantization-aware training.

### Q183. What is quantization-aware training?

**Answer:** Fake low-precision operations are simulated during training so weights adapt to quantization errors.

### Q184. What is weight-only quantization?

**Answer:** It quantizes model weights but retains higher-precision activations. It reduces memory and bandwidth for decode.

### Q185. What is activation quantization?

**Answer:** It quantizes activations and often weights. It can improve accelerator throughput but is numerically sensitive.

### Q186. What is 4-bit quantization?

**Answer:** 4-bit weights reduce memory ~75% versus 16-bit, with quality/throughput dependent on scheme, hardware, and calibration.

### Q187. What is GPTQ?

**Answer:** GPTQ minimizes layerwise quantization error using calibration. It is a post-training weight quantization approach.

### Q188. What is AWQ?

**Answer:** AWQ protects salient weight channels from quantization. It is a weight-activation-aware post-training approach.

### Q189. What is GGUF?

**Answer:** GGUF is a common local runtime format for quantized models. It bundles metadata/weights and supports CPU/GPU runtimes.

### Q190. What is SmoothQuant?

**Answer:** SmoothQuant transfers activation outliers to weights to make activation quantization easier.

### Q191. What is outlier handling?

**Answer:** A few large activation/weight values can dominate quantization scale. Keep sensitive tensors in higher precision or use mixed quantization.

### Q192. What is pruning?

**Answer:** Pruning removes weights/neurons/heads/layers. Unstructured pruning may not improve hardware latency; structured pruning is easier to accelerate.

### Q193. What is knowledge distillation?

**Answer:** A small student learns teacher logits, responses, or representations. It reduces deployment cost but inherits teacher biases and may need data.

### Q194. What is sparsity?

**Answer:** Many weights/activations are zero or skipped. Hardware support determines whether sparsity reduces memory/compute.

### Q195. What is early-exit model architecture?

**Answer:** Simple inputs exit at shallow layers, while difficult inputs continue. It requires robust confidence/calibration.

---

## 12. Architecture Diagrams

### Q196. Draw a dense decoder-only LLM architecture.

**Answer:**

```text
User text
  |
  v
Tokenizer -> token IDs
  |
  v
Token embedding + (RoPE/positional state)
  |
  v
┌──────────────── Dense Transformer Block ───────────────┐
│ x -> RMSNorm -> QKV -> QK^T/sqrt(d) -> softmax -> V    │
│   -> attention output -> residual                     │
│ x -> RMSNorm -> gated dense MLP -> residual           │
└────────────────────────────────────────────────────────┘
  | repeat N
  v
Final RMSNorm
  |
  v
Vocabulary projection
  |
  v
Logits -> temperature/top-p/top-k -> next token
  |
  v
KV cache update -> repeat decode
```

### Q197. Draw an MoE decoder architecture.

**Answer:**

```text
Hidden token state
  |
  v
Attention block
  |
  v
RMSNorm
  |
  v
Router: linear or learned scores
  |
  +---------------- top-k experts ----------------+
  |                                               |
  v                                               v
Expert E1 (MLP)                               Expert E3 (MLP)
  |                                               |
  +---------- weighted combine by route -----------+
  |
  v
Residual -> next block

Dispatch: all-to-all across expert devices
KV cache: stays in dense attention
```

### Q198. Draw an encoder-decoder architecture.

**Answer:**

```text
Source
  -> encoder embeddings
  -> N encoder blocks with bidirectional attention
  -> source hidden states

Target token
  -> target embeddings
  -> N decoder blocks
     -> masked self-attention
     -> cross-attention to source states
     -> MLP
  -> logits
```

### Q199. Draw long-context architecture choices.

**Answer:**

```text
Full attention
  -> exact but O(n²)

GQA/MQA
  -> smaller KV cache

Sliding/sparse/window attention
  -> bounded local compute

RoPE/NTK/YaRN
  -> context extrapolation

FlashAttention/PagedAttention
  -> efficient memory execution

Prefix cache
  -> reuse prompt KV
```

### Q200. Draw sparse MoE serving topology.

**Answer:**

```text
Ingress/continuous batch
  -> data-parallel replicas
  -> tensor-parallel attention
  -> router
  -> expert placement/replication
       -> expert GPU/CPU/NVMe
       -> all-to-all collectives
  -> weighted result
  -> decode loop/KV cache
  -> output
```

---

## 13. Architecture Trade-Off Questions

### Q201. Dense versus sparse MoE?

**Answer:** Dense uses all parameters per token and is simpler, predictable, and easier to batch. Sparse MoE increases total model capacity with lower active compute, but adds router, balancing, communication, memory, and load-simulation complexity.

### Q202. When should I choose GQA?

**Answer:** Choose GQA for lower KV-cache memory and higher throughput with limited quality loss. Benchmark small, standard, and long-context workloads.

### Q203. When should I choose MQA?

**Answer:** MQA maximizes KV savings but may reduce model quality or stability. GQA is a compromise in modern serving.

### Q204. When choose sliding attention?

**Answer:** Choose it for long documents and bounded latency/memory where required dependencies are local or periodic. Add global or retrieval mechanisms for distant facts.

### Q205. When choose full attention?

**Answer:** Full attention is simpler and may preserve quality for moderate context. Use FlashAttention/PagedAttention to improve efficiency; exact n² scaling still matters.

### Q206. What matters more: parameter count or active compute?

**Answer:** At serving, active compute, KV memory, context, batch, and communication often determine cost. For a task, held-out quality and architecture tune matter. Parameter count is a memory/fine-tuning concern.

### Q207. Can a bigger sparse MoE be cheaper than dense?

**Answer:** It can be cheaper when expert routing activates substantially fewer operations and workloads batch well. However, memory, all-to-all, expert imbalance, replicas, and KV cache may offset savings.

### Q208. How do you compare architectures fairly?

**Answer:** Fix training compute/data or inference budget, evaluate quality, active FLOPs, memory, throughput, P95 latency, expert balance, and reproducibility.

### Q209. What architecture is best for code?

**Answer:** There is no universally best architecture. Decoder-only transformer with large context and strong training on code is common. MoE can scale but can reduce reproducibility or serving efficiency.

### Q210. What architecture is best for embeddings?

**Answer:** Encoder or bidirectional/decoder embedding architectures with contrastive/pretraining objectives, pooling, normalization, and fixed representation length.

### Q211. What architecture is best for translation?

**Answer:** Encoder-decoder can fit source-to-target alignment, but modern decoder-only models perform strongly when trained and prompted correctly.

### Q212. What architecture is best for classification?

**Answer:** An encoder or representation model is usually lower latency and simpler. Decoder-only classification is viable with constrained output and enough serving context.

### Q213. What architecture is best for long-document RAG?

**Answer:** A model with long context, retrieval-compatible prompt, GQA/paged KV, and strong multi-hop attention. RAG should reduce context burden rather than relying entirely on context size.

### Q214. How do context length and model quality interact?

**Answer:** A long context window does not guarantee perfect use. Training distribution, position encoding, retrieval, and "lost in the middle" behavior matter.

### Q215. What is architecture vs training data?

**Answer:** Architecture determines representational/compute limits. Training data determines learned knowledge and behavior. Neither should be discussed alone.

---

## 14. Advanced Architecture Concepts

### Q216. What is mixture of depths?

**Answer:** Tokens can skip or exit varying depths, reducing average compute. It requires routing, padding, and consistent output semantics.

### Q217. What is conditional computation?

**Answer:** Some parameters or blocks execute only for certain tokens/tasks, reducing average compute. MoE and early exit are examples.

### Q218. What is sparse activation?

**Answer:** Only selected neurons/experts/fire for an input. Hardware sparsity or routing may differ.

### Q219. What is dynamic routing?

**Answer:** The router changes expert/module choice from hidden state, sequence, and context. It enables specialization but complicates predictability.

### Q220. What is test-time compute?

**Answer:** Extra decoding, verification, sampling, or tool calls improve answer quality at serving cost.

### Q221. What is chain-of-thought architecture?

**Answer:** It is not a separate architecture. Models generate intermediate sequences learned from data/training and optimize generation from context.

### Q222. What is retrieval-augmented LLM architecture?

**Answer:** Retriever/context enters prompt or cross-attention/state, and model remains grounded in external evidence. It combines model and system architecture.

### Q223. What is tool-augmented LLM architecture?

**Answer:** Model emits/accepts structured tool calls. Runtime validates and executes tools, returns observations, and repeats.

### Q224. What is multimodal LLM architecture?

**Answer:** Modality encoders produce tokens/embedding states. Projectors align them to the language hidden space; a decoder generates text or actions.

### Q225. What is vision transformer projection?

**Answer:** Patches become embeddings, a vision encoder represents them, and an adapter/projector maps them to language-model tokens.

### Q226. What is audio LLM architecture?

**Answer:** Waveform is converted to acoustic features/tokens or continuous encoder states, then projected into the language model.

### Q227. What is unified multimodal training?

**Answer:** Text, image, audio, or action data share a transformer, sometimes with modality-specific encoders/decoders.

### Q228. What is encoder freezing?

**Answer:** A pretrained vision/audio encoder remains frozen while the adapter/LLM trains. It saves compute but limits adaptation.

### Q229. What is end-to-end multimodal fine-tuning?

**Answer:** Encoders, projectors, and decoder train jointly. It improves alignment but increases compute and forgetting risk.

---

## 15. Distributed Inference Architecture

### Q230. What is model serving topology?

**Answer:** Gateway/load balancer → API workers → model scheduler → tensor/pipe/expert workers → provider accelerators → cache/telemetry/secret/control plane.

### Q231. What is tensor parallel inference?

**Answer:** Attention/MLP tensors split across devices. Every decode step uses collective communication.

### Q232. What is pipeline parallel inference?

**Answer:** Consecutive layers are assigned to devices. Microbatching improves utilization.

### Q233. What is data parallel inference?

**Answer:** Independent replicas process requests or batches. It scales throughput but duplicates weights/KV state.

### Q234. What is expert parallel inference?

**Answer:** Expert parameters split across devices and tokens are routed/all-to-all dispatched.

### Q235. What is disaggregated prefill/decode?

**Answer:** Prefill and decode run on separate optimized instances. It isolates phases but adds network transfer/coordination.

### Q236. What is a KV cache transfer?

**Answer:** KV states move between prefill/decode instances or replicas. It requires fast network/storage and security controls.

### Q237. What is autoscaling for LLM inference?

**Answer:** Scale from queue depth, GPU utilization, active sequences, P95 TTFT, KV pressure, and token throughput. Avoid using CPU or mean latency alone.

### Q238. What is GPU memory planning?

**Answer:** Account for model weights, experts, optimizer absent at inference, KV cache, activation scratch, CUDA/runtime overhead, batching, and replicas.

### Q239. What is VRAM fragmentation?

**Answer:** KV blocks/requests can leave unusable memory. Paged/block allocation reduces fragmentation.

### Q240. What is batch shape sensitivity?

**Answer:** Sequence length and batch shape change padding, kernels, memory, and routing. Serve predictable buckets or dynamic batch.

### Q241. What is an inference engine?

**Answer:** vLLM, TensorRT-LLM, SGLang, TGI, llama.cpp, and others implement batching, KV cache, kernels, quantization, continuous batching, and model formats.

### Q242. What is a scheduling policy?

**Answer:** Scheduling determines queue order, preemption, max sequence, batch composition, priority, and fairness.

### Q243. What is priority-based LLM serving?

**Answer:** Premium or latency-critical users receive reserved capacity. Lower priority queues may wait or degrade.

### Q244. What is request admission control?

**Answer:** It rejects or queues requests when context, concurrency, token, or memory limits would breach SLO.

### Q245. What is request cancellation?

**Answer:** It stops provider/inference work when client disconnect or timeout and releases KV/cache/queue capacity.

---

## 16. Security and Reliability

### Q246. What are LLM supply-chain risks?

**Answer:** Malicious weights/adapters, poisoned training data, dependency packages, model serialization, tokenizer mismatch, prompt assets, provenance, and artifact integrity.

### Q247. Why is pickle unsafe for model loading?

**Answer:** Untrusted pickle deserialization can execute code. Prefer verified safetensor formats, checksums, and isolated loading.

### Q248. What is model provenance?

**Answer:** Provenance records source, training data/composition, code, environment, artifact hash, fine-tuning, safety tests, owner, and license.

### Q249. What is model signing?

**Answer:** Cryptographic signatures prove artifact origin/integrity. Admission verifies signature before deployment.

### Q250. What is prompt injection for LLM architecture?

**Answer:** Untrusted text attempts to override instructions or trigger tool/action. Enforce privilege, schemas, retrieval ACL, tool allowlists, and human approval.

### Q251. What is token-level data leakage?

**Answer:** Sensitive training or context tokens may be memorized/exfiltrated. Reduce through data filtering, privacy, output scanning, and access controls.

### Q252. What is canary LLM deployment?

**Answer:** Route a small traffic slice to a new model/prompt, validate quality/safety/cost/latency, then expand or rollback.

### Q253. What is shadow LLM serving?

**Answer:** A candidate model receives copies of traffic without returning its response or side effects.

### Q254. What is fallback architecture?

**Answer:** Route on provider outage/timeout to cache, smaller model, rules, or explicit degraded response. Keep fallback semantics bounded.

### Q255. What is model monitor?

**Answer:** It tracks drift, hallucination, refusal, toxicity, citations, latency, cost, error, slices, and user feedback.

### Q256. What is model drift for LLM?

**Answer:** Input, output, user intent, retrieval, and safety distributions shift. Provider/model updates can also change behavior.

### Q257. What is a model card for LLM?

**Answer:** A model card documents intended use, out-of-scope use, training/evaluation data, architecture, limitations, safety, licenses, and maintenance.

### Q258. What is red teaming?

**Answer:** Systematic attacks test jailbreak, harmful outputs, prompt/data exfiltration, tools, multilingual abuse, and unsafe high-privilege behavior.

---

## 17. Evaluation and Selection

### Q259. What LLM benchmarks should you use?

**Answer:** Use task-relevant code/reasoning/domain benchmarks plus held-out/human tests. Common names include MMLU, GSM8K, HumanEval, MBPP, and safety benchmarks, but contamination can invalidate them.

### Q260. What is a benchmark contamination?

**Answer:** Evaluation examples appeared in training or tuning. It inflates scores and invalidates generalization claims.

### Q261. What is Elo for LLMs?

**Answer:** Elo estimates relative preference between models from pairwise human or judge comparisons. It depends on matchup selection and bias.

### Q262. What is LLM-as-a-judge?

**Answer:** An evaluator model scores another output. Calibrate on human labels and account for bias, style preference, and position.

### Q263. What is pass@k?

**Answer:** The probability at least one of k generated solutions passes tests.

### Q264. What is pass^k?

**Answer:** The probability all k generated solutions pass tests, measuring consistency.

### Q265. What is exact match?

**Answer:** The answer exactly matches a reference string or normalized form. It is useful for constrained QA but poor for equivalent prose.

### Q266. What is semantic similarity?

**Answer:** Embedding or judge similarity measures equivalent meaning, but not factuality or safety.

### Q267. What is factuality evaluation?

**Answer:** It checks claims against a trusted source or evidence set, ideally claim by claim.

### Q268. What is safety evaluation?

**Answer:** It tests harmful, abusive, discriminatory, illegal, privacy, jailbreak, and tool misuses according to defined policy.

### Q269. What is robustness evaluation?

**Answer:** It measures behavior under language, noise, prompt format, jailbreak, retrieval contradiction, and distribution shifts.

### Q270. What is calibration for LLMs?

**Answer:** The model's confidence or refusal should correspond to likelihood of correctness. Many models are poorly calibrated out of box.

### Q271. What is confidence in LLM output?

**Answer:** Verbal confidence is not necessarily a probability. Verify it against held-out labels or abstention behavior.

### Q272. How do you select a model?

**Answer:** Define task/slices, context, latency, cost, privacy, hosting, tool support, structured output, throughput, availability, and safety. Benchmark representative traffic and do controlled canary.

---

## 18. Senior-Level LLM Architecture Scenarios

### Q273. Design a 70B dense model serving architecture.

**Answer:** Keep weights in tensor-parallel GPU group, use BF16/quantized based on quality test, GQA/paged KV, continuous batching, prefix cache, disaggregated prefill/decode if useful, and replicas for throughput.

Add gateway, queues, admission, timeout/cancellation, provider fallback, telemetry, private access, quota, model artifact/signature, canary, and rollback.

### Q274. Design a 70B sparse MoE model serving architecture.

**Answer:** Shard experts across expert-parallel devices, replicate hot experts, tensor-parallel attention, all-to-all dispatch, expert cache/offload, dynamic capacity, paged KV, and continuous batching.

Monitor expert load/drop/routing/replica heat, TTFT/P95, VRAM, all-to-all bandwidth, and cost. Validate that routing remains stable under target quantization/batching.

### Q275. Design long-context LLM serving.

**Answer:** Choose GQA/MQA, RoPE/YaRN-supported context, paged KV, prefix cache, sliding/sparse/hierarchical retrieval, quantized KV if validated, disaggregated prefill/decode, and per-context memory limits.

Enforce request contexts, monotonic cache, eviction, P95 TTFT, throughput, and no "lost in middle" assumptions.

### Q276. Why did dense LLM throughput drop after context growth?

**Answer:** KV cache, attention, longer prefill, queue batch, and memory bandwidth grew. Investigate TTFT, decode, sequence length histogram, KV fragmentation, GQA/MQA, quantization, prefix cache, and scheduling.

### Q277. Why did MoE throughput drop?

**Answer:** Expert imbalance, all-to-all latency, capacity overflow, dropped tokens, expert offload, hot expert, batch shape, network topology, and insufficient replication.

### Q278. How do you choose dense versus MoE for a product?

**Answer:** For stable single-replicas and strict simplicity, dense may be better. For larger total capacity and sparse compute budget with expert infrastructure, MoE may improve. Benchmark quality, active cost, memory, routing stability, throughput, and operations.

### Q279. How do you extend a model to 128K context?

**Answer:** Position extrapolation, long-context continuation training, KV cache/paging, memory/latency testing, GQA/MQA, sparse/retrieval strategies, and quality evaluation on real long documents.

### Q280. How do you recover from LLM training divergence?

**Answer:** Revert to checkpoint, inspect LR/warmup/precision/data/optimizer/communication, isolate rank, lower LR/batch, add clipping/checkpoint validation, and compare stable rank/device traces.

### Q281. How do you recover from expert collapse?

**Answer:** Adjust auxiliary loss/capacity/top-k/noise, detect underused experts, freeze/resume carefully, inspect router logits/gradients, and retrain or checkpoint before collapse.

### Q282. How do you improve MoE inference throughput?

**Answer:** Replicate hot experts, balance routing, capacity tuning, expert cache/prefetch/offload, continuous batching, efficient all-to-all, and disaggregated prefill/decode.

### Q283. How do you debug model quality regression after quantization?

**Answer:** Compare FP/BF baseline on slices, inspect quantized outliers, calibration, precision of attention/MLM, routing stability, rejection/format, and errors in MLP/embedding/unembedding.

### Q284. How do you debug LLM hallucination?

**Answer:** Separate retrieval/context, decoding, training knowledge, and claim verification. Improve evidence, constrained output, grounding/citation, abstention, and verification.

### Q285. How do you decide whether fine-tuning is needed?

**Answer:** Test prompts, RAG, structured output, routing, and adapters. Fine-tune if stable behavior/style/domain cannot improve through context/tools and data is sufficient/representative.

### Q286. How do you build a private LLM service?

**Answer:** Private endpoints, VPC/K8s isolation, workload identity, secrets/KMS, artifact signing, PII minimization, encrypted storage, audit, tenant isolation, model/provider no-retention, and regional residency.

### Q287. How do you use MoE for model routing?

**Answer:** In architecture, routing occurs inside hidden states and cannot be controlled by external tenant. External model routing remains useful for cost/risk/language/feature policies.

### Q288. How do you deploy a new LLM safely?

**Answer:** Pin artifact/prompt/runtime/position length, shadow traffic, benchmark slices, red team, canary, guardrails, cost/latency, fallback/rollback, and release approval.

### Q289. How do you handle provider model API changes?

**Answer:** Pin version/API contract, adapter, contract tests, schema/stream/cancellation tests, shadow, fallback provider, and pinned prompt/tokenizer behavior.

### Q290. How do you explain LLM architecture to a CTO?

**Answer:** An LLM converts text to tokens and contextual vectors, uses stacked attention/feed-forward blocks to predict next tokens, and scales with data/compute. Dense uses all parameters; MoE activates selected experts for higher capacity with routing complexity.

The total solution includes retrieval/tools, infrastructure, security, evaluation, monitoring, cost, and human controls—not just model weights.

---

## 19. Rapid Transformer/MoE Review

- **Causal attention:** no future-token leakage.
- **Softmax attention:** relevance-weighted values.
- **Residual:** preserves and adds block update.
- **RMSNorm:** scales activations before/after blocks.
- **RoPE:** relative position through rotation.
- **GQA:** grouped K/V sharing for KV efficiency.
- **FlashAttention:** memory-efficient exact attention kernels.
- **PagedAttention:** block-based KV memory.
- **TTFT:** prompt prefill plus queue.
- **Decode:** memory/bandwidth-bound token generation.
- **Prefill:** parallel prompt processing.
- **Dense MLP:** active for every token.
- **MoE:** sparse expert routing.
- **Router:** chooses experts.
- **Top-k:** expert subset count.
- **Capacity:** expert token limit.
- **Auxiliary loss:** load balance/routing stability.
- **All-to-all:** dispatch expert tokens and collect results.
- **Hot expert:** router bottleneck.
- **Expert collapse:** few experts dominate.
- **Shared expert:** universal routed expert.
- **Fine-grained expert:** many small specialists.
- **Model parallel:** split weights across devices.
- **Data parallel:** duplicate model for throughput.
- **Pipeline parallel:** split layers across devices.
- **Expert parallel:** distribute expert modules.
- **Quantization:** fewer bits for weights/activations.
- **Distillation:** transfer teacher behavior to student.
- **Speculative decoding:** draft plus verify.
- **Continuous batching:** dynamic in-flight sequence scheduling.
- **Prefix cache:** reuse KV for repeated prompt prefixes.