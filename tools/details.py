"""Plain-language summaries for the paper pages, written from the papers themselves.

Each entry: problem (text), method (list), results (text), table (header row first, or None), note (text).
"""

DETAILS = {
    "japc": {
        "problem": "Few-shot segmentation usually assumes each image has one correct outline. In clinical data, several experts often outline the same structure differently, and those differences are systematic. This paper introduces few-shot multi-rater segmentation: from support images annotated by R raters, predict R outlines for each new image, one in each rater's style.",
        "method": [
            "A consensus prototype is built from the averaged mask, and each rater's deviation from it is measured in prototype space.",
            "A joint attention module (JAPC) calibrates every rater's prototypes using the deviations of all raters. A calibration loss keeps them close to the originals.",
            "Pseudo labels are perturbed into several rater-like styles, so the model can learn boundary variation during training.",
            "Training has two stages: the base prototype model first, then calibration and pseudo-styles.",
        ],
        "results": "The method was added to two few-shot baselines and tested on abdominal CT (CURVAS, three raters) and brain MRI (QUBIQ brain growth, seven raters). It adds 0.2–0.3% more parameters and under 5% extra computation.",
        "table": [
            ["Mean Dice (%)", "Baseline", "With JAPC"],
            ["SSL-ALPNet, abdominal CT, standard setting", "61.48", "62.79"],
            ["DSPNet, abdominal CT, standard setting", "61.52", "62.25"],
            ["SSL-ALPNet, abdominal CT, unseen classes", "56.58", "58.69"],
            ["DSPNet, abdominal CT, unseen classes", "58.11", "59.62"],
            ["SSL-ALPNet, brain MRI", "61.37", "65.78"],
            ["DSPNet, brain MRI", "54.02", "66.62"],
        ],
        "note": "Gains on abdominal CT are modest but statistically significant. Pancreas can still lag behind supervoxel-based methods. The brain MRI evaluation uses 5 scans.",
    },
    "prompt-adaptation": {
        "problem": "Open-vocabulary detectors find whatever a text prompt describes, but their precision depends heavily on the wording, and the best prompt is often counter-intuitive and differs between datasets.",
        "method": [
            "A single lightweight transformer decoder layer enriches the prompt's text features by attending to the image features.",
            "Its weights are factorized into low-rank matrices to keep it small.",
            "Only this module is trained, on a few images with box annotations. The detector (GroundingDINO) stays frozen.",
        ],
        "results": "Adaptation was tested on five detection datasets with three different starting prompts each. At rank 8, the enhancer outperforms LoRA on average while adding about 34 times fewer parameters. Used to prompt SAM 2 for unseen object instance segmentation, it was trained on 50 images, compared with 5,345 for UOIS-SAM.",
        "table": [
            ["F-measure (%)", "UOIS-SAM", "Ours"],
            ["OCID, overlap", "79.9", "77.2"],
            ["OCID, boundary", "72.5", "73.7"],
            ["HouseCat6D, overlap", "70.0", "82.7"],
            ["HouseCat6D, boundary", "66.2", "78.9"],
        ],
        "note": "Zekun Zhang and Truong Q. Vu contributed equally.",
    },
    "scene-adaptive-detection": {
        "problem": "One detector often serves video from many cameras. Training a separate copy for each scene improves accuracy but multiplies memory use and prevents a shared inference engine.",
        "method": [
            "Only the first and last layers, the most scene-specific ones, become a sparse mixture of experts.",
            "Each camera is routed to one expert. Similar scenes are grouped by clustering image features.",
            "The model adapts without manual labels, learning from the base model's detections on upscaled frames.",
            "A two-stage schedule, shared warm-up before branching, limits overfitting.",
        ],
        "results": "On Scenes100 with a Faster R-CNN R-101 base, the method with 10 branches raises precision well above the baselines at about the same latency, in one 259 MB model instead of 100 separate copies.",
        "table": [
            ["Method", "AP", "Relative latency"],
            ["Base model, no adaptation", "41.96", "1.00"],
            ["Best compared baseline (MFM)", "45.74", "1.75"],
            ["Ours, 10 branches", "50.27", "1.01"],
            ["Ours, 100 branches", "50.39", "1.00"],
        ],
        "note": "The framework was also tested with YOLOv8s, DINO-5scale and a ResNet-18 Faster R-CNN.",
    },
    "steam": {
        "problem": "Some monitored targets need more independent paths to the base station than others, and links near sensitive targets must be short enough to resist eavesdropping. The paper formalizes this as Q-Secure Connectivity and asks for the fewest relay nodes that satisfy it.",
        "method": [
            "A minimum spanning tree is built over the targets, avoiding clustering and repeated maximum-flow computations.",
            "Sensors of neighbouring targets are paired with the Hungarian algorithm, using a locked set to keep paths node-disjoint.",
            "Relay nodes are placed along each link, closer together inside secure regions.",
        ],
        "results": "Compared with the previous state of the art (CMFA), the paper reports 3 times fewer relay nodes, 15 times less computation time, 30% lower energy use, 20% lower outage probability, 40% lower latency and 50% higher throughput. The table shows energy per period on 3D terrain datasets.",
        "table": [
            ["Energy (J)", "CMFA", "STEAM"],
            ["Bac Giang", "636.51", "404.99"],
            ["Ha Noi", "647.62", "418.08"],
            ["Lam Dong", "585.57", "396.84"],
            ["Son La", "582.16", "383.28"],
            ["Thai Binh", "609.41", "417.54"],
        ],
        "note": "The model assumes static, identical nodes without energy limits, no obstacles, and idealized distance-based links and security.",
    },
    "sparta-gemstone": {
        "problem": "In 3D terrain, each target may need a different number of sensors watching it (Q-Coverage) and of separate paths to the base station (Q-Connectivity), using as few nodes as possible.",
        "method": [
            "Phase one, SPARTA, finds where sensing spheres overlap, places sensors there and removes targets once satisfied. Two faster variants are SPARTA-CC and SPARTA-CP.",
            "Phase two, GEMSTONE, uses minimum spanning trees to place the relay nodes.",
        ],
        "results": "On the combined two-phase evaluation, SPARTA-CC with GEMSTONE needs 13% fewer nodes than GLA-CMFA and runs about 2,370 times faster.",
        "table": [
            ["Method", "Total nodes", "Total runtime (s)"],
            ["GLA-CMFA", "3,649", "507.48"],
            ["SPARTA-CC + GEMSTONE", "3,170", "0.21"],
            ["SPARTA-CP + GEMSTONE", "3,200", "0.26"],
        ],
        "note": "Future work includes mobile sensors, energy consumption and obstacles.",
    },
    "hsa": {
        "problem": "Place sensors with different sensing ranges to cover as much of an area as possible while using as few as possible, with a probabilistic model of how sensing weakens with distance.",
        "method": [
            "The solution is built on Harmony Search, a metaheuristic.",
            "Four enhancements: heuristic initialization, random combination of sensor types, a weighted fitness function, and alternative fitness components.",
            "The method is extended to 3D areas and evaluated on a realistic 3D dataset.",
        ],
        "results": "The abstract reports 10.20% better coverage and 27.65% cost saving over the best baseline in the large-scale evaluation. The table compares mean results in the larger 2D area.",
        "table": [
            ["Larger 2D area", "HEWSN-HSA", "Ours"],
            ["Mean coverage", "56.50%", "66.70%"],
            ["Energy per period (mJ)", "1131", "740"],
            ["Average running time (min)", "25", "33"],
        ],
        "note": "The better coverage and energy use come with longer running time in this area.",
    },
    "gla-cmfa": {
        "problem": "Targets have different priorities: each needs q sensors covering it and q node-disjoint paths to the base station. The goal is to meet both constraints with as few nodes as possible.",
        "method": [
            "Phase one, GLA, greedily picks the regions where one sensor covers the most targets, then uses linear programming to decide how many sensors go in each.",
            "Phase two, CMFA, clusters the targets and uses maximum flow to build the disjoint paths and place relay nodes.",
        ],
        "results": "Choosing candidate regions greedily keeps the linear program small and close to the full version. In the connectivity experiment that varies the number of targets, CMFA needs far fewer relay nodes than both baselines, at the cost of more computation time.",
        "table": [
            ["Relay nodes, smallest to largest instance", "From", "To"],
            ["FCSA", "7,285", "24,977"],
            ["CCMFA", "5,235", "9,709"],
            ["CMFA (ours)", "1,446", "2,593"],
        ],
        "note": "These are averages over 20 network instances per dataset.",
    },
}
