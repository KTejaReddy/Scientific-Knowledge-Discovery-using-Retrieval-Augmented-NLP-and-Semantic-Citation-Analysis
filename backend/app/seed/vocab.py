"""Domain vocabulary used by the corpus generator AND the live knowledge-graph
and gap-analysis engines. Keeping it here means the seed data and the runtime
analytics always agree on what counts as a method, dataset or concept.
"""
import itertools

# --------------------------------------------------------------------------- #
# Methods / datasets / concepts (lowercase, matched against paper text)
# --------------------------------------------------------------------------- #
METHODS = [
    "transformer", "bert", "lstm", "cnn", "attention", "gan", "diffusion model",
    "reinforcement learning", "transfer learning", "few-shot learning",
    "contrastive learning", "knowledge distillation", "graph neural network",
    "clustering", "topic modeling", "machine translation", "question answering",
    "named entity recognition", "text summarization", "word2vec", "glove",
    "gpt", "variational autoencoder", "random forest", "support vector machine",
    "k-means", "gradient boosting", "federated learning", "self-supervised learning",
    "prompt engineering", "retrieval-augmented generation", "llm",
    "convolutional", "recurrent", "autoencoder", "ensemble",
]

DATASETS = [
    "imagenet", "squad", "glue", "superglue", "coco", "mnist", "cifar-10",
    "cifar-100", "wikitext", "bookcorpus", "common crawl", "pubmed",
    "mimic-iii", "wmt", "amazon reviews", "movielens", "yelp",
    "stackoverflow", "cityscapes", "kitti", "librispeech", "snli",
    "arxiv", "tacred", "semeval",
]

CONCEPTS = [
    "neural network", "deep learning", "natural language processing",
    "computer vision", "knowledge graph", "word embedding", "language model",
    "transfer learning", "adversarial example", "fairness", "interpretability",
    "model compression", "attention mechanism", "sequence modeling",
    "representation learning", "data augmentation", "benchmark", "evaluation",
    "multi-modal", "causality", "generalization", "out-of-distribution",
]

# --------------------------------------------------------------------------- #
# Topic taxonomy: area -> (weight, [(topic, [keywords]), ...])
# --------------------------------------------------------------------------- #
AREAS = [
    ("Natural Language Processing", 0.16, [
        ("Machine Translation", ["machine translation", "neural machine translation", "seq2seq", "bilingual", "low-resource", "parallel corpora", "multilingual", "bleu"]),
        ("Text Summarization", ["text summarization", "extractive", "abstractive", "rouge", "long documents", "pointer-generator", "discourse", "headline generation"]),
        ("Question Answering", ["question answering", "reading comprehension", "squad", "open-domain", "span extraction", "multi-hop reasoning", "retrieval-augmented generation", "knowledge base"]),
        ("Named Entity Recognition", ["named entity recognition", "sequence labeling", "bio tagging", "entity linking", "nested entities", "biomedical ner", "gazetteer", "span-based"]),
        ("Sentiment Analysis", ["sentiment analysis", "opinion mining", "aspect-based", "emotion detection", "polarity", "stance detection", "irony", "lexicon"]),
        ("Language Modeling", ["language model", "pretraining", "perplexity", "contextual embeddings", "next token prediction", "scaling", "in-context learning", "few-shot prompting"]),
        ("Text Classification", ["text classification", "topic classification", "multi-label", "hierarchical", "active learning", "imbalanced", "zero-shot", "short text"]),
    ]),
    ("Computer Vision", 0.12, [
        ("Image Classification", ["image classification", "object recognition", "imagenet", "fine-grained", "data augmentation", "robustness", "calibration", "zero-shot"]),
        ("Object Detection", ["object detection", "bounding box", "region proposal", "yolo", "instance segmentation", "anchors", "transformer detection", "coco"]),
        ("Image Segmentation", ["semantic segmentation", "instance segmentation", "panoptic", "u-net", "cityscapes", "medical imaging", "edge detection", "boundary"]),
        ("Generative Models", ["generative model", "gan", "diffusion model", "image synthesis", "style transfer", "text-to-image", "inpainting", "super-resolution"]),
        ("Vision-Language", ["vision-language", "image captioning", "visual question answering", "multimodal", "clip", "grounding", "vision transformer", "cross-modal"]),
        ("3D Vision", ["3d reconstruction", "point cloud", "neural radiance field", "depth estimation", "slam", "mesh", "structure from motion", "stereo"]),
    ]),
    ("Machine Learning", 0.10, [
        ("Supervised Learning", ["supervised learning", "classification", "regression", "gradient boosting", "random forest", "decision trees", "kernel methods", "calibration"]),
        ("Unsupervised Learning", ["unsupervised learning", "clustering", "k-means", "gaussian mixture", "dimensionality reduction", "manifold learning", "anomaly detection", "density estimation"]),
        ("Federated Learning", ["federated learning", "privacy", "distributed training", "client heterogeneity", "secure aggregation", "differential privacy", "communication efficiency", "personalization"]),
        ("Meta Learning", ["meta-learning", "learning to learn", "few-shot", "task adaptation", "maml", "hyperparameter", "neural architecture search", "continual learning"]),
        ("AutoML", ["automl", "neural architecture search", "hyperparameter optimization", "bayesian optimization", "search space", "performance prediction", "early stopping", "surrogate model"]),
        ("Causal Inference", ["causal inference", "counterfactual", "treatment effect", "confounding", "instrumental variables", "causal discovery", "do-calculus", "selection bias"]),
    ]),
    ("Deep Learning", 0.08, [
        ("Transformers", ["transformer", "attention", "self-attention", "positional encoding", "multi-head", "scaling", "efficiency", "long context"]),
        ("Model Compression", ["model compression", "pruning", "quantization", "knowledge distillation", "sparsity", "low-rank", "teacher-student", "inference speed"]),
        ("Optimization", ["optimization", "gradient descent", "adam", "learning rate", "convergence", "generalization", "sharpness", "loss landscape"]),
        ("Regularization", ["regularization", "dropout", "batch normalization", "weight decay", "label smoothing", "data augmentation", "mixup", "early stopping"]),
        ("Representation Learning", ["representation learning", "embedding", "self-supervised", "contrastive learning", "pretext task", "feature learning", "invariance", "disentanglement"]),
    ]),
    ("Reinforcement Learning", 0.05, [
        ("Deep RL", ["deep reinforcement learning", "q-learning", "policy gradient", "actor-critic", "reward", "exploration", "sample efficiency", "value function"]),
        ("Offline RL", ["offline reinforcement learning", "conservative", "behavior cloning", "dataset", "distribution shift", "imitation learning", "constraint", "policy constraint"]),
        ("Multi-Agent RL", ["multi-agent", "cooperation", "competition", "communication", "centralized training", "decentralized execution", "game theory", "negotiation"]),
        ("RLHF", ["rlhf", "human feedback", "reward model", "alignment", "preference", "proximal policy optimization", "safety", "instruction following"]),
    ]),
    ("Speech & Audio", 0.03, [
        ("Speech Recognition", ["speech recognition", "automatic speech recognition", "acoustic model", "language model", "end-to-end", "noisy speech", "librispeech", "transducer"]),
        ("Speech Synthesis", ["text-to-speech", "vocoder", "prosody", "voice cloning", "speaker", "neural vocoder", "emotional speech", "dubbing"]),
        ("Audio Understanding", ["audio classification", "sound event detection", "music information retrieval", "speaker verification", "source separation", "mel-spectrogram", "audio tagging", "emotion recognition"]),
    ]),
    ("Recommender Systems", 0.03, [
        ("Collaborative Filtering", ["collaborative filtering", "matrix factorization", "user-item", "implicit feedback", "cold start", "neighborhood", "item embedding", "movielens"]),
        ("Session-based Recs", ["session-based", "sequential recommendation", "next-item", "transformer recommendation", "short-term", "contextual", "click-through", "reranking"]),
        ("Fairness in Recs", ["fairness", "bias", "diversity", "serendipity", "popularity bias", "debiasing", "exposure", "filter bubble"]),
    ]),
    ("Information Retrieval", 0.04, [
        ("Neural IR", ["neural retrieval", "dense retrieval", "dual encoder", "colbert", "cross-encoder", "semantic search", "vector database", "hashing"]),
        ("Reranking", ["reranking", "listwise", "pointwise", "pairwise", "learning to rank", "lambda rank", "nDCG", "click model"]),
        ("Question Retrieval", ["question retrieval", "community qa", "duplicate detection", "query expansion", "pseudo-relevance", "entity linking", "lexical", "semantic"]),
    ]),
    ("Knowledge Graphs", 0.04, [
        ("Knowledge Graph Embeddings", ["knowledge graph embedding", "transE", "link prediction", "triple", "negative sampling", "complex", "rotatE", "relation"]),
        ("Graph Completion", ["graph completion", "entity resolution", "ontology", "reasoning", "rule mining", "inductive", "few-shot link prediction", "inference"]),
        ("Ontology Learning", ["ontology", "concept hierarchy", "taxonomy", "relation extraction", "text mining", "terminology", "axiom", "formalization"]),
    ]),
    ("Medical AI", 0.05, [
        ("Medical NLP", ["medical nlp", "clinical notes", "electronic health records", "mimic-iii", "icd coding", "medical entity", "drug interaction", "discharge summary"]),
        ("Medical Imaging", ["medical imaging", "radiology", "x-ray", "mri", "ct scan", "tumor detection", "pathology", "segmentation"]),
        ("Drug Discovery", ["drug discovery", "molecular", "compound", "virtual screening", "protein", "binding affinity", "admet", "docking"]),
    ]),
    ("Bioinformatics", 0.04, [
        ("Genomics", ["genomics", "dna", "variant calling", "genome assembly", "single cell", "expression", "regulatory", "chromatin"]),
        ("Proteomics", ["protein structure", "folding", "amino acid", "protein language model", "function prediction", "interface", "post-translational", "evolutionary"]),
        ("Computational Biology", ["systems biology", "pathway", "network biology", "gene interaction", "drug response", "biomarker", "disease model", "multi-omics"]),
    ]),
    ("Human-Computer Interaction", 0.03, [
        ("HCI & AI", ["human-computer interaction", "usability", "user study", "interface", "interactive systems", "mixed-initiative", "design space", "user experience"]),
        ("Explainable AI", ["explainability", "interpretability", "feature attribution", "shap", "lime", "saliency", "counterfactual explanation", "trust"]),
        ("Accessibility", ["accessibility", "assistive", "screen reader", "inclusive design", "hearing", "vision impairment", "motor", "universal design"]),
    ]),
    ("Security & Privacy", 0.04, [
        ("Adversarial ML", ["adversarial attack", "adversarial example", "robustness", "poisoning", "defense", "certified", "perturbation", "evasion"]),
        ("Privacy", ["privacy", "differential privacy", "anonymization", "re-identification", "encryption", "secure computation", "data sharing", "membership inference"]),
        ("Malware Analysis", ["malware", "intrusion detection", "network traffic", "phishing", "anomaly detection", "sandbox", "signature", "zero-day"]),
    ]),
    ("Systems & Networking", 0.03, [
        ("ML Systems", ["ml systems", "inference serving", "model deployment", "gpu", "throughput", "latency", "scheduling", "resource allocation"]),
        ("Edge Computing", ["edge computing", "on-device", "mobile", "latency", "bandwidth", "federated", "compression", "iot"]),
        ("Datacenter Networks", ["datacenter", "load balancing", "congestion", "rdma", "packet scheduling", "topology", "flow control", "reliability"]),
    ]),
    ("Databases & Data Mining", 0.04, [
        ("Data Mining", ["data mining", "pattern mining", "association rules", "anomaly", "outlier", "sequence mining", "graph mining", "temporal"]),
        ("Vector Databases", ["vector database", "approximate nearest neighbor", "indexing", "hns", "product quantization", "similarity search", "ann", "memory efficiency"]),
        ("Data Management", ["data cleaning", "entity matching", "data integration", "schema", "data quality", "deduplication", "data lake", "metadata"]),
    ]),
    ("Robotics", 0.03, [
        ("Robot Learning", ["robot learning", "manipulation", "grasping", "imitation", "sim-to-real", "policy", "dexterous", "control"]),
        ("Navigation", ["navigation", "mapping", "localization", "slam", "path planning", "obstacle", "exploration", "visual odometry"]),
        ("Human-Robot Interaction", ["human-robot", "collaboration", "teleoperation", "shared autonomy", "intent", "proxemics", "natural language commands", "safety"]),
    ]),
    ("Quantum Computing", 0.02, [
        ("Quantum Algorithms", ["quantum algorithm", "quantum circuit", "qubit", "quantum advantage", "gate", "complexity", "quantum error", "decoherence"]),
        ("Quantum ML", ["quantum machine learning", "variational circuit", "quantum embedding", "hybrid quantum-classical", "parameterized", "quantum neural network", "encoding", "noise"]),
    ]),
    ("Materials Science", 0.02, [
        ("Materials Informatics", ["materials informatics", "property prediction", "crystal", "band gap", "density functional", "molecular dynamics", "composition", "descriptor"]),
        ("Chemical ML", ["molecular generation", "property optimization", "retrosynthesis", "reaction prediction", "graph representation", "thermodynamic", "solubility", "catalyst"]),
    ]),
    ("Climate & Environment", 0.02, [
        ("Climate Modeling", ["climate model", "temperature", "precipitation", "downscaling", "emission", "carbon", "extreme event", "sea level"]),
        ("Environmental Sensing", ["remote sensing", "satellite", "land cover", "deforestation", "air quality", "wildfire", "crop", "hyperspectral"]),
    ]),
    ("Education Technology", 0.02, [
        ("Learning Analytics", ["learning analytics", "student modeling", "knowledge tracing", "adaptive learning", "dropout prediction", "engagement", "gaze", "assessment"]),
        ("Intelligent Tutoring", ["intelligent tutoring", "feedback", "scaffolding", "dialogue", "hint", "personalization", "self-regulated", "mastery"]),
    ]),
    ("Finance & Economics", 0.02, [
        ("Fintech ML", ["credit scoring", "fraud detection", "stock prediction", "portfolio", "risk", "trading", "time series", "quantitative"]),
        ("Economic Modeling", ["economic forecasting", "agent-based", "nowcasting", "monetary", "macroeconomic", "structural", "policy", "simulation"]),
    ]),
    ("Graphs & GNNs", 0.04, [
        ("Graph Neural Networks", ["graph neural network", "message passing", "graph attention", "node classification", "link prediction", "graph transformer", "oversmoothing", "heterogeneous"]),
        ("Graph Representation", ["graph embedding", "node2vec", "random walk", "graph kernels", "subgraph", "graph isomorphism", "spectral", "topology"]),
    ]),
]

TOPICS_FLAT = [(t, kw) for _a, _w, tl in AREAS for (t, kw) in tl]


# --------------------------------------------------------------------------- #
# Titles / abstracts
# --------------------------------------------------------------------------- #
TITLE_PATTERNS = [
    "{kw} via {approach}",
    "{approach} for {kw}",
    "A Unified Framework for {kw}",
    "Improving {kw} with {approach}",
    "On the Limits of {kw}",
    "Towards Robust {kw}",
    "Scaling {kw} to {target}",
    "{approach} in {kw}: {claim}",
    "Benchmarking {kw} across {target}",
    "Self-Supervised {kw} with {approach}",
    "Knowledge-Enhanced {kw}",
    "{kw} Revisited: {claim}",
    "An Empirical Study of {kw}",
    "Efficient {kw} for {target}",
    "Beyond Baselines: {kw}",
    "Contrastive {kw} Learning",
    "{claim}: A Case for {kw}",
    "Multi-Task {kw} in {target}",
]

APPROACHES = [
    "Attention-Based Models", "Neural Architectures", "Transformer Encoders",
    "Contrastive Pre-training", "Graph-Augmented Methods", "Mixture-of-Experts",
    "Self-Supervised Learning", "Diffusion-Based Generation", "Hierarchical Attention",
    "Knowledge Distillation", "Federated Frameworks", "Curriculum Learning",
    "Adversarial Training", "Sparse Representations", "Prompt-Based Fine-Tuning",
]

CLAIMS = [
    "Lessons and Insights", "A Comprehensive Analysis", "New Benchmarks",
    "Practical Guidelines", "Beyond State of the Art", "Open Challenges",
    "Scaling Laws", "A Reproducibility Study", "Trade-offs and Opportunities",
]

TARGETS = ["Real-World Deployment", "Resource-Constrained Devices", "Low-Resource Settings",
           "Large-Scale Corpora", "Clinical Practice", "Edge Environments", "Production Systems"]

CHALLENGES = ["label scarcity", "distribution shift", "high annotation cost", "domain gap",
              "imbalanced data", "limited compute", "noisy labels", "evaluation bias"]

BENEFITS = ["improves generalization", "reduces parameter overhead", "accelerates convergence",
            "handles long-range dependencies", "captures fine-grained structure",
            "enables zero-shot transfer", "stabilizes training", "scales to large corpora"]

IMPLICATIONS = ["the importance of representation quality", "the central role of evaluation design",
                "the promise of data-efficient training", "the limits of single-task supervision",
                "the value of multi-modal signals", "the need for robust benchmarks"]

FUTURES = ["cross-lingual transfer", "continual learning", "interpretable models",
           "resource-efficient inference", "human-in-the-loop systems", "privacy-preserving training"]

METRICS = ["F1", "accuracy", "BLEU", "ROUGE-L", "AUC", "EM", "perplexity", "MAP", "nDCG", "precision@k"]

# --------------------------------------------------------------------------- #
# Extra topics appended at import time so the taxonomy reaches 100 topics.
# --------------------------------------------------------------------------- #
_EXTRA_TOPICS = {
    "Natural Language Processing": [
        ("Semantic Parsing", ["semantic parsing", "logical form", "meaning representation", "compositional", "parser", "sql generation", "grammar", "denotation"]),
        ("Dialogue Systems", ["dialogue system", "conversational ai", "task-oriented", "response generation", "dialog state", "policy", "grounded dialogue", "empathy"]),
        ("Text Simplification", ["text simplification", "readability", "lexical simplification", "sentence splitting", "controlled generation", "accessibility", "grade level", "paraphrase"]),
    ],
    "Computer Vision": [
        ("Face Analysis", ["face recognition", "face detection", "landmark", "expression", "age estimation", "face synthesis", "deepfake", "identity"]),
        ("Video Understanding", ["video understanding", "action recognition", "temporal modeling", "video captioning", "slowfast", "spatio-temporal", "frame", "video retrieval"]),
    ],
    "Machine Learning": [
        ("Active Learning", ["active learning", "query strategy", "uncertainty sampling", "human annotation", "budget", "streaming", "label efficiency", "acquisition"]),
        ("Semi-Supervised Learning", ["semi-supervised", "pseudo-labeling", "consistency regularization", "unlabeled data", "mixmatch", "confidence", "noisy labels", "entropy minimization"]),
    ],
    "Deep Learning": [
        ("Foundational Models", ["foundation model", "pre-trained", "scale", "emergent ability", "instruction tuning", "alignment", "capability", "generalization"]),
        ("Multimodal Learning", ["multimodal", "audio-visual", "vision-language", "fusion", "cross-modal alignment", "modality", "contrastive", "grounding"]),
    ],
    "Reinforcement Learning": [
        ("Model-Based RL", ["model-based", "world model", "planning", "dynamics", "sample efficiency", "imagination", "latent space", "model rollout"]),
    ],
    "Speech & Audio": [
        ("Speech Translation", ["speech translation", "speech-to-text", "cascade", "end-to-end", "code-switching", "low-resource", "simultaneous", "interpretation"]),
    ],
    "Recommender Systems": [
        ("Knowledge-Aware Recommenders", ["knowledge-aware", "side information", "knowledge graph", "cross-domain", "explainable", "feature interaction", "multi-behavior", "contextual bandit"]),
    ],
    "Information Retrieval": [
        ("Conversational Search", ["conversational search", "clarification", "multi-turn", "query rewriting", "response generation", "mixed initiative", "dialogue context", "evaluation"]),
    ],
    "Knowledge Graphs": [
        ("Temporal Knowledge Graphs", ["temporal knowledge graph", "time-aware", "timestamped", "evolution", "snapshot", "temporal reasoning", "decay", "dynamic graph"]),
    ],
    "Medical AI": [
        ("Clinical Decision Support", ["clinical decision support", "risk prediction", "triage", "diagnosis", "treatment recommendation", "alert", "mortality", "readmission"]),
    ],
    "Bioinformatics": [
        ("Single-Cell Analysis", ["single-cell", "scrna-seq", "cell type", "clustering", "trajectory", "batch correction", "gene program", "atlas"]),
    ],
    "Human-Computer Interaction": [
        ("Creative AI Tools", ["creative tool", "co-creation", "generative design", "sketching", "inspiration", "prompting", "workflow", "artist"]),
    ],
    "Security & Privacy": [
        ("Federated Security", ["federated security", "secure aggregation", "malicious client", "poisoning defense", "backdoor", "byzantine", "verification", "audit"]),
    ],
    "Systems & Networking": [
        ("ML Observability", ["ml observability", "model monitoring", "drift detection", "data quality", "serving", "feedback loop", "dashboard", "alerting"]),
    ],
    "Databases & Data Mining": [
        ("Data Lineage", ["data lineage", "provenance", "data traceability", "pipeline", "column mapping", "impact analysis", "lineage graph", "data governance"]),
    ],
    "Robotics": [
        ("Soft Robotics Learning", ["soft robotics", "compliant", "deformable", "tactile", "shape sensing", "bio-inspired", "gripper", "continuum"]),
    ],
    "Quantum Computing": [
        ("Quantum Simulation", ["quantum simulation", "hamiltonian", "variational eigensolver", "ground state", "dynamics", "fermionic", "lattice", "entanglement"]),
    ],
    "Materials Science": [
        ("Battery Informatics", ["battery informatics", "electrolyte", "cathode", "cycle life", "charge", "degradation", "ion conductivity", "intercalation"]),
    ],
    "Climate & Environment": [
        ("Climate Risk Prediction", ["climate risk", "flood", "drought", "heatwave", "vulnerability", "impact model", "hazard", "adaptation"]),
    ],
    "Education Technology": [
        ("Automatic Grading", ["automatic grading", "essay scoring", "short answer", "rubric", "feedback generation", "plagiarism", "peer review", "formative"]),
    ],
    "Finance & Economics": [
        ("Crypto Markets", ["cryptocurrency", "blockchain", "token", "on-chain", "decentralized finance", "price prediction", "market manipulation", "liquidity"]),
    ],
    "Graphs & GNNs": [
        ("Temporal Graph Learning", ["temporal graph", "dynamic graph", "evolving network", "snapshot", "continuous-time", "link prediction", "temporal walk", "streaming graph"]),
    ],
}

for _area, _w, _topic_list in AREAS:
    extra = _EXTRA_TOPICS.get(_area)
    if extra:
        _topic_list.extend(extra)

# Recompute the flat topic list so it includes the appended topics.
TOPICS_FLAT = [(t, kw) for _a, _w, tl in AREAS for (t, kw) in tl]
REAL_JOURNALS = [
    "Nature", "Science", "Nature Machine Intelligence", "Nature Communications",
    "Journal of Machine Learning Research", "Transactions on Machine Learning Research",
    "IEEE Transactions on Pattern Analysis and Machine Intelligence",
    "IEEE Transactions on Neural Networks and Learning Systems",
    "ACM Computing Surveys", "Communications of the ACM", "Artificial Intelligence",
    "Journal of Artificial Intelligence Research", "Machine Learning", "Neural Networks",
    "Pattern Recognition", "Computer Vision and Image Understanding",
    "IEEE Transactions on Image Processing", "ACM Transactions on Information Systems",
    "ACM Transactions on Knowledge Discovery from Data", "Information Processing & Management",
    "IEEE Transactions on Knowledge and Data Engineering", "Journal of Biomedical Informatics",
    "Bioinformatics", "Nucleic Acids Research", "The Lancet Digital Health",
    "npj Digital Medicine", "Science Robotics", "IEEE Robotics and Automation Letters",
    "International Journal of Computer Vision", "Cognitive Computation",
    "Knowledge-Based Systems", "Expert Systems with Applications", "Data Mining and Knowledge Discovery",
    "The VLDB Journal", "IEEE Transactions on Software Engineering", "ACM Transactions on Computer Systems",
    "IEEE Transactions on Dependable and Secure Computing", "Quantum", "PRX Quantum",
    "npj Computational Materials", "Environmental Modelling & Software",
]

AREA_PREFIX = {
    "Natural Language Processing": ["Computational Linguistics", "Transactions of the ACL"],
    "Computer Vision": ["IEEE Transactions on Multimedia"],
    "Machine Learning": ["Statistics and Computing"],
    "Medical AI": ["JAMIA", "IEEE Journal of Biomedical and Health Informatics"],
}

JOURNAL_PATTERNS = [
    "Journal of {area} Research", "{area} Letters", "International Journal of {area}",
    "{area} and Applications", "Advances in {area}", "ACM Transactions on {area}",
    "IEEE {area} Magazine", "Frontiers in {area}", "The {area} Review", "Foundations and Trends in {area}",
    "Journal of Applied {area}", "International Transactions on {area}",
]

CONFERENCES = [
    "NeurIPS", "ICML", "ICLR", "ACL", "EMNLP", "NAACL", "COLING", "AAAI", "IJCAI",
    "CVPR", "ICCV", "ECCV", "BMVC", "KDD", "SIGIR", "WWW", "WSDM", "CIKM", "ICDE",
    "VLDB", "SIGMOD", "ICSE", "FSE", "S&P", "CCS", "USENIX Security", "NDSS",
    "CHI", "UIST", "IROS", "ICRA", "CoRL", "MICCAI", "ISMB", "RECSYS", "ICASSP",
    "Interspeech", "NeurIPS Datasets and Benchmarks", "TMLR", "ACL Findings",
]

COUNTRIES = [
    ("United States", ["New York", "Boston", "San Francisco", "Seattle", "Austin", "Pittsburgh", "Cambridge", "Berkeley", "Ann Arbor", "Atlanta", "Chicago", "Los Angeles"]),
    ("United Kingdom", ["London", "Oxford", "Cambridge", "Edinburgh", "Manchester", "Glasgow", "Bristol", "Leeds"]),
    ("Germany", ["Berlin", "Munich", "Heidelberg", "Aachen", "Hamburg", "Dresden", "Bonn", "Stuttgart"]),
    ("France", ["Paris", "Grenoble", "Lyon", "Toulouse", "Nice", "Rennes"]),
    ("Canada", ["Toronto", "Montreal", "Vancouver", "Waterloo", "Ottawa", "Calgary", "Edmonton"]),
    ("India", ["Mumbai", "Delhi", "Bangalore", "Hyderabad", "Chennai", "Pune", "Kanpur", "Kharagpur"]),
    ("China", ["Beijing", "Shanghai", "Shenzhen", "Hangzhou", "Nanjing", "Wuhan", "Guangzhou", "Chengdu"]),
    ("Japan", ["Tokyo", "Kyoto", "Osaka", "Tsukuba", "Nagoya", "Sendai"]),
    ("South Korea", ["Seoul", "Daejeon", "Pohang", "Suwon"]),
    ("Singapore", ["Singapore"]),
    ("Australia", ["Sydney", "Melbourne", "Brisbane", "Canberra", "Perth", "Adelaide"]),
    ("Netherlands", ["Amsterdam", "Delft", "Eindhoven", "Leiden", "Utrecht", "Rotterdam"]),
    ("Switzerland", ["Zurich", "Lausanne", "Geneva", "Basel"]),
    ("Sweden", ["Stockholm", "Gothenburg", "Uppsala", "Lund"]),
    ("Israel", ["Tel Aviv", "Haifa", "Jerusalem", "Rehovot"]),
    ("Italy", ["Milan", "Rome", "Pisa", "Turin", "Bologna"]),
    ("Spain", ["Madrid", "Barcelona", "Valencia", "Granada"]),
    ("Brazil", ["São Paulo", "Rio de Janeiro", "Campinas", "Porto Alegre"]),
    ("Russia", ["Moscow", "Saint Petersburg", "Novosibirsk"]),
    ("Austria", ["Vienna", "Graz", "Linz"]),
    ("Finland", ["Helsinki", "Espoo", "Oulu"]),
    ("Denmark", ["Copenhagen", "Aarhus"]),
    ("Belgium", ["Brussels", "Leuven", "Ghent"]),
    ("Norway", ["Oslo", "Trondheim", "Bergen"]),
    ("Ireland", ["Dublin", "Cork", "Galway"]),
    ("Poland", ["Warsaw", "Krakow", "Wroclaw"]),
    ("Turkey", ["Istanbul", "Ankara"]),
    ("Mexico", ["Mexico City", "Monterrey", "Guadalajara"]),
    ("Saudi Arabia", ["Riyadh", "Thuwal", "Dhahran"]),
    ("United Arab Emirates", ["Abu Dhabi", "Dubai"]),
]

INSTITUTION_TYPES = [
    ("University", "University of {city}", 1.0),
    ("Institute of Technology", "{city} Institute of Technology", 0.5),
    ("Research Institute", "National {city} Research Institute", 0.4),
    ("Laboratory", "{city} Applied Research Laboratory", 0.3),
    ("Technical University", "Technical University of {city}", 0.3),
    ("Polytechnic", "{city} Polytechnic", 0.2),
]

FIRST_NAMES = [
    "Alice", "Bob", "Carol", "David", "Eve", "Frank", "Grace", "Henry", "Ivy", "Jack",
    "Karen", "Liam", "Mia", "Noah", "Olivia", "Peter", "Quinn", "Rachel", "Sam", "Tina",
    "Uma", "Victor", "Wendy", "Xavier", "Yara", "Zane", "Aisha", "Bilal", "Chloe", "Diego",
    "Elena", "Farid", "Gita", "Hassan", "Ingrid", "Jonas", "Kira", "Luis", "Mei", "Nadia",
    "Omar", "Priya", "Raj", "Sofia", "Tom", "Ursula", "Vikram", "Wei", "Xiu", "Yuki",
    "Amir", "Bianca", "Cheng", "Daria", "Emre", "Fatima", "Goran", "Hana", "Igor", "Jin",
]

LAST_NAMES = [
    "Anderson", "Brown", "Chen", "Davis", "Evans", "Fischer", "Garcia", "Huang", "Ivanov", "Johnson",
    "Kumar", "Li", "Martinez", "Novak", "O'Brien", "Patel", "Quinn", "Reyes", "Smith", "Tanaka",
    "Ueda", "Vargas", "Wang", "Xu", "Young", "Zhang", "Ahmed", "Bhatt", "Costa", "Dupont",
    "El-Sayed", "Fernandez", "Gonzalez", "Haddad", "Ibrahim", "Janssen", "Kim", "Larsson", "Muller",
    "Nakamura", "Olsen", "Petrov", "Rahman", "Santos", "Takahashi", "Uddin", "Vidal", "Weber", "Yamamoto", "Zhao",
]

ORCID_PREFIXES = ["0000-0001", "0000-0002", "0000-0003", "0000-0004", "0000-0005"]

# Pools used by abstract generation (kept global so both seed and knowledge
# graph mining can share them if needed).
MOTIVATION_POOL = [
    "Recent advances in {area} have driven rapid progress, yet {kw} remains challenging due to {challenge}.",
    "Despite strong progress on standard benchmarks, {kw} still faces substantial hurdles in {challenge}.",
    "{kw} is central to modern {area}; however, existing methods struggle with {challenge}.",
    "The growing importance of {kw} calls for approaches that handle {challenge} more effectively.",
]

METHOD_POOL = [
    "We propose {a}, a {method} approach for {kw} that {benefit}.",
    "This paper introduces {a}, which leverages {method} to address {kw}.",
    "We present {a}, combining {m1} with {m2} for {kw}.",
    "Our contribution is {a}, a novel framework for {kw} built around {method}.",
]

EVAL_POOL = [
    "We evaluate our approach on {d1} and {d2}, comparing against strong baselines.",
    "Experiments on {d1} and {d2} validate the effectiveness of the proposed method.",
    "Extensive experiments over {d1} and {d2} demonstrate consistent gains.",
]

RESULT_POOL = [
    "Our method improves {metric} by up to {x}% over prior state-of-the-art on {d1}.",
    "Results show that the proposed approach achieves superior {metric} while reducing {cost} by {x}%.",
    "We obtain a {metric} of {v} on {d1}, outperforming all compared baselines.",
    "Ablation studies confirm that each component contributes to the final {metric}.",
]

CONCLUSION_POOL = [
    "Our findings highlight {implication} and open promising directions for {future}.",
    "We hope this work encourages further research into {future} within {kw}.",
    "Taken together, these results underscore {implication} and motivate {future}.",
    "Limitations and future extensions toward {future} are discussed.",
]

CONTRIBUTION_POOL = [
    "We propose {a}, a new method for {kw}.",
    "We introduce a comprehensive benchmark for {kw} on {d1}.",
    "We release code and models to foster reproducible research on {kw}.",
    "Our analysis provides the first systematic comparison of {m1} and {m2} for {kw}.",
]


def build_journal_pool() -> list[str]:
    names = list(REAL_JOURNALS)
    for pattern, (area, _w, _tl) in itertools.product(JOURNAL_PATTERNS, AREAS):
        candidate = pattern.format(area=area)
        if candidate not in names:
            names.append(candidate)
    # de-dup + cap at 300
    seen, out = set(), []
    for n in names:
        key = n.lower()
        if key not in seen:
            seen.add(key)
            out.append(n)
    return out[:300]


def build_institution_pool() -> list[str]:
    names: list[str] = []
    seen: set[str] = set()
    for country, cities in COUNTRIES:
        for city in cities:
            for _type_name, pattern, _prob in INSTITUTION_TYPES:
                candidate = pattern.format(city=city)
                key = candidate.lower()
                if key not in seen:
                    seen.add(key)
                    names.append((candidate, country, city))
    return names[:500]
