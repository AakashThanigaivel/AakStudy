# DS, ML, and AI Fundamentals — Senior/Lead/Architect Interview Guide

> Purpose: a study document for senior AI Engineer, Lead, and Architect interviews. Answers emphasize the reasoning, trade-offs, failure modes, measurement, and production implications that interviewers expect beyond basic definitions.

---

## 1. How to Answer Data/ML Interviews

### Q1. How should I structure a ML system design answer?

**Answer:** Use a consistent sequence:

1. Clarify the task and business objective.
2. Define success metrics and constraints.
3. Identify users, decision cadence, latency, scale, and data availability.
4. State the unit of prediction and prediction horizon.
5. Define labels and the offline/online feature sources.
6. Create a leakage-safe training and evaluation strategy.
7. Establish a baseline before proposing complexity.
8. Design data, training, serving, monitoring, and rollback.
9. Discuss privacy, bias, cost, and failure behavior.
10. Use staged milestones and measurable acceptance criteria.

Do not begin with a model name. Define the decision and data contract first.

### Q2. What is the difference between a data scientist, ML engineer, and AI architect?

**Answer:**

- **Data scientist:** discovers patterns, defines questions, evaluates hypotheses, and creates models/prototypes.
- **ML engineer:** productionizes training and serving, automates pipelines, ensures reliability and observability.
- **AI architect:** aligns business domains, data, models, infrastructure, governance, and operating model; makes build-versus-buy and platform trade-offs.

At lead level, one person should not only execute. They should establish standards, unblock teams, manage technical risk, and communicate trade-offs.

### Q3. What makes a good ML baseline?

**Answer:** A baseline should be simple, reproducible, measurable, and relevant. Examples include:

- Majority or mean/median prediction.
- Linear or logistic regression.
- Recent-observation heuristic.
- Existing rules or current product behavior.
- Simple retrieval or embedding nearest-neighbor system.

The baseline documents required effort and prevents unjustified model complexity. Always report confidence intervals and slices.

### Q4. How do you tell whether the problem needs ML?

**Answer:** Prefer deterministic rules or analytics when requirements are stable, explainability is absolute, examples are small, or the rule is already known. Use ML when patterns are complex or difficult to specify and there is sufficient representative feedback data.

Evaluate ML against cost, latency, maintenance, fairness, privacy, and operational complexity, not model accuracy alone.

---

## 2. Statistics and Probability

### Q5. What is the difference between probability and statistics?

**Answer:** Probability describes how outcomes arise from a known or assumed data-generating process. Statistics uses observed outcomes to infer properties of the process. ML uses both: probability to model uncertainty and statistics to estimate, compare, and validate models.

### Q6. What is a probability distribution?

**Answer:** It describes the likelihood of possible values:

- **Discrete:** Bernoulli, categorical, binomial, Poisson.
- **Continuous:** normal, uniform, exponential, beta.

An interview answer should mention the use case and assumptions. For example, Poisson is common for count/rate data, while Bernoulli is appropriate for binary outcomes.

### Q7. Explain conditional probability and independence.

**Answer:** `P(A | B) = P(A and B) / P(B)`. Independence means `P(A | B) = P(A)`, equivalently `P(A and B) = P(A)P(B)`.

Independence is not the same as the variables being disjoint or uncorrelated. It is a strong property often assumed by a model but not guaranteed by real data.

### Q8. What is Bayes' theorem?

**Answer:**

`P(H | E) = P(E | H)P(H) / P(E)`

It updates prior beliefs using evidence. In a test example, low disease prevalence can produce a large false-positive proportion even for a highly sensitive test. Base rates matter.

### Q9. What is the Law of Large Numbers?

**Answer:** As an independent, identically distributed sample grows, the sample mean tends toward the expected value. It explains why more observations improve stable estimates, but it does not fix bias or dependence.

### Q10. What is the Central Limit Theorem?

**Answer:** The distribution of a sufficiently large sample mean tends toward normal, under finite variance and suitable independence conditions. It enables approximate confidence intervals and many significance tests. It does not imply that the original data are normally distributed.

### Q11. What is the difference between population and sample?

**Answer:** A population is the complete set of interest; a sample is the observed subset used for inference. Sampling should match the deployment population. Random, representative samples reduce selection bias but do not eliminate it.

### Q12. What are mean, median, and mode?

**Answer:** Mean is the arithmetic average, median is the middle value, and mode is the most frequent value. Median is robust to outliers and is often preferred for skewed business metrics such as latency or income.

### Q13. What is variance versus standard deviation?

**Answer:** Variance is the average squared deviation from the mean. Standard deviation is its square root and has the same units as the original variable. Neither describes skewness or every distributional risk; inspect percentiles and outliers too.

### Q14. What is covariance?

**Answer:** Covariance indicates whether two variables move in the same or opposite direction:

`cov(X,Y) = E[(X-E[X])(Y-E[Y])]`

It is scale-dependent. Correlation standardizes it and is easier to compare. Neither proves causation.

### Q15. What is correlation versus causation?

**Answer:** Correlation means variables co-vary. Causation means changing one variable causes a change in another. Confounding, reverse causality, selection, and chance can produce correlation. Randomized experiments or credible causal designs are stronger evidence.

### Q16. What is a confidence interval?

**Answer:** A confidence interval is a range constructed using a procedure that has the stated coverage over repeated samples. For example, a 95% interval does not mean the current parameter has a 95% probability of being inside it under all interpretations.

Use bootstrap intervals for nonlinear metrics or limited distributional assumptions.

### Q17. What is a p-value?

**Answer:** Under the null hypothesis, the p-value is the probability of observing a statistic at least as extreme as the one observed. It is not the probability that the null hypothesis is true, not the probability of a false result, and not a measure of effect size.

Lead-level practice combines p-values with effect sizes, confidence intervals, sample size, and business impact.

### Q18. What is statistical significance versus practical significance?

**Answer:** Statistical significance indicates evidence against a null hypothesis; practical significance asks whether the effect matters operationally or commercially. Large samples can make tiny effects significant. Define material effect thresholds before the experiment.

### Q19. What is Type I versus Type II error?

**Answer:** Type I rejects a true null hypothesis (false positive). Type II fails to reject a false null hypothesis (false negative). The relative cost depends on the product: a false security alert differs from a missed fraud case.

### Q20. What is the difference between a parametric and nonparametric test?

**Answer:** Parametric tests assume a data distribution or parameters, often normality. Nonparametric tests rely less on distribution shape. Examples include t-tests versus Mann-Whitney or ANOVA versus Kruskal-Wallis. Robustness and sample size should guide selection.

### Q21. What is overdispersion?

**Answer:** Overdispersion occurs when variance exceeds the variance assumed by a count model, such as Poisson. It may indicate unobserved heterogeneity or clustering. Solutions include negative binomial models or hierarchical methods.

### Q22. How does selection bias affect ML?

**Answer:** If the training population differs systematically from the population receiving predictions, even a well-optimized model will generalize poorly. Examples include recommending only on records that received interventions or training from support tickets that omitted less severe cases.

---

## 3. Core ML Concepts

### Q23. What is supervised, unsupervised, semi-supervised, and reinforcement learning?

**Answer:**

- **Supervised:** labeled input-output pairs.
- **Unsupervised:** finds structure without labels.
- **Semi-supervised:** combines small labeled data with abundant unlabeled data.
- **Reinforcement learning:** agent learns actions through delayed rewards and state transitions.

The key interview distinction is not only label availability but also how data and feedback are generated.

### Q24. What is classification?

**Answer:** Classification predicts a discrete class. It may output probabilities or hard labels. Binary and multiclass use different losses and thresholds. Multilabel classification predicts one or more independent labels.

### Q25. What is regression?

**Answer:** Regression predicts a continuous target. Common objectives include squared error, absolute error, and quantile/Huber losses. It should account for censoring, heteroscedasticity, and distribution shift.

### Q26. What is clustering?

**Answer:** Clustering partitions observations based on similarity without known labels. K-means assumes spherical clusters and requires K, hierarchical clustering builds nested groups, and DBSCAN discovers density-based clusters and outliers.

### Q27. What is anomaly detection?

**Answer:** It identifies observations rare or inconsistent with normal patterns. Methods include robust z-scores, isolation forests, local density, one-class models, reconstruction error, and statistical control limits.

For imbalance, optimize thresholds using the operating cost and verify alerts on held-out or time-based data.

### Q28. What is the difference between prediction and inference?

**Answer:** Prediction emphasizes accurate future or unseen outcomes. Inference emphasizes estimating relationships and uncertainty. A high predictive accuracy model can have uninterpretable coefficients and does not establish causality.

### Q29. What is bias?

**Answer:** In ML, bias can mean:

- **Statistical bias:** estimator systematically differs from the true value.
- **Model underfitting:** overly simple assumptions.
- **Societal bias:** unfair outcomes across people or groups.

Clarify the meaning when discussing it.

### Q30. What is variance in ML?

**Answer:** Variance measures sensitivity to different training samples. High variance is associated with overfitting and unstable predictions. It is separate from data variance or estimator covariance.

### Q31. Explain the bias-variance trade-off.

**Answer:** A model with little flexibility has high bias and low variance. A highly flexible model has low bias and high variance. Error can be represented approximately as bias squared plus variance plus irreducible noise. The goal is minimum out-of-sample risk, not the lowest training error.

### Q32. What is overfitting?

**Answer:** Overfitting occurs when a model learns sample-specific noise or shortcuts and performs worse on unseen data. Remedies include more data, regularization, simpler features/models, early stopping, and stronger validation.

### Q33. What is underfitting?

**Answer:** Underfitting occurs when the model cannot represent the pattern. It has poor training and validation performance. Remedies include richer features, less regularization, or a more expressive model.

### Q34. What is regularization?

**Answer:** Regularization discourages overly complex solutions through constraints or penalties:

- **L1 (lasso):** sparse coefficients and feature selection.
- **L2 (ridge):** shrinks coefficients and stabilizes correlated features.
- **Elastic net:** combines L1 and L2.
- **Weight decay/dropout/early stopping:** approximate regularization in neural networks.

### Q35. What is the difference between parameters and hyperparameters?

**Answer:** Parameters are learned from training, such as weights or coefficients. Hyperparameters are selected before or through tuning, such as depth, learning rate, or regularization strength.

Hyperparameters must be tuned on validation data, never by reusing the test set.

### Q36. What is a loss function?

**Answer:** A loss function defines the objective the model minimizes during training. Examples include cross-entropy for classification and squared error for regression. A technical loss and business metric may differ, so the system should calibrate and threshold predictions to optimize the business objective.

### Q37. What is an objective, metric, and constraint?

**Answer:**

- **Objective:** function optimized during training.
- **Metric:** quantity used to evaluate performance.
- **Constraint:** required bound such as latency, memory, fairness, or cost.

A model can optimize a surrogate objective while the acceptance metric is revenue, safety, or SLA compliance.

### Q38. What is gradient descent?

**Answer:** Gradient descent minimizes a differentiable loss by repeatedly moving parameters opposite to the loss gradient:

`theta = theta - learning_rate * gradient`

Variants include batch, stochastic, and mini-batch. Adam and other adaptive optimizers help but require tuning and can perform poorly if comparisons are not controlled.

### Q39. What is a learning rate?

**Answer:** The learning rate scales parameter updates. Too low makes training slow or trapped at poor local areas. Too high creates divergence or oscillation. Schedules and warmups are commonly used for large models.

### Q40. What is an epoch, batch, and iteration?

**Answer:** An epoch is one pass through the complete training set. A batch is a subset used for one gradient update. Iterations are update steps. The number of iterations per epoch is approximately dataset size divided by batch size.

### Q41. What is generalization?

**Answer:** Generalization is performance on unseen data drawn from the intended distribution. It should be tested with appropriate data splits and continuous monitoring. A model with a high validation score can still fail under distribution shift or label drift.

### Q42. What is inductive bias?

**Answer:** Inductive bias is the set of assumptions used to prefer some solutions. Examples include linearity, translation invariance, smoothness, sparsity, and temporal dependence. It lets a model learn patterns beyond the observed data.

---

## 4. Data, Features, and Leakage

### Q43. Why is data quality critical?

**Answer:** Models amplify errors and inconsistent definitions. Important checks include missingness, duplication, schema drift, outliers, units, timestamps, label quality, class balance, and representativeness.

Use data contracts and automated validation rather than relying only on exploratory analysis.

### Q44. What is data leakage?

**Answer:** Leakage occurs when information unavailable at prediction time enters training or evaluation. Common sources are post-outcome fields, random splits for time-series data, duplicate records across splits, preprocessing fitted on all data, and target-derived identifiers.

Fix by anchoring every feature and label to a prediction timestamp and replaying the historical serving data path.

### Q45. How should a dataset be split?

**Answer:**

- **Random:** IID tabular data.
- **Time-based:** forecasting, risk, and online decisions.
- **Group-based:** avoid splitting sessions, users, hospitals, or accounts across folds.
- **Stratified:** preserve rare class proportions.

Production also needs a held-out test set never used for tuning.

### Q46. What is cross-validation?

**Answer:** Cross-validation estimates generalization by repeatedly training on subsets and testing on complementary folds. K-fold is common for IID data. Time-series rolling-origin and grouped cross-validation better match temporal or entity-based dependencies.

### Q47. What is train-validation-test leakage?

**Answer:** It occurs when validation or test information influences feature engineering, hyperparameter selection, model selection, or preprocessing. It produces optimistic estimates and can lead to a model that fails in production.

### Q48. What is feature engineering?

**Answer:** Feature engineering transforms raw data into representations useful to a model. Examples include aggregations, lags, ratios, bins, embeddings, text encodings, and domain indicators. It should preserve prediction-time availability and be versioned.

### Q49. What is a feature store?

**Answer:** A feature store manages feature definitions, validation, offline/online access, lineage, point-in-time correctness, reuse, and monitoring. A simple project may not need one; a multi-model organization usually benefits from shared data contracts and consistent serving.

### Q50. What is the difference between feature drift and concept drift?

**Answer:** Feature drift means input distributions changed. Concept drift means the relationship between input and target changed. Feature drift may or may not hurt performance; concept drift generally does, but label delay may prevent immediate detection.

### Q51. What is label delay?

**Answer:** Label delay is the time between prediction and valid outcome feedback. It affects retraining speed and monitoring. Fraud, churn, or loan outcomes may not be known for days or months. Use partial feedback and survival/progression-aware evaluation.

### Q52. What is sample bias?

**Answer:** Sample bias means the observed training population differs systematically from the deployment population. Mitigation includes weighted sampling, stratification, stratified metrics, augmentation, targeted collection, and representative holdouts.

### Q53. What is class imbalance?

**Answer:** Class imbalance means a target category is rare. Accuracy can become misleading. Options include class weights, balanced sampling, anomaly models, cost-sensitive loss, and threshold tuning.

Use a precision-recall curve and evaluate rare-group recall. Oversampling should happen inside the training fold, not before cross-validation.

### Q54. What is SMOTE?

**Answer:** SMOTE synthesizes minority-class samples through interpolation with nearest neighbors. It can help some algorithms but may create unrealistic samples, leak across folds, or fail for high-dimensional data. It is not a substitute for better data or an appropriate metric.

### Q55. What is missing data and how should it be handled?

**Answer:** Missingness may be missing completely at random, at random, or not at random. Options include deletion, median/model imputation, indicators, and models supporting missing values. Imputation must be fitted on training data, and missingness itself may be predictive.

### Q56. What is the curse of dimensionality?

**Answer:** In high dimensions, distances become less discriminative, samples become sparse, and models need more data. Dimensionality reduction, regularization, feature selection, embeddings, and stronger priors can help.

### Q57. What is scaling and normalization?

**Answer:** Scaling changes variable range or scale. Standardization uses mean and standard deviation. Min-max scaling maps values to a range. Scaling matters for KNN, SVMs, PCA, and gradient optimization but often not for trees.

Fit transforms on training data and persist them with the model.

### Q58. What is one-hot encoding versus ordinal encoding?

**Answer:** One-hot encoding represents categories as binary columns and assumes no order. Ordinal encoding assigns integers and implies order. Use ordinal only for genuinely ordered categories. Rare categories need grouping or hashing strategies.

### Q59. What is target encoding and why can it leak?

**Answer:** Target encoding replaces a category with a target-derived statistic. If fitted on all training data or includes current rows, it can leak. Use cross-fitted, time-safe, or regularized target encoding and test on unseen categories.

### Q60. What is collinearity?

**Answer:** Collinearity occurs when predictors are highly related. It makes coefficient estimates unstable and weakens interpretability. Ridge regularization, PCA, feature selection, or removing redundant features can help. Tree models handle it differently.

### Q61. What is a point-in-time feature?

**Answer:** A point-in-time feature is defined using only data known as of the prediction timestamp. It prevents future label or outcome data from entering historical training. Production retraining requires the same historical correctness guarantees.

---

## 5. Evaluation and Metrics

### Q62. What is a confusion matrix?

**Answer:** For binary classification:

- TP: predicted positive, actual positive.
- TN: predicted negative, actual negative.
- FP: predicted positive, actual negative.
- FN: predicted negative, actual positive.

### Q63. What is accuracy?

**Answer:** Accuracy is correct predictions divided by all predictions. It can be misleading for imbalanced classes, unequal costs, or changing prevalence.

### Q64. What is precision?

**Answer:** `Precision = TP / (TP + FP)`. It measures correctness among predicted positives. It is important when false positives are costly, such as expensive customer interventions.

### Q65. What is recall?

**Answer:** `Recall = TP / (TP + FN)`. It measures coverage of actual positives. It is important when missed positives are costly, such as serious fraud or disease detection.

### Q66. What is specificity?

**Answer:** `Specificity = TN / (TN + FP)`. It measures coverage of actual negatives. It is useful alongside sensitivity/recall in medical or safety contexts.

### Q67. What is F1 score?

**Answer:** `F1 = 2PR / (P + R)`. It is the harmonic mean of precision and recall. It assumes both are similarly important and is sensitive to prevalence. F-beta can emphasize recall or precision.

### Q68. What is the precision-recall trade-off?

**Answer:** Lowering a positive threshold generally increases recall and reduces precision, although this is not guaranteed in every tie. Choose the threshold based on downstream cost and capacity rather than maximizing one metric without context.

### Q69. What is a ROC-AUC?

**Answer:** ROC-AUC summarizes the true-positive versus false-positive trade-off across thresholds. It is insensitive to class prevalence but can be misleading for severe imbalance because false positives can dominate operationally.

### Q70. What is PR-AUC?

**Answer:** Precision-recall area summarizes performance for positive detections across thresholds. It is often more informative for rare positives. The baseline precision is class prevalence, so compare against the appropriate prevalence.

### Q71. What is calibration?

**Answer:** Calibration means predicted probabilities reflect observed frequencies. For example, among predictions of 0.70, approximately 70% should be positive. Brier score and reliability curves measure calibration. Logistic recalibration or isotonic regression can adjust probabilities.

### Q72. What is Brier score?

**Answer:** Brier score is the mean squared difference between predicted probability and the one-hot outcome. It rewards both discrimination and calibration. Lower is better.

### Q73. What is log loss?

**Answer:** Log loss heavily penalizes confident incorrect probabilities. It rewards calibrated probabilities but can be sensitive to extreme predictions and label noise.

### Q74. What is MAE?

**Answer:** Mean absolute error is the average absolute prediction difference. It is robust to outliers and reports error in target units.

### Q75. What is RMSE?

**Answer:** Root mean squared error is the square root of mean squared error. It emphasizes larger errors and is sensitive to outliers. Use it when large errors are disproportionately costly.

### Q76. What is MAPE and why can it fail?

**Answer:** MAPE is average absolute percentage error. It becomes unstable near zero and penalizes underprediction differently from overprediction. Alternatives include symmetric MAPE, WAPE, and quantile losses.

### Q77. What is R-squared?

**Answer:** R-squared is variance explained relative to a mean baseline. It can increase with added features and can be misleading outside linear or in-sample settings. Adjusted R-squared or held-out error is often more informative.

### Q78. How do you choose a threshold?

**Answer:** Convert prediction probabilities to decisions using an explicit cost matrix or capacity constraint. Define false-positive and false-negative costs, target recall or precision, and a safety margin. Validate threshold stability over time and slices.

### Q79. What is macro, micro, and weighted averaging?

**Answer:** Macro averages per-class metrics equally. Micro aggregates all observations and is class-size weighted. Weighted averaging weights per-class metrics by support. Report all when class imbalance or disparate impact matters.

### Q80. What is top-k accuracy?

**Answer:** Top-k accuracy considers a prediction correct if the true item appears among the highest k results. It is useful for recommender/search systems but not a substitute for ranking quality metrics such as NDCG or MAP.

### Q81. What is NDCG?

**Answer:** Normalized discounted cumulative gain evaluates ranked lists by relevance, placing greater value on relevant items near the top. It is normalized against the ideal ranking. Report cutoff-specific NDCG such as NDCG@10.

### Q82. What is MAP?

**Answer:** Mean average precision averages precision at each relevant item across queries, then averages across queries. It summarizes ranking and coverage but can be sensitive to label completeness.

### Q83. What is MRR?

**Answer:** Mean reciprocal rank measures how high the first relevant result appears. It is useful for known-answer retrieval and support use cases but ignores lower-ranked relevant documents.

### Q84. What is A/B testing?

**Answer:** An experiment randomly assigns units to control and treatment and compares outcomes. Define the unit of randomization, metric, minimum detectable effect, sample size, stopping rule, and guardrail metrics before launch.

### Q85. What is statistical power?

**Answer:** Power is the probability of detecting an effect when it exists. It depends on effect size, variance, sample size, significance level, and test design. Underpowered experiments produce inconclusive or unstable results.

### Q86. What is multiple hypothesis testing?

**Answer:** Testing many hypotheses increases the chance of false discoveries. Control methods include Bonferroni, Holm, and false discovery rate/Benjamini-Hochberg. Pre-register key metrics and avoid peeking.

### Q87. What is Simpson's paradox?

**Answer:** An aggregate trend can reverse within subgroups. It commonly occurs due to confounding and unequal subgroup proportions. Segment metrics and test for relevant covariates.

### Q88. What is uplift modeling?

**Answer:** Uplift modeling estimates the incremental effect of an intervention rather than raw outcome probability. It requires randomized treatment data and evaluates differences in outcomes by treatment and control. It is useful for targeting offers or outreach.

### Q89. What is cohort analysis?

**Answer:** Cohort analysis follows groups sharing an acquisition or time characteristic across periods. It controls for population composition and exposes retention or seasonality patterns. Choose cohort and age consistently.

---

## 6. Classical Algorithms

### Q90. How does linear regression work?

**Answer:** Linear regression models the target as a linear combination of features:

`y = Xw + b`

Ordinary least squares minimizes squared residuals. It is interpretable and fast but sensitive to outliers, collinearity, heteroscedasticity, and nonlinearity.

### Q91. How does logistic regression work?

**Answer:** Logistic regression models log-odds linearly and passes the value through a sigmoid:

`P(y=1|x) = sigmoid(wTx+b)`

It outputs calibrated probabilities under suitable assumptions and is a strong tabular baseline. The coefficients require careful interpretation in the presence of correlated features.

### Q92. What is softmax regression?

**Answer:** Softmax converts multiclass logits into probabilities summing to one. It is a linear classifier for mutually exclusive classes and is the output layer for multiclass neural networks.

### Q93. What is naive Bayes?

**Answer:** Naive Bayes applies Bayes' theorem with conditional independence assumptions. It is fast, small, and surprisingly strong for text baselines. The independence assumption is often false, but it can remain useful.

### Q94. How does K-nearest neighbors work?

**Answer:** KNN predicts from the labels or values of the nearest observations. It requires good feature scaling, distance choice, and memory-efficient search. In high dimensions it suffers from distance concentration and can have high serving cost.

### Q95. How does K-means work?

**Answer:** K-means alternates between assigning points to nearest centroids and updating centroids. It minimizes within-cluster squared distance. It is sensitive to scale, initialization, outliers, K choice, and nonconvex cluster shapes.

### Q96. How do you select K for K-means?

**Answer:** Use elbow analysis, silhouette score, stability, business interpretability, and downstream utility. A technical optimum is not enough if the clusters are not actionable.

### Q97. How does a decision tree work?

**Answer:** A tree recursively partitions features to reduce impurity or error. At each split it evaluates thresholds and feature values. It is interpretable and handles nonlinear interactions but can be unstable and overfit.

### Q98. What is entropy and Gini impurity?

**Answer:** Both measure node impurity for classification. Entropy is `-sum(p log p)` and Gini is `1-sum(p^2)`. Lower impurity indicates purer nodes. Differences in split quality are often small, while tuning and overfitting matter more.

### Q99. How does random forest work?

**Answer:** A random forest trains many decision trees on bootstrap samples and/or feature subsets, then aggregates predictions. Randomization reduces variance. It is robust and strong on tabular data but less interpretable and less compact than smaller models.

### Q100. What is bagging versus boosting?

**Answer:** Bagging trains independent or weakly dependent learners in parallel and averages them to reduce variance. Boosting trains sequential learners that correct previous residuals or loss, reducing bias. Random forest is bagging; GBM/XGBoost/LightGBM/CatBoost are boosting.

### Q101. How does gradient boosting work?

**Answer:** Each stage adds a weak learner that reduces the current differentiable loss. Regularization, subsampling, depth, and learning rate control performance. Modern systems use efficient histograms and native categorical handling.

### Q102. How does XGBoost differ from LightGBM?

**Answer:** XGBoost is mature and highly configurable. LightGBM uses leaf-wise growth and histogram bins for speed and memory efficiency. Leaf-wise growth can overfit small datasets; depth and leaf limits help. Other differences include ecosystem, tuning, and GPU behavior.

### Q103. How does CatBoost handle categoricals?

**Answer:** CatBoost uses ordered target statistics and categorical feature combinations to reduce target leakage and overfitting. It can perform well on medium tabular data with few tuning efforts.

### Q104. How does SVM work?

**Answer:** A support vector machine finds a maximum-margin separator. Kernels implicitly map features to higher-dimensional spaces. It can handle nonlinear boundaries, but scaling, hyperparameters, and inference memory are important. It is less natural for calibrated probability.

### Q105. What is a kernel?

**Answer:** A kernel computes similarity in a transformed feature space without explicitly constructing all transformed features. Linear, polynomial, RBF, and custom kernels are common. RBF and linear SVM choices depend on data size and dimensionality.

### Q106. What is principal component analysis?

**Answer:** PCA is an unsupervised linear transformation maximizing variance along orthogonal components. It can reduce noise and dimensionality, but principal components may be difficult to interpret and scaling is usually required.

### Q107. What is LDA?

**Answer:** Linear discriminant analysis finds directions maximizing class separation. It is both a classifier and dimensionality reduction method. It assumes class-conditional normal distributions and shared covariance.

### Q108. What is t-SNE?

**Answer:** t-SNE preserves local neighbor relationships for 2D/3D visualization. Distances between separated clusters are not reliable and the method is stochastic. Use UMAP or PCA for different visualization goals.

### Q109. What is UMAP?

**Answer:** UMAP is a manifold method useful for visualization and low-dimensional embeddings. It balances local and global structure and is more scalable than t-SNE in many cases. It is sensitive to parameters and should not be used alone as evidence of real clusters.

### Q110. What is association rule mining?

**Answer:** It discovers frequent item combinations using support, confidence, and lift. Apriori and FP-Growth are common algorithms. Lift above one indicates positive association after accounting for item prevalence.

### Q111. What is PCA versus factor analysis?

**Answer:** PCA creates components that explain variance. Factor analysis models latent factors that explain observed covariance, with a factor model and measurement assumptions. Factor analysis is more inferential; PCA is primarily dimensionality reduction.

---

## 7. Deep Learning

### Q112. What is a neural network?

**Answer:** A neural network composes differentiable layers that learn representations. Each neuron computes a weighted sum, adds bias, and applies a nonlinear activation. Training minimizes loss using backpropagation and gradient-based optimization.

### Q113. What is backpropagation?

**Answer:** Backpropagation applies the chain rule backward through the network to compute gradients of the loss with respect to parameters. Those gradients drive optimizers. It does not itself learn or search; it provides derivatives.

### Q114. What is an activation function?

**Answer:** Activations introduce nonlinearity and affect gradient flow. ReLU is common and efficient but can create dead units. GELU/SiLU are smooth alternatives. Sigmoid and tanh are useful in gates or bounded outputs but can saturate.

### Q115. Why is softmax used as an output layer?

**Answer:** Softmax converts logits to a probability distribution over mutually exclusive classes. Cross-entropy is the corresponding differentiable objective.

### Q116. What is a fully connected layer?

**Answer:** A dense layer connects every input to every output. It is flexible but has high parameter and compute cost. Convolutional or attention layers use structured sharing and reduce assumptions of independent features.

### Q117. What is CNN?

**Answer:** A convolutional neural network applies shared filters over spatial or sequential structures. It is efficient for grid-like data and captures local patterns. Pooling/downsampling and residual connections support representation hierarchies.

### Q118. What is pooling?

**Answer:** Pooling summarizes local regions, often by maximum or average. It reduces spatial dimensions and sensitivity to exact location. It may discard spatial detail; for dense tasks it is often replaced or learned with strides.

### Q119. What is batch normalization?

**Answer:** Batch normalization normalizes layer activations using batch statistics and learns scale and shift. It can stabilize and accelerate training. It couples examples and can differ in behavior with tiny batches or distributed training.

### Q120. What is layer normalization?

**Answer:** Layer normalization normalizes across features of each example. It is common in transformers and does not depend on batch size.

### Q121. What is dropout?

**Answer:** Dropout randomly disables activations during training. It acts as regularization and approximate ensemble training. It is usually disabled during inference.

### Q122. What is early stopping?

**Answer:** Training stops when validation performance stops improving for a patience period. It limits overfitting and is an inexpensive regularizer. The validation set should reflect production data.

### Q123. What is L1/L2 regularization in neural networks?

**Answer:** L1 encourages sparse weights; L2/weight decay shrinks weights and can improve stability. Modern training also relies on augmentation, dropout, normalization, and early stopping.

### Q124. What is vanishing or exploding gradient?

**Answer:** Gradients become extremely small or large through deep multiplication. Consequences include stalled or unstable learning. Remedies include residual connections, normalization, better initialization, appropriate activations, clipping, and carefully scaled architectures.

### Q125. What is gradient clipping?

**Answer:** Gradient clipping caps gradient norm or value. It prevents unstable updates in recurrent or large-model training. It is a safeguard but not a substitute for correcting learning rate or numerical issues.

### Q126. What is transfer learning?

**Answer:** Transfer learning initializes a model using knowledge learned on a related task or data. Fine-tuning updates some or all parameters on the target task. It is valuable when target data or compute are limited.

### Q127. What is fine-tuning versus feature extraction?

**Answer:** Feature extraction freezes a pretrained encoder and trains a small head. Fine-tuning updates selected or all model weights. Feature extraction is cheaper and safer; fine-tuning can improve in-domain performance but risks forgetting or overfitting.

### Q128. What is catastrophic forgetting?

**Answer:** Continual learning can cause a model to lose earlier task knowledge after new data updates. Remedies include replay, parameter regularization, adapters, parameter isolation, rehearsal, and staged evaluation.

### Q129. What is a residual connection?

**Answer:** A residual block learns an update added to an identity path:

`y = x + F(x)`

It improves gradient flow and makes very deep networks easier to train.

### Q130. What is attention?

**Answer:** Attention computes a weighted combination of value vectors based on query-key similarity. In transformers, self-attention lets tokens exchange context, while cross-attention connects different sequences or modalities.

### Q131. What is a transformer?

**Answer:** A transformer is a stack of attention and feed-forward layers using residual connections and normalization. It processes sequences in parallel and learns contextual representations. Scaling, position encoding, masking, and context management are core concepts.

### Q132. What is multi-head attention?

**Answer:** Multiple attention heads learn independent projection subspaces and aggregate them. Each head can capture different relationships, though head specialization is not guaranteed.

### Q133. What is positional encoding?

**Answer:** Transformers do not inherently process sequence order, so position signals are added or learned. Learned, sinusoidal, relative, rotary, and ALiBi representations have different length-generalization trade-offs.

### Q134. What is encoder-decoder versus encoder-only versus decoder-only?

**Answer:**

- **Encoder-only:** classification, embedding, or extraction.
- **Decoder-only:** autoregressive generation.
- **Encoder-decoder:** sequence-to-sequence tasks such as translation or summarization.

Modern models often use decoder-only architecture because it adapts to multiple tasks.

### Q135. What are embeddings?

**Answer:** Embeddings are dense vector representations that place semantically related objects close in vector space. Text, image, user, entity, or graph objects can be embedded. Embedding quality requires task-specific evaluation and drift monitoring.

### Q136. What is contrastive learning?

**Answer:** Contrastive learning pulls positives together and pushes negatives apart. It is useful for embeddings and representation learning. Negative sampling and hard-negative mining strongly affect quality.

### Q137. What is self-supervised learning?

**Answer:** It creates training labels from the data itself, such as predicting masked text or future states. It enables pretraining from abundant unlabeled data and is then adapted to supervised tasks.

### Q138. What is masked language modeling?

**Answer:** Masked language modeling hides tokens and asks the model to predict them using surrounding context. It trains encoder representations. Causal language modeling predicts the next token from prior tokens.

### Q139. What is autoregressive generation?

**Answer:** Autoregressive generation predicts one token and feeds it back to predict the next:

`P(x1,...,xn) = product(P(xi | x1,...,x(i-1)))`

This has latency and compounding-error implications.

### Q140. What is temperature in LLM decoding?

**Answer:** Temperature scales logits before softmax. Lower values make outputs sharper and more deterministic; higher values increase diversity. It does not make a model factual or safe.

### Q141. What is top-k or top-p sampling?

**Answer:** Top-k restricts sampling to k likely tokens. Top-p (nucleus) restricts to a cumulative probability threshold. Both reduce unlikely tokens, with top-p adapting dynamically to the distribution.

### Q142. What is greedy decoding?

**Answer:** Greedy decoding selects the highest-probability next token. It is fast and stable but may miss a more globally coherent sequence. Beam search evaluates alternative prefixes.

### Q143. What is beam search?

**Answer:** Beam search retains a fixed number of highest-scoring partial sequences. It improves over greedy decoding but can favor generic output and remain computationally costly.

### Q144. What is perplexity?

**Answer:** Perplexity is exponentiated average negative log-likelihood. Lower perplexity indicates better next-token prediction on a test set. It does not directly measure usefulness, factuality, or safety.

### Q145. What is hallucination?

**Answer:** Hallucination is confident output not supported by evidence or reality. Causes include incomplete training data, retrieval gaps, distribution shift, and overconfident decoding. Mitigations include grounded generation, RAG, citation enforcement, abstention, verification, and human review.

### Q146. What is prompt engineering?

**Answer:** Prompt engineering defines instructions, context, output format, examples, and constraints. It is useful but brittle; production systems should combine prompts with retrieval, schemas, tools, guardrails, evaluation, and version control.

### Q147. What is few-shot learning?

**Answer:** Few-shot prompting provides a few examples of the desired behavior. The model infers the pattern from context without weight updates. It can be sensitive to example order, format, and retrieval quality.

### Q148. What is zero-shot versus few-shot?

**Answer:** Zero-shot uses instructions with no examples. Few-shot adds examples. In production, few-shot is often replaced or augmented by retrieval and constrained output schemas.

### Q149. What is chain-of-thought prompting?

**Answer:** It prompts a model to produce intermediate reasoning. It can improve some tasks but can expose sensitive or unreliable reasoning and still be incorrect. Prefer concise tool-based reasoning, structured decision traces, or hidden reasoning when the API supports it.

### Q150. What is LoRA?

**Answer:** Low-Rank Adaptation adds trainable low-rank matrices to frozen pretrained weights. It lowers memory and compute cost and allows efficient task adapters. It may limit some behavioral changes relative to full fine-tuning.

### Q151. What is quantization?

**Answer:** Quantization represents model weights or activations with fewer bits. It reduces memory and can improve throughput. Trade-offs include calibration quality, accuracy loss, hardware support, and compatibility.

### Q152. What is distillation?

**Answer:** Distillation trains a small student model to imitate a teacher or soft targets. It can reduce serving cost and latency. It may inherit teacher biases and requires representative distillation data.

### Q153. What is pruning?

**Answer:** Pruning removes unneeded weights, neurons, heads, or channels. Structured pruning is often hardware-friendly; unstructured pruning can reduce parameter counts but not always latency.

### Q154. What is KV cache?

**Answer:** The key-value cache stores attention state from previously generated tokens. It avoids recomputing earlier keys and values but consumes memory that grows with context and concurrent users.

### Q155. What is context window?

**Answer:** The context window is the maximum prompt-plus-output token budget represented by a model. Longer context may increase latency, memory, cost, and retrieval noise. It does not guarantee perfect use of every context item.

### Q156. What is prompt injection?

**Answer:** Prompt injection occurs when untrusted text in documents, websites, or user input causes a model to ignore instructions or perform unwanted actions. Defenses include privileged instruction separation, output schemas, tool allowlists, least privilege, data sanitization, human approval, and monitoring.

---

## 8. RAG, Agents, and AI Architecture

### Q157. What is RAG?

**Answer:** Retrieval-Augmented Generation retrieves relevant external context and provides it to a model for grounded generation. Core stages are ingestion, chunking, indexing, retrieval, reranking, prompt construction, generation, citation, and feedback.

### Q158. What are common RAG failure modes?

**Answer:** Bad chunk boundaries, stale indexes, poor metadata, insufficient recall, low reranker quality, lost table structure, duplicate data, prompt bloat, low retrieval precision, and unsupported generation. Evaluate retrieval and generation separately.

### Q159. What metrics evaluate retrieval?

**Answer:** Recall@k, precision@k, NDCG@k, MRR, and hit rate. End-to-end metrics include groundedness, answer correctness, citation fidelity, abstention, latency, cost, and user satisfaction.

### Q160. How should RAG chunk documents?

**Answer:** Preserve semantic units and document structure. Use overlap for context, metadata for filtering, and document-specific strategies for tables or code. Avoid chunks that are too small or too large; measure against a retrieval benchmark.

### Q161. What is hybrid search?

**Answer:** Hybrid search combines lexical and vector retrieval. Lexical search captures exact terms and identifiers; vector search captures semantic similarity. Fusion methods such as reciprocal rank fusion or learned reranking combine them.

### Q162. What is reranking?

**Answer:** Reranking uses a stronger cross-encoder or retrieval model to reorder a candidate set. It generally improves precision but adds latency. Retrieve broadly, rerank narrowly.

### Q163. What is an agent?

**Answer:** An agent selects actions or tools based on goals and observations. A useful agent architecture includes state, available tools, permissions, execution loops, validation, timeouts, retries, human approval, and termination conditions.

### Q164. What is the difference between a workflow and an agent?

**Answer:** A workflow is deterministic or predefined. An agent adds dynamic planning and tool selection. Use workflows for predictable steps and agents only where variability justifies the risk and cost.

### Q165. What is tool calling?

**Answer:** Tool calling lets a model emit structured requests to external functions. The service validates schema, authorization, parameters, and side effects. The model does not directly execute production privileges.

### Q166. How do you prevent an agent from making irreversible mistakes?

**Answer:** Use allowlists, least privilege, dry runs, confirmation gates, idempotency, budgets, policy checks, audit logs, human approval for sensitive actions, and rollback mechanisms.

### Q167. What is grounding?

**Answer:** Grounding connects model claims to external evidence or user-provided facts. It is stronger than simply injecting context if citations and claim-level verification are enforced.

### Q168. What is an AI system of record?

**Answer:** It is the authoritative source for a user's truth or decision context, such as CRM, ERP, document store, or state database. RAG indexes and vector stores should serve discovery, not silently become the only record for critical data.

### Q169. What is model routing?

**Answer:** Model routing sends requests to different models or modes based on complexity, risk, modality, cost, or policy. It can combine a cheap classifier with a larger model. Route decisions must be monitored and bounded.

### Q170. What is a fallback model?

**Answer:** A fallback is a lower-cost or more reliable alternative invoked on provider failure, timeout, policy rejection, or quality threshold failure. Fallback behavior should preserve privacy and user-facing status.

### Q171. What is guardrail architecture?

**Answer:** Guardrails include input validation, prompt policies, retrieval filters, content classifiers, output schemas, tool authorization, sensitive-data controls, and human escalation. Guardrails should be defense in depth, not a single regex or prompt.

### Q172. What is retrieval graph vs vector RAG?

**Answer:** Vector RAG retrieves semantic chunks. Graph RAG adds entities and relationships for multi-hop reasoning. Graphs help explain connectivity and structured joins but add extraction, identity, freshness, and governance complexity.

### Q173. How do you design a reliable AI service API?

**Answer:** Use versioned APIs, typed requests/responses, idempotency, trace IDs, correlation IDs, timeouts, retries, circuit breakers, input limits, output validation, observability, and service-level objectives. Propagate model and prompt versions in metadata.

---

## 9. MLOps and Production

### Q174. What is MLOps?

**Answer:** MLOps automates and governs data, training, validation, deployment, serving, monitoring, rollback, and lifecycle operations. It extends DevOps with data/model lineage and ML-specific quality checks.

### Q175. What is CI/CD versus CT?

**Answer:** CI validates code and training assets. CD deploys approved artifacts. CT continuously retrains or retriggers pipelines based on data, schedule, or drift. CT requires data-quality and promotion gates.

### Q176. What is a model registry?

**Answer:** A model registry stores versioned model artifacts, metadata, lineage, approvals, signatures, deployment environment, and lifecycle state. It enables promotion and rollback.

### Q177. What is model lineage?

**Answer:** Model lineage tracks code, data snapshots, feature definitions, hyperparameters, environment, model artifact, evaluation, and deployment. It supports reproducibility and incident investigation.

### Q178. What is reproducibility?

**Answer:** Reproducibility means a repeatable result with the same code, data, environment, and seeds. ML additionally needs package locks, artifact hashes, dataset versions, random seeds, hardware details, and deterministic pipelines.

### Q179. What is online versus offline evaluation?

**Answer:** Offline evaluation uses historical or held-out data. Online evaluation observes real users through experiments or shadow traffic. Offline tests are fast but may not reflect user behavior; online tests measure business impact.

### Q180. What is shadow deployment?

**Answer:** A shadow deployment sends copies of traffic to a model without affecting users. It validates latency and errors but may not observe a changed user response. It must avoid side effects and leakage.

### Q181. What is canary deployment?

**Answer:** A canary exposes a small user or traffic slice to a new model and expands if guardrails pass. It limits blast radius but requires randomization and reliable monitoring.

### Q182. What is an A/B test for model rollout?

**Answer:** It randomly compares model variants on business or quality metrics. It should include duration, unit, stopping rule, guardrails, and sufficient power.

### Q183. What is batch versus real-time inference?

**Answer:** Batch inference processes many records at scheduled intervals. Real-time inference responds during a request. Batch is cheaper and simpler for historical updates; real-time needs low latency, feature serving, scaling, and caching.

### Q184. What is request-response versus streaming inference?

**Answer:** Request-response waits for completion. Streaming emits partial output as soon as it is available. Streaming improves perceived latency but needs cancellation, partial-result handling, and correct usage/cost accounting.

### Q185. What is model latency?

**Answer:** It is processing time for inference. P50 measures median, while P95/P99 expose tail latency. Tail latency, queueing, network, retrieval, and dependencies often dominate end-to-end SLA.

### Q186. What is throughput?

**Answer:** Throughput is work completed per time, often requests or tokens per second. It differs from latency and capacity planning must consider concurrency and tail behavior.

### Q187. What is autoscaling?

**Answer:** Autoscaling adjusts capacity based on demand signals. For ML it may scale on queue depth, GPU utilization, RPS, or memory. Scale-down delays and cold-start latency prevent thrashing.

### Q188. What is model quantization at serving time?

**Answer:** It reduces weight/activation precision to save memory or improve throughput. Validate accuracy, numerical stability, supported kernels, and tail latency.

### Q189. What is model drift monitoring?

**Answer:** Monitor input drift, prediction drift, label drift, output quality, subgroup performance, latency, cost, and business outcomes. Choose thresholds with baseline behavior and label delay in mind.

### Q190. What is a data quality monitor versus a model monitor?

**Answer:** Data quality monitors schema, missingness, ranges, uniqueness, and freshness. Model monitors assess performance, drift, calibration, bias, and serving behavior. Both are required.

### Q191. What is performance decay?

**Answer:** Performance decays when distributions or relationships change. Retraining can improve it only when feedback and new labels capture the changed system. If feedback is biased or stale, retraining can amplify errors.

### Q192. How do you manage retraining?

**Answer:** Define triggers, data windows, validation gates, promotion rules, rollback, and monitoring. Retrain on schedule or drift, but use performance not merely elapsed time. Keep immutable datasets and full lineage.

### Q193. What is a champion-challenger model?

**Answer:** The champion is the current production model; challenger models compete using shadow, canary, or experiment traffic. Promote only if predefined criteria improve, guardrails pass, and cost is acceptable.

### Q194. What is a feature/data contract?

**Answer:** A contract defines feature semantics, type, freshness, allowed range, ownership, lineage, SLA, and compatibility. It gives upstream and downstream teams an enforceable interface.

### Q195. What is a data lakehouse?

**Answer:** A lakehouse combines low-cost object storage and open formats with table capabilities such as ACID transactions, schema, time travel, and query engines. It supports ML data reuse and lineage.

### Q196. What is data partitioning?

**Answer:** Partitioning organizes data for efficient access, often by date or tenant. Poor partitioning creates small files or skew. ML pipelines should balance scan cost, concurrency, and recomputation.

### Q197. What is data skew?

**Answer:** Data skew occurs when some keys or partitions contain much more data than others. It slows distributed jobs and destabilizes samples. Mitigation includes salting, adaptive execution, repartitioning, and filtering.

### Q198. What is exactly-once processing?

**Answer:** Exactly-once means every event affects downstream state once despite retries or failures. Distributed systems often combine idempotency, transaction IDs, durable checkpoints, and transactional sinks; exact semantics must be validated per component.

### Q199. What is idempotency?

**Answer:** Idempotency means repeating an operation produces the same result as one execution. It is critical for retries in training, ingestion, inference callbacks, and tool actions.

### Q200. What is a circuit breaker?

**Answer:** A circuit breaker stops calls to an unhealthy dependency after a failure threshold. It protects the system and allows recovery. It should support half-open probes and a bounded fallback.

### Q201. What is a retry budget?

**Answer:** A retry budget limits retries so they do not amplify an outage. Use exponential backoff, jitter, and retry only transient failures. Retries should preserve latency SLO and downstream capacity.

### Q202. What is graceful degradation?

**Answer:** The system maintains partial service when components fail. Examples include cached recommendations, keyword search, rules, or a simpler model. Define explicit quality and user messaging limits.

### Q203. What is observability for AI?

**Answer:** Observability includes logs, traces, metrics, prompts/inputs with privacy controls, retrieved context, model versions, tool calls, costs, tokens, latency, and output quality. Trace every user journey through data, model, retrieval, tools, and dependencies.

### Q204. What is responsible AI?

**Answer:** Responsible AI requires fairness, transparency, privacy, security, safety, reliability, accountability, and human oversight appropriate to the use case. It should be embedded in design, not a post-launch checklist.

### Q205. What is AI governance?

**Answer:** Governance establishes ownership, approved use cases, risk tiers, data/model cards, approval gates, testing, monitoring, incident response, auditing, and lifecycle retirement. The scope should scale with risk.

### Q206. What is an AI model card?

**Answer:** A model card documents intended use, out-of-scope use, training data, architecture, evaluation, fairness, limitations, risks, maintenance, and ownership. It is a handoff and audit artifact.

### Q207. What is differential privacy?

**Answer:** Differential privacy limits whether a query or model reveals an individual's presence by adding controlled noise. It is measured by privacy parameters such as epsilon and delta. Strong privacy usually trades against utility.

### Q208. What is federated learning?

**Answer:** Federated learning trains shared models while data remains locally distributed. Devices or institutions exchange gradients or model updates. It reduces central data exposure but introduces communication, heterogeneity, security, and aggregation challenges.

### Q209. What is explainability?

**Answer:** Explainability provides reasons or evidence for a prediction. Global methods describe overall behavior; local methods explain one prediction. SHAP and feature importance are useful but do not prove causality or complete human understanding.

### Q210. What is SHAP?

**Answer:** SHAP assigns feature contributions using Shapley values from cooperative game theory. It has consistent theoretical properties for additive explanations, but feature dependence, approximation, and misleading presentation remain concerns.

### Q211. What is LIME?

**Answer:** LIME fits an interpretable local surrogate around a prediction. Its stability depends on perturbation design and neighborhood. It is useful for human inspection but not definitive causality.

### Q212. What is counterfactual explanation?

**Answer:** A counterfactual explains the smallest valid change that would alter a prediction. It must satisfy actionability, plausibility, and constraints. It should not suggest changes an individual cannot reasonably make.

### Q213. What is fairness in ML?

**Answer:** Fairness is group- or individual-level treatment assessed against a defined criterion. Common metrics include demographic parity, equal opportunity, equalized odds, and calibration. They can conflict mathematically and require stakeholder decisions.

### Q214. What is demographic parity?

**Answer:** Demographic parity means the proportion selected or positive is similar across groups. It may ignore qualification or true outcome rates and may require intervention in selection.

### Q215. What is equal opportunity?

**Answer:** Equal opportunity requires similar true-positive rates across protected groups. It focuses on people who should receive a favorable outcome but does not necessarily equalize false-positive rates.

### Q216. What is equalized odds?

**Answer:** Equalized odds requires equal true-positive and false-positive rates across groups. It is stronger in some contexts but may be impossible under different base rates or calibration constraints.

### Q217. What is adversarial robustness?

**Answer:** Robustness means a model maintains behavior against perturbations or malicious inputs. Defenses include adversarial training, input filtering, certification, ensembling, and constrained actions. No defense guarantees complete safety.

### Q218. What is model poisoning?

**Answer:** Poisoning inserts malicious data to alter model behavior. It can occur in training or feedback loops. Mitigation includes trusted data sources, access control, provenance, anomaly detection, and rollback.

### Q219. What is prompt/data exfiltration?

**Answer:** A model or agent may reveal secrets from prompts, retrieval, memory, or tools. Use secret-free prompt paths, access filtering, output scanning, least privilege, and sensitive-data redaction.

---

## 10. RAG/LLM Evaluation and Security

### Q220. How do you evaluate an LLM application end to end?

**Answer:** Define a representative task set, use separate retrieval and generation metrics, include difficult/negative examples, judge output claims and citations, test latency/cost, and track slices such as language or document type. Use human calibration and repeated or consensus labels for subjective criteria.

### Q221. What is an LLM-as-a-judge?

**Answer:** A language model scores another model's answer for correctness, relevance, or style. It scales evaluation but can have bias, position effects, and weak factual judgment. Calibrate it against human labels and use blinded, multiple-rater protocols.

### Q222. What is an evaluation dataset?

**Answer:** It contains realistic inputs and expected outputs or rubrics. It should be versioned, representative, leakage-safe, and periodically refreshed. Separate regression tests from dynamic online feedback.

### Q223. What is hallucination reduction with RAG?

**Answer:** Retrieve high-quality evidence, constrain generation to supplied context, require citations, detect unsupported claims, and abstain when evidence is insufficient. RAG reduces unsupported context gaps but does not guarantee correctness.

### Q224. What is groundedness?

**Answer:** Groundedness measures whether generated claims are supported by retrieved or supplied evidence. It is claim-level in mature evaluations, not just an overall fluency score.

### Q225. What is answer relevance?

**Answer:** Relevance measures whether the answer addresses the user's intent. It can be correct but not useful if too verbose or misses a requirement. Judge against explicit acceptance criteria.

### Q226. What is context precision?

**Answer:** Context precision asks whether relevant retrieved passages rank ahead of irrelevant passages. It complements recall and should be computed by query.

### Q227. What is context recall?

**Answer:** Context recall asks whether all required supporting passages were retrieved. It is useful for complex questions that require facts from multiple documents.

### Q228. What is RAGAS or another framework used for?

**Answer:** RAG evaluation frameworks provide automation for faithfulness, relevance, retrieval quality, and answer correctness. They are starting tools, not ground truth; calibrate scores on real human-labeled examples.

### Q229. How do you prevent prompt leakage?

**Answer:** Avoid secrets in prompts, sanitize tool outputs, restrict model-visible instructions, isolate tenants, and log only approved fields. Prompt confidentiality also depends on provider, region, retention, and security policies.

### Q230. How do you isolate tenants?

**Answer:** Use tenant-specific indexes or strict metadata filters, authorization at retrieval and tools, separate secrets and storage where required, tenant-aware caching, and tests for cross-tenant access.

---

## 11. Optimization and System-Level ML

### Q231. What is convex optimization?

**Answer:** A convex objective has no local minima distinct from the global minimum over a convex feasible set. Linear and logistic regression are convex with standard losses. Neural networks are generally nonconvex.

### Q232. What is gradient vanishing in deep networks?

**Answer:** Gradients shrink through repeated multiplication and leave early layers effectively unchanged. Residuals, normalization, and activations help.

### Q233. What is stochastic gradient descent?

**Answer:** SGD samples a batch to estimate the gradient. It scales to large data and introduces useful noise. Mini-batch SGD is the most common deep learning mode.

### Q234. What is momentum?

**Answer:** Momentum maintains an exponentially weighted velocity of gradients. It accelerates consistent directions and can reduce oscillation.

### Q235. What is Adam?

**Answer:** Adam combines momentum and per-parameter adaptive learning rates using moving averages. It is robust and easy to start with but should be tuned and compared fairly. AdamW applies weight decay correctly.

### Q236. What is learning-rate warmup?

**Answer:** Warmup starts with a small learning rate and increases it before a decay schedule. It is useful for large transformer training where early large updates may destabilize activation or parameter states.

### Q237. What is mixed-precision training?

**Answer:** Mixed precision uses lower precision such as FP16/BF16 for some operations and higher precision for sensitive accumulations. It lowers memory and can increase throughput if hardware supports it.

### Q238. What is distributed data parallel training?

**Answer:** Data parallel workers train on data shards and synchronize gradients or parameters. It scales throughput, but communication and synchronization reduce ideal efficiency.

### Q239. What is model parallelism?

**Answer:** Model parallelism partitions a model across devices due to size or memory. Pipeline parallelism partitions stages; tensor parallelism shards operations. It adds communication and complexity.

### Q240. What is catastrophic out-of-memory failure?

**Answer:** It occurs when activations, optimizer state, parameters, gradients, or KV cache exceed memory. Solutions include microbatching, gradient checkpointing, ZeRO, CPU offload, sharding, and quantization.

### Q241. What is gradient accumulation?

**Answer:** Gradients accumulate over several small batches before an optimizer step, approximating a larger batch. It reduces memory but may change synchronization and throughput.

### Q242. What is mixed expert routing?

**Answer:** Mixture-of-experts routes tokens or samples to specialized subnetworks. It can increase capacity without equal compute but introduces load balancing, routing, deployment, and reliability complexity.

### Q243. What is speculative decoding?

**Answer:** A fast draft model proposes several tokens that a larger target model verifies. It can reduce LLM latency if acceptance is high, with exact or controlled output semantics.

### Q244. What is continuous batching?

**Answer:** Continuous batching schedules new sequences as active sequences finish in each iteration, improving GPU utilization. It is important for serving many variable-length LLM requests.

### Q245. What is cache-aware serving?

**Answer:** It uses prompt prefix, embedding, retrieval, or response caches to reduce repeated work. Caches require tenant isolation, TTL, invalidation, and freshness controls.

---

## 12. Senior-Level Case Interview Prompts

### Q246. How would you predict employee churn?

**Answer:** Clarify the event and horizon, label status, required interventions, and leakage boundaries. Define groups, use point-in-time features, compare logistic, trees, and gradient boosting, and evaluate recall, precision, ranking, calibration, and fairness.

Production components include feature freshness, weekly scoring, human follow-up capacity, experiment to measure intervention effect, and drift on role/manager group metrics.

### Q247. How would you detect fraudulent transactions?

**Answer:** Label confirmed and potential fraud carefully, considering delayed outcomes. Use account, device, merchant, velocity, and graph features. Evaluate precision-recall at decision capacity and by transaction type.

Serve in milliseconds or asynchronously, include human review, hard blocks, adaptive thresholds, drift monitoring, and adversarial test cases.

### Q248. How would you build a recommendation system?

**Answer:** Clarify offline and real-time constraints, catalog, feedback, cold start, and user patience. Candidate generation often uses collaborative, content, or embedding retrieval, followed by ranking and business rules.

Measure recall/NDCG offline and watch CTR, conversion, dwell, diversity, novelty, fairness, and incrementality. Avoid leakage from future interactions.

### Q249. How would you build demand forecasting?

**Answer:** Define horizon, granularity, and objective. Use causal, seasonal, trend, calendar, promotion, and price features. Split chronologically and compare naive, statistical, tree, and deep baselines.

Evaluate WAPE/MAE/RMSE by time and product slice. Monitor forecast bias and quantile calibration. Consider hierarchical reconciliation and inventory constraints.

### Q250. How would you build document search for an enterprise?

**Answer:** Start with a corpus and query benchmark. Implement ACL-aware ingestion, parsers, chunking, metadata, lexical and vector indexes, hybrid retrieval, reranking, citations, and answer generation.

Evaluate recall@k/NDCG and groundedness. Optimize stale index refresh, cross-tenant isolation, table/PDF handling, and fallback behavior.

### Q251. How would you build a support-agent copilot?

**Answer:** Separate retrieval, policy, response drafting, tool authorization, and escalation. Use existing cases and KB articles, citations, and typed tool calls. Evaluate resolution quality, groundedness, latency, cost, and unsafe actions.

Keep account actions behind human approval initially. Log trace data, provide feedback, and measure whether it improves first-response and resolution time.

### Q252. How would you handle a model that degrades after launch?

**Answer:** Preserve traffic and trace state, compare offline baselines, identify data, labels, features, dependencies, and deployment changes. Roll back or disable tool/model if the risk is immediate.

Quantify slices and root cause, retrain or fix upstream data, validate point-in-time correctness, redeploy through canary, and document incident actions.

### Q253. How would you decide build versus buy for an LLM platform?

**Answer:** Score sensitivity, latency, cost, data residency, customization, model quality, reliability, lock-in, integration, and team capability. Avoid provider-only implementation; abstract the model interface and evaluate workload on representative data.

Use a phased approach: hosted baseline, private gateway and gateway fallback, then selective fine-tuning or self-hosting where unit economics and control justify it.

### Q254. How would you lead a team of mixed DS/engineering capabilities?

**Answer:** Set shared ML lifecycle standards, data contracts, experiment tracking, evaluation templates, model cards, and ownership. Pair data scientists with ML engineers, simplify the toolchain, and use reusable components.

Measure outcomes and production readiness rather than model count or notebook volume. Establish technical reviews and incident learning without slowing small experiments.

### Q255. How do you align ML work with business outcomes?

**Answer:** Start with the decision and value, translate it into measurable targets, define guardrails and control constraints, and run a baseline or experiment. Separate model metrics from decision metrics and report confidence intervals.

Maintain an outcome owner, not only a data owner, and stop work if technical improvements do not affect the business objective.

---

## 13. SQL and Python for DS/ML Interviews

### Q256. How do you calculate a rolling average in SQL?

**Answer:** Use a window function:

```sql
SELECT
    date,
    metric,
    AVG(metric) OVER (
        ORDER BY date
        ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
    ) AS rolling_7d
FROM daily_metrics;
```

Adjust for calendar days if the table may have missing dates.

### Q257. How do you find duplicate records?

**Answer:**

```sql
SELECT user_id, event_time, COUNT(*) AS occurrences
FROM events
GROUP BY user_id, event_time
HAVING COUNT(*) > 1;
```

Then define whether duplicates are true duplicates or valid repeated events.

### Q258. How do you find retention?

**Answer:** Derive first activity cohort and activity at each age:

```sql
WITH firsts AS (
    SELECT user_id, MIN(activity_date) AS first_date
    FROM activity
    GROUP BY user_id
)
SELECT
    f.first_date,
    COUNT(DISTINCT CASE WHEN a.activity_date = f.first_date THEN a.user_id END) AS day0
FROM firsts f
LEFT JOIN activity a ON a.user_id = f.user_id
GROUP BY f.first_date;
```

Production retention uses precise cohort and interval SQL.

### Q259. How do you split a list into train/test safely in Python?

**Answer:**

```python
from sklearn.model_selection import train_test_split

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y,
)
```

Use group or time-aware splitters when the data has entities or chronology.

### Q260. How do you construct a leakage-safe preprocessing pipeline?

**Answer:**

```python
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression

pipeline = Pipeline([
    ("scaler", StandardScaler()),
    ("model", LogisticRegression(class_weight="balanced")),
])
```

The scaler is fitted inside each cross-validation fold, so validation data cannot influence preprocessing.

### Q261. How do you evaluate a binary classifier?

**Answer:**

```python
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    precision_recall_curve,
    roc_auc_score,
)

print(confusion_matrix(y_test, y_pred))
print(classification_report(y_test, y_pred))
print(roc_auc_score(y_test, y_prob))
```

The probability threshold and chosen metric should align with operating cost.

### Q262. How does NumPy broadcasting work?

**Answer:** NumPy compares array dimensions from the end and expands dimensions of length one or absent. It avoids explicit loops and memory copies.

Example: an `(3,1)` array broadcasts with `(1,4)` to `(3,4)`.

### Q263. What is a pandas `SettingWithCopyWarning`?

**Answer:** It warns that code may modify a temporary derived view instead of the original DataFrame. Use `.copy()` for intentional new data and assign through `.loc` explicitly.

### Q264. What is the difference between `loc` and `iloc`?

**Answer:** `loc` selects by labels; `iloc` selects by integer positions. This distinction matters for index reset, duplicate labels, and pipelines.

### Q265. How do you detect and handle outliers?

**Answer:** Choose robust visualization and rules based on domain context. IQR, median absolute deviation, robust z-scores, winsorization, or per-slice rules may help. Do not remove every extreme automatically: an extreme can be fraud or a valid business event.

---

## 14. Formula and Mental-Model Cheat Sheet

| Concept | Formula or rule |
|---|---|
| Mean | `sum(x) / n` |
| Variance | `sum((x-mean)^2) / (n-1)` for sample variance |
| Bayes | `P(H|E) = P(E|H)P(H)/P(E)` |
| Accuracy | `(TP+TN)/(TP+TN+FP+FN)` |
| Precision | `TP/(TP+FP)` |
| Recall | `TP/(TP+FN)` |
| Specificity | `TN/(TN+FP)` |
| F1 | `2PR/(P+R)` |
| RMSE | `sqrt(mean((y-yhat)^2))` |
| MAE | `mean(abs(y-yhat))` |
| R-squared | `1 - SSE/SST` |
| Logistic probability | `sigmoid(wTx+b)` |
| Gradient step | `theta = theta - lr * gradient` |
| Linear model | `y = Xw+b` |

### Interview mental models

- **Baseline first:** simple and measurable before complex.
- **Unit of prediction:** specify entity and timestamp.
- **Leakage:** only data known at prediction time.
- **Metric:** align with decisions and costs.
- **Slices:** average hides failures.
- **Uncertainty:** intervals and calibration matter.
- **Distribution:** deployment differs from training.
- **Latency/cost:** serving is part of accuracy.
- **Lifecycle:** training is only one stage.
- **Governance:** ownership, risk, and rollback.
- **Data quality:** garbage data is a system problem.
- **Trade-offs:** state assumptions and alternatives.

---

## 15. Rapid Interview Answers

**Why is accuracy not enough?** It hides rare-class, cost, and slice failures.

**How do you detect overfitting?** Compare train/validation curves and test on an untouched holdout.

**How do you handle missing values?** Diagnose missingness mechanism, baseline imputation, add indicators, and fit transforms only on training data.

**What is cross-validation used for?** Estimate generalization and tune hyperparameters without wastefully using only one split.

**What is regularization used for?** Constrain model complexity and improve generalization.

**How do you handle imbalance?** Use appropriate metric, class weight or sampling, cost threshold, and rare-group slices.

**What makes a good baseline?** Simple, comparable, reproducible, and tied to a real prior behavior.

**How do you prove a model is ready?** Predefined offline criteria, slices, calibration, robustness, load test, guardrails, lineage, rollback, and a controlled online result.

**What is data drift?** Input distribution has changed.

**What is concept drift?** Relationship between inputs and target changed.

**How do you choose hyperparameters?** Use validation/outer cross-validation and tune only inner folds; do not tune on the test set.

**What is the most important ML principle?** The unit of prediction, label validity, and evaluation data must match future production.

**What should you monitor after launch?** Features, data, predictions, output quality, slices, latency, cost, dependencies, and business outcomes.

**How do you explain a model?** Combine model documentation, global and local explanations, feature lineage, and examples; never claim explanations establish causality.

**Why can a 99% accurate model be useless?** If 99% of outcomes are negative and every useful positive is missed.

**Why can a model perform better on validation than production?** Splits can leak, sampling differs, labels or features shift, or serving data differs.

**When would you use a rule instead of ML?** When the rule is known, stable, high-risk, and cheaper to validate and maintain.

**How do you manage an ambiguous problem?** Define decision, user, objective, constraints, baseline, and success criteria before modeling.

**What is the difference between a parameter and hyperparameter?** Parameters are learned; hyperparameters configure learning or architecture.

**What is the difference between precision and recall?** Precision is correctness among predictions; recall is coverage of actual positives.

**What is calibration vs discrimination?** Discrimination separates positives and negatives; calibration makes probabilities represent frequencies.

**What is a model registry?** Versioned, governed storage for model lifecycle and lineage.

**What is a feature store?** A shared, governed system for reusable point-in-time features and offline/online consistency.

**What is a shadow deployment?** Running a candidate without impacting user decisions.

**What is a canary deployment?** Limited rollout followed by controlled expansion.

**What is an SLO?** A target for a service level, such as P95 latency or availability.

**What is an SLI?** The measured indicator used to evaluate the SLO.

**What is a circuit breaker?** A dependency failure control that prevents overload and enables fallback.

**What is zero-shot RAG?** Retrieval-grounded generation without task-specific examples.

**What is LLM grounding?** Connecting claims to retrieved or supplied evidence.

**What is prompt injection?** Untrusted content causing an unintended instruction or action.

**Why is RAG not a database?** It is a retrieval and generation mechanism; systems of record remain authoritative.