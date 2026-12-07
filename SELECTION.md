# Paper selection: Tian Li, University of Chicago

Express scouting: 2 candidates, both federated learning papers from her homepage list (https://litian96.github.io/, checked 2026-12-05). The first passed the gate, so no further papers were surveyed. The tilted ERM (TERM) paper was excluded by instruction before scouting.

## Candidate 1: Fair Resource Allocation in Federated Learning (q-FFL)

- Venue and year: ICLR 2020 (conference paper); arXiv:1905.10497v2, 14 Feb 2020.
- Authors, from the PDF title block: Tian Li (CMU, first author), Maziar Sanjabi (Facebook AI), Ahmad Beirami (Facebook AI), Virginia Smith (CMU). Tian Li is first author; she was at CMU then and is now at UChicago per the department page.
- Open access: https://arxiv.org/abs/1905.10497 and https://openreview.net/forum?id=ByexElSYDr
- Code: https://github.com/litian96/fair_flearn at commit f09797113147b5ae66eb0348e93f575d5d63baed. LICENSE file read: MIT License, "Copyright (c) 2019 Tian Li".
- Data: the Synthetic dataset is produced by the repository's own generator, `data/synthetic/generate_synthetic.py` (MIT, same repository), so no third-party data license applies. Vehicle (Duarte and Hu 2004) is distributed through a Google Drive link in the repository with no license stated; it is a secondary option only.
- Feasibility gate:
  - Authorship: pass (first author, verified on the PDF).
  - Access: pass (arXiv PDF downloaded, 27 pages).
  - Artifact: partial. The released code needs `tensorflow-gpu==1.10` (requirements.txt). PyPI lists TensorFlow 1.10.1 wheels only for x86_64 Linux and x86_64 macOS on Python 2.7 to 3.6; this laptop is arm64. The reproduced path is small (multinomial logistic regression, the q-FedAvg aggregation in `flearn/trainers/qffedavg.py`, 70 lines), so the plan is a NumPy reimplementation installed with pip. That is a separately implemented local validation, not a run of the original code.
  - Data: pass (generated locally from a public MIT script).
  - Compute fit: pass with scaling. Synthetic has 100 devices and 12,697 samples, 60 features, 10 classes; the paper uses 20,000 rounds with 10 devices per round, batch size 10, 1 local epoch, learning rate 0.1. A rough estimate, not measured, is 2 to 3 CPU minutes per 20,000-round run in NumPy, so 2 objectives (q = 0 and q = 1) across 5 partitions is about 20 to 30 minutes. To keep one run plus its clean rerun under 30 minutes, the design stage should fix fewer rounds or fewer partitions and check that the gap still shows.
  - Scale: Table 1 reports a large gap at full scale (worst 10% test accuracy 18.8 vs 31.1, variance 724 vs 472); whether it survives fewer rounds is unrun.
- Substance scores: scientific value 24/30, centrality 23/25 (her own first-author fairness objective, listed on her homepage), headroom 14/20, scale invariance 11/15, application and fit 8/10. Total 80/100.

## Candidate 2: Ditto: Fair and Robust Federated Learning Through Personalization

- Venue and year: ICML 2021 (arXiv comment "Accepted by ICML 2021"); arXiv:2012.04221, first posted 2020-12-08.
- Authors, from the arXiv abstract page metadata: Tian Li (first author), Shengyuan Hu, Ahmad Beirami, Virginia Smith. Affiliations not checked on the PDF, because the first candidate passed.
- Open access: https://arxiv.org/abs/2012.04221
- Code: https://github.com/litian96/ditto. LICENSE file read: MIT License, "Copyright (c) 2021 Tian Li". Requirements also pin `tensorflow-gpu==1.10`, plus cvxopt.
- Data and remaining gate items: not evaluated, because candidate 1 passed first.
- Substance scores: not scored.

## Chosen paper

Chosen paper: Fair Resource Allocation in Federated Learning (q-FFL), Li, Sanjabi, Beirami and Smith, ICLR 2020.

Why it won: it is the first candidate and it passed the gate. Its main experiment (Table 1 and Figure 2, Synthetic row, q = 0 against q = 1) is a federated simulation on a convex model with locally generated public data, which fits a CPU. The cost is that the released TensorFlow 1.10 code cannot be installed on this arm64 laptop, so the q-FedAvg update must be reimplemented and checked against the paper's numbers rather than run as released.
