# Learning Transferable Visual Models From Natural Language Supervision

**Paper ID:** arXiv:2103.00020
**Submitted:** February 26, 2021
**Authors:** Alec Radford, Jong Wook Kim, Chris Hallacy, Aditya Ramesh, Gabriel Goh, Sandhini Agarwal, Girish Sastry, Amanda Askell, Pamela Mishkin, Jack Clark, Gretchen Krueger, Ilya Sutskever

**Affiliation:** OpenAI

**Code & Models:** https://github.com/OpenAI/CLIP

---

## Abstract

State-of-the-art computer vision systems are trained to predict a fixed set of predetermined object categories. This restricted form of supervision limits their generality and usability since additional labeled data is needed to specify any other visual concept. Learning directly from raw text about images is a promising alternative which leverages a much broader source of supervision. We demonstrate that the simple pre-training task of predicting which caption goes with which image is an efficient and scalable way to learn SOTA image representations from scratch on a dataset of 400 million (image, text) pairs collected from the internet. After pre-training, natural language is used to reference learned visual concepts (or describe new ones) enabling zero-shot transfer of the model to downstream tasks. We study the performance of this approach by benchmarking on over 30 different existing computer vision datasets, spanning tasks such as OCR, action recognition in videos, geo-localization, and many types of fine-grained object classification. The model transfers non-trivially to most tasks and is often competitive with a fully supervised baseline without the need for any dataset specific training. For instance, we match the accuracy of the original ResNet-50 on ImageNet zero-shot without needing to use any of the 1.28 million training examples it was trained on.

---

## 1. Introduction and Motivating Work

### 1.1 The Promise of Learning from Natural Language

Pre-training methods which learn directly from raw text have revolutionized NLP over the last few years. Task-agnostic objectives such as autoregressive and masked language modeling have scaled across many orders of magnitude in compute, model capacity, and data, steadily improving capabilities. The development of "text-to-text" as a standardized input-output interface has enabled task-agnostic architectures to zero-shot transfer to downstream datasets removing the need for specialized output heads or dataset specific customization. Flagship systems like GPT-3 are now competitive across many tasks with bespoke models while requiring little to no dataset specific training data.

These results suggest that the aggregate supervision accessible in web-scale collections of text surpasses that of high-quality crowd-labeled NLP datasets. However, in other fields such as computer vision it is still standard practice to pre-train models on crowd-labeled datasets such as ImageNet. Could scalably learning from web text also offer a promising alternative for computer vision?

### 1.2 Prior Work

Weakly supervised learning from image captions has a long history. The Computer Vision community has explored web-scale image caption datasets since the mid-2000s. However, results were mixed for various reasons including the quality of the web-scraped data, model capacity, and training objectives. More recent work has demonstrated significant gains by scaling to modern deep learning architectures and datasets.

Inspired by the success of using natural language supervision for image representation learning, we revisit the approach but with a modern perspective and at unprecedented scale.

---

## 2. Approach

### 2.1 Natural Language Supervision

At the core of our approach is the idea of learning perception from supervision contained in natural language. We train CLIP (Contrastive Language-Image Pre-training) to predict which of 32,768 randomly sampled text snippets was actually paired with a given image in our dataset of 400 million (image, text) pairs collected from the internet.

### 2.2 Creating a Sufficiently Large Dataset

Existing work has mainly used three datasets: MS-COCO, Visual Genome, and YFCC100M. However, MS-COCO and Visual Genome are relatively small by modern standards (roughly 100,000 training examples each), while YFCC100M contains many images with captions that are only loosely related to the image content.

To address this, we constructed a new dataset of 400 million (image, text) pairs collected from a variety of publicly available sources on the Internet. We refer to this dataset as WebImageText (WIT). To ensure broad coverage, we search for (image, text) pairs as part of the construction process where the text includes one of a set of 500,000 queries. The resulting dataset has a similar total word count as the WebText dataset used to train GPT-2.

### 2.3 Selecting an Efficient Pre-Training Method

We initially explored using a predictive objective similar to VirTex, but found it was computationally inefficient. Instead, we leverage a contrastive objective inspired by recent success in self-supervised representation learning.

Given a batch of N (image, text) pairs, CLIP is trained to predict which of the N × N possible (image, text) pairings across a batch actually occurred. To do this, CLIP learns a multi-modal embedding space by jointly training an image encoder and text encoder to maximize the cosine similarity of the image and text embeddings of the N real pairs in the batch while minimizing the cosine similarity of the embeddings of the N^2 − N incorrect pairings.

We optimize a symmetric cross entropy loss over these similarity scores. We train from scratch without initializing the image encoder with ImageNet weights or the text encoder with pre-trained weights.

### 2.4 Choosing and Scaling a Model

We consider two different architectures for the image encoder. For the first, we use ResNet-50 as the base architecture due to its widespread adoption and proven performance. We make several modifications to the original version using the ResNet-D improvements and the antialiased rect-2 blur pooling. We also replace the global average pooling layer with an attention pooling mechanism.

For the second architecture, we use the Vision Transformer (ViT). We closely follow the original implementation with only minor modifications - we add an additional layer normalization to the combined patch and position embeddings before the transformer and use a slightly different initialization scheme.

The text encoder is a Transformer with modifications. We use a 63M-parameter 12-layer 512-wide model with 8 attention heads. The transformer operates on a lower-cased byte pair encoding (BPE) representation of the text with a 49,152 vocab size. The text sequence is bracketed with [SOS] and [EOS] tokens and the activations of the highest layer of the transformer at the [EOS] token are treated as the feature representation of the text.

---

## 3. Experiments

### 3.1 Zero-Shot Transfer

To perform zero-shot classification, we reuse the approach of leveraging natural language descriptions of a dataset's classes as queries. At test time, we compute the feature embedding of the image and the feature embedding of the set of possible texts created from the dataset's class names and templates. We then predict the class of the image as the one whose text embedding has the highest cosine similarity with the image embedding.

### 3.2 Representation Learning

We evaluate the task-learning capabilities of CLIP by measuring how well transferring just the visual representations of CLIP via linear probes performs compared to transfer of previous computer vision systems.

### 3.3 Robustness to Distribution Shift

A concerning behavior of computer vision systems trained on ImageNet is their poor out-of-distribution generalization. We measure the robustness of CLIP to distribution shift by evaluating it on several ImageNet robustness testbeds including ImageNet-V2, ImageNet-Sketch, ObjectNet, ImageNet-A, and ImageNet-R.

---

## 4. Results

### 4.1 Zero-Shot Transfer Results

On ImageNet, the best zero-shot CLIP model matches the accuracy of the original ResNet-50 despite using none of the 1.28M labeled examples it was trained on. We demonstrate strong zero-shot performance on a wide variety of datasets. CLIP matches or exceeds the performance of ResNet-50 on 16 of 27 datasets without needing task-specific training.

### 4.2 Representation Learning Results

We find that CLIP's features are significantly more broadly capable than those of ImageNet models. CLIP features show strong performance across a wide range of tasks, with particularly notable improvements on distribution shift robustness.

### 4.3 Data Overlap Analysis

Since our pre-training dataset is sourced from the web, there is potential overlap with our evaluation datasets. To address this concern, we perform thorough overlap analysis using duplicate detection strategies. Even after accounting for overlap, the conclusions about CLIP's capabilities remain unchanged.

---

## 5. Limitations

While CLIP has many exciting capabilities, it also has notable limitations:

1. **Zero-shot performance gaps**: On several specialized, complex, or abstract tasks CLIP's zero-shot performance is poor. On these datasets CLIP's zero-shot performance is near random chance.

2. **Poor generalization to out-of-distribution data**: Although CLIP is much more robust than standard ImageNet models, it is still far from the goal of "true" robustness.

3. **Data requirements**: CLIP requires significant computational resources and data to train. We estimate CLIP's training required roughly 360 total days of compute on a V100 GPU (or about 500 total days on a K80).

4. **Biases in data**: Because CLIP is trained on unfiltered data from the internet, it inherits many of the biases present in that data. We observe concerning patterns in how CLIP associates certain images with certain concepts.

---

## 6. Broader Impacts

### 6.1 Surveillance

The ability of CLIP and similar models to perform zero-shot classification makes them significantly more capable and flexible for surveillance purposes than existing specialized systems.

### 6.2 Bias

Our analysis reveals that CLIP exhibits several concerning biases. For instance, without any training, CLIP associates images of people with specific occupations more strongly with one gender over another, reflecting stereotypes and biases present in its training data.

### 6.3 Environmental Impact

Training CLIP required substantial computational resources. We estimate our largest models required roughly 592 MWh of energy for training, resulting in approximately 240 tons of CO2 emissions.

---

## 7. Related Work

We discuss relationships to prior work in several areas: learning from natural language, zero-shot transfer, representation learning, domain generalization, and vision models.

---

## 8. Conclusion

We have investigated whether it is possible to transfer the success of task-agnostic web-scale pre-training in NLP to another domain. We find that adopting this formula results in similar behaviors emerging in the field of computer vision and discuss the social implications our approach could have if adopted.

While promising, our results suggest there is still much work to be done to realize the full potential of learning from natural language supervision. Zero-shot CLIP only matches the performance of a simple baseline for a limited number of tasks and more research is needed to improve its capabilities. Nonetheless, we are excited about the potential of this approach and hope our work motivates further exploration of learning visual representations from natural language.

---

## Acknowledgments

We'd like to thank the millions of people involved in creating the data CLIP is trained on. We'd also like to thank our Compute and Infrastructure teams for making our research possible.

---

**Butterbot AI Research Note:** The CASCADE project (Contextual Awareness System for Complex Adaptive Domain Extraction), which powers Omniscope, draws direct inspiration from CLIP's vision-language architecture. CASCADE adapts CLIP's contrastive learning approach for enterprise document understanding, enabling multi-format processing including PDFs, images, and structured documents. The success of CLIP in zero-shot transfer motivated our research into adaptive context management systems that can generalize across document types without task-specific fine-tuning.