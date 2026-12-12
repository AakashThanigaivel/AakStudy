# Transformer Architecture and Mixture of Experts (MoE)

## 1. Transformer Architecture
What is a Transformer?

A Transformer is a deep learning architecture primarily used in Natural Language Processing (NLP) and Generative AI.

It was introduced in the research paper "Attention Is All You Need" (2017).

It is based on a mechanism called Self-Attention, which helps the model understand relationships between different words or tokens in a sequence.

Why was Transformer introduced?

Before Transformers, RNNs and LSTMs were commonly used for sequence processing.

Their limitations included:

Sequential processing of tokens.
Slow training for long sequences.
Difficulty capturing long-range dependencies.

Transformers address these limitations through attention mechanisms and parallel processing during training.

## 2. Overall Transformer Architecture

A traditional Transformer consists of two main components:

Encoder
Decoder
Encoder

The encoder reads the input sentence and creates contextual representations of tokens.

Each encoder layer contains:

Multi-Head Self-Attention.
Add & Layer Normalization.
Feed Forward Neural Network.
Add & Layer Normalization.
Decoder

The decoder generates the output sequence.

Each decoder layer contains:

Masked Multi-Head Self-Attention.
Encoder-Decoder Cross-Attention.
Feed Forward Neural Network.
Add & Layer Normalization.

Important interview point:

GPT uses a decoder-only Transformer.
BERT uses an encoder-only Transformer.
The original Transformer uses both encoder and decoder.
## 3. How Does a Transformer Work?

Consider this input sentence:

"I love machine learning."

Step 1: Tokenization

The input sentence is converted into tokens.

Example:

["I", "love", "machine", "learning"]

Step 2: Embedding

Each token is converted into a numerical vector.

Neural networks work with numerical representations rather than raw text.

Step 3: Positional Encoding

Transformers process tokens in parallel, so they need information about the order of tokens.

Positional information is added to token embeddings.

For example:

I → Position 1
love → Position 2
machine → Position 3
learning → Position 4
Step 4: Self-Attention

Self-Attention is the most important component of a Transformer.

It helps each token understand the importance of other tokens in the same sequence.

It uses three vectors:

Query (Q): What information am I looking for?
Key (K): What information do I contain?
Value (V): What information should I provide?

The attention formula is:

𝐴
𝑡
𝑡
𝑒
𝑛
𝑡
𝑖
𝑜
𝑛
(
𝑄
,
𝐾
,
𝑉
)
=
𝑆
𝑜
𝑓
𝑡
𝑚
𝑎
𝑥
(
𝑄
𝐾
𝑇
𝑑
𝑘
)
𝑉

How it works:

Query and Key are compared to calculate similarity scores.
Softmax converts scores into attention weights.
Attention weights determine how much information to take from each Value.
The weighted Values produce the attention output.

Interview explanation:

"Self-Attention helps each token understand its relationship with other tokens by calculating attention scores using Query, Key and Value vectors."

Step 5: Multi-Head Attention

Instead of performing attention only once, Transformers perform attention through multiple heads.

Different attention heads can learn different relationships.

For example:

One head may focus on grammatical relationships.
Another may focus on semantic relationships.
Another may focus on relationships between distant words.

The outputs of all heads are concatenated and passed through a linear layer.

Step 6: Feed Forward Network (FFN)

After attention, the output passes through a Feed Forward Neural Network.

It applies nonlinear transformations to each token representation independently.

Typically, it contains two linear layers with an activation function such as GELU or ReLU.

𝐹
𝐹
𝑁
(
𝑥
)
=
𝑊
2
⋅
𝐺
𝐸
𝐿
𝑈
(
𝑊
1
𝑥
+
𝑏
1
)
+
𝑏
2
Step 7: Add & Layer Normalization

Residual connections and layer normalization help:

Improve training stability.
Preserve information from previous layers.
Support training of deep networks.
Step 8: Output

The final representations are used for the model's task.

For example, GPT predicts the next token based on the previous context.

## 4. Mixture of Experts (MoE) Architecture
What is Mixture of Experts?

Mixture of Experts is a neural network architecture that contains multiple smaller neural networks called Experts and a Router (Gating Network).

The Router decides which experts should process a particular input.

The main idea is:

Instead of activating the entire network for every input, activate only selected experts.

This is called Sparse Activation.

## 5. Real-World Example of MoE

Imagine a company with different specialists:

Expert 1: Mathematics specialist.
Expert 2: Programming specialist.
Expert 3: Language specialist.
Expert 4: Science specialist.

Suppose a customer asks a programming question.

Instead of sending the question to all four specialists, a manager selects the most relevant specialists.

Here:

Manager = Router.
Specialists = Experts.
Customer question = Input.

This is the basic idea behind MoE.

## 6. Components of MoE Architecture

MoE mainly contains three components.

1. Router (Gating Network)

The Router receives the input representation and calculates scores for different experts.

Example:

Expert	Router Score
Expert 1	0.10
Expert 2	0.75
Expert 3	0.05
Expert 4	0.10

The Router selects the top experts based on their scores.

For Top-2 routing:

Expert 2 is selected.
Expert 1 is selected.
2. Experts

Each expert is generally a Feed Forward Neural Network.

Each expert learns different patterns during training.

For example:

Expert 1 may learn mathematical patterns.
Expert 2 may learn programming-related patterns.
Expert 3 may learn language patterns.
Expert 4 may learn other patterns.

Important: Experts are not manually assigned these specializations. They learn their behavior through training.

3. Combining Expert Outputs

The selected experts process the input.

Their outputs are combined using the router's weights.

For example:

𝑂
𝑢
𝑡
𝑝
𝑢
𝑡
=
0.75
×
𝐸
𝑥
𝑝
𝑒
𝑟
𝑡
2
(
𝑥
)
+
0.10
×
𝐸
𝑥
𝑝
𝑒
𝑟
𝑡
1
(
𝑥
)

This produces the final output of the MoE layer.

## 7. How Does MoE Work Inside a Transformer?

This is one of the most important interview questions.

MoE is not necessarily a replacement for the entire Transformer architecture.

Instead, MoE is commonly used to replace the Feed Forward Network (FFN) in some Transformer layers.

Step-by-step working
Input tokens enter the Transformer.
Token embeddings are created.
Self-Attention calculates relationships between tokens.
The attention output goes to the MoE layer.
The Router selects the Top-K experts for each token.
Selected experts process the token.
Their outputs are combined using routing weights.
The result moves to the next Transformer layer.
Traditional Transformer

Every token passes through the same Feed Forward Network.

mermaid
flowchart TD
    A[Input Tokens] --> B[Self-Attention]
    B --> C[Shared Feed Forward Network]
    C --> D[Output]

MoE Transformer

The attention output goes to a Router, which selects specific experts.

mermaid
flowchart TD
    A[Input Tokens] --> B[Self-Attention]
    B --> C[Router / Gating Network]
    C --> D[Expert 1]
    C --> E[Expert 2]
    C --> F[Expert 3]
    C --> G[Expert 4]
    D --> H[Combine Selected Expert Outputs]
    E --> H
    H --> I[Output]


Only selected experts contribute to the output. The diagram is illustrative of Top-2 routing.

## 8. Advantages and Disadvantages of MoE
Advantages
Scalability: Allows models to have a large number of parameters.
Computational efficiency: Only selected experts are activated for each token.
Specialization: Different experts can learn different patterns.
Model capacity: Can increase total model capacity without proportionally increasing computation per token.
Disadvantages
Load balancing: Some experts may receive more tokens than others.
Communication overhead: Experts distributed across GPUs require communication.
Training complexity: Router training and expert coordination can be challenging.
Memory requirements: All experts' parameters generally need to be stored, even when only a few are activated.
## 9. Transformer vs Mixture of Experts
Feature	Dense Transformer	MoE Transformer
Architecture	Attention + FFN	Attention + MoE FFN
Feed Forward Network	One shared FFN	Multiple expert FFNs
Routing	No expert routing	Router selects experts
Computation	Dense FFN computation	Selected experts activated
Parameters	Comparatively fewer	Can be much larger
Complexity	Easier to train	More complex to train

Important interview point:

MoE is not an alternative to Transformer. It is a technique that can be integrated into a Transformer architecture.

## 10. Real-World MoE Models

Some well-known models and research systems use MoE concepts:

Mixtral 8x7B
Uses a sparse Mixture of Experts architecture.
Contains eight experts.
Selects two experts per token.
DeepSeek-V3
Uses a Mixture of Experts architecture.
Uses sparse expert activation.
Supports efficient scaling of model capacity.
Switch Transformer
Uses sparse expert routing.
Introduced a simplified routing approach using one expert per token.
## 11. Interview Questions and Answers
Q1. Explain Transformer Architecture.

Answer:

"Transformer is a deep learning architecture introduced in the paper Attention Is All You Need in 2017.

It is mainly based on the Self-Attention mechanism, which helps the model understand relationships between different tokens in a sequence.

The main components include embeddings, positional encoding, multi-head attention, feed forward networks, residual connections and layer normalization.

In a traditional encoder-decoder Transformer, the encoder understands the input and the decoder generates the output.

Transformers support parallel processing during training and are widely used in modern LLMs like GPT and BERT."

Q2. Explain Self-Attention.

Answer:

"Self-Attention is a mechanism that helps each token understand the importance of other tokens in the same sequence.

It works using three vectors: Query, Key and Value.

Query is what the token is looking for, Key represents what each token contains, and Value carries the actual information.

The model calculates similarity between Query and Key, applies Softmax to get attention weights, and uses these weights to combine the Value vectors.

This helps the model understand contextual relationships between words."

Q3. What is Multi-Head Attention?

Answer:

"Multi-Head Attention performs multiple attention operations in parallel.

Each attention head can learn different relationships between tokens.

The outputs of all heads are concatenated and passed through a linear transformation.

This helps the model capture different types of relationships simultaneously."

Q4. What is the Feed Forward Network?

Answer:

"Feed Forward Network is a neural network component used after the attention mechanism.

It applies nonlinear transformations to each token representation independently.

It usually consists of two linear layers with an activation function such as GELU or ReLU."

Q5. What is Mixture of Experts?

Answer:

"Mixture of Experts is a neural network architecture that contains multiple expert networks and a Router.

The Router decides which experts should process a particular input.

Instead of activating all the experts, it activates only the selected Top-K experts.

This is called Sparse Activation.

It helps increase the model's total parameter capacity while keeping the computation per token relatively low."

Q6. Why do we need MoE?

Answer:

"We use MoE to scale model capacity efficiently.

In a traditional Transformer, every token passes through the same Feed Forward Network.

In MoE, we have multiple expert networks, and a Router selects only a few experts for each token.

This allows us to increase the total number of model parameters without using all of them for every token."

Q7. What is the difference between Dense and Sparse Models?

Answer:

"A dense model activates its regular network components for every input.

A sparse MoE model activates only selected experts for a particular token.

Therefore, MoE can have a very large total parameter count while using only a fraction of its expert parameters for each token."

Q8. What is Top-K Routing?

Answer:

"Top-K routing is a mechanism in which the Router selects the K highest-scoring experts for each input token.

For example, in Top-2 routing, the Router selects the two experts with the highest routing scores.

The selected experts process the token, and their outputs are combined using routing weights."

Q9. What are the challenges of MoE?

Answer:

"The major challenges of MoE include load balancing, communication overhead, memory requirements and training complexity.

Load balancing is important because some experts may receive more tokens than others.

Communication overhead can increase when experts are distributed across multiple GPUs."

Q10. Is MoE a replacement for Transformer?

Answer:

"No. MoE is not a replacement for the Transformer architecture.

It is a technique that can be integrated into Transformer models.

In many MoE Transformers, the traditional Feed Forward Network is replaced by multiple expert networks and a Router."

## 12. Important Concepts to Remember
Concept	Simple Explanation
Transformer	Deep learning architecture based on attention
Tokenization	Converts text into tokens
Embedding	Converts tokens into numerical vectors
Positional Encoding	Adds information about token positions
Self-Attention	Understands relationships between tokens
Query	What information am I looking for?
Key	What information do I contain?
Value	What information should I provide?
Multi-Head Attention	Multiple attention mechanisms working in parallel
FFN	Processes token representations
Router	Selects experts
Experts	Individual neural networks
Top-K Routing	Selects K experts
Sparse Activation	Activates only selected experts
Load Balancing	Distributes tokens across experts
## 13. Final Interview Revision

Remember these three key points:

1. Transformer = Attention

Understands relationships between tokens using Self-Attention.

2. FFN = Processing

Applies nonlinear transformations to token representations.

3. MoE = Smart Routing

Selects a few expert networks instead of using one shared Feed Forward Network.

One-Minute Interview Summary

"Transformer is a deep learning architecture based on Self-Attention. It helps models understand relationships between tokens in a sequence.

Its important components include Multi-Head Attention, Feed Forward Networks, embeddings and positional information.

Mixture of Experts is an architecture that contains multiple expert networks and a Router.

The Router selects only a few experts for each token instead of activating all the experts.

In a typical MoE Transformer, the traditional Feed Forward Network is replaced by multiple expert networks.

This allows the model to increase its total parameter capacity while keeping computation per token relatively low.

So, Transformer provides the attention mechanism, while MoE provides an efficient way to scale the Feed Forward part of the model."

Final tip: In an interview, explain the Transformer first, then explain Self-Attention, and finally introduce MoE as an improvement to the Feed Forward Network. This creates a clear logical flow and demonstrates that you understand how both architectures are connected.