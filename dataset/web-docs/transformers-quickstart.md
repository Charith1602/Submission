# Hugging Face Transformers Quick Start

## Installation

```bash
pip install transformers
```

## Basic Usage

### Text Generation

```python
from transformers import pipeline

generator = pipeline('text-generation', model='gpt2')
result = generator("Once upon a time", max_length=50)
print(result[0]['generated_text'])
```

### Text Classification

```python
classifier = pipeline('sentiment-analysis')
result = classifier("I love this product!")
# Output: [{'label': 'POSITIVE', 'score': 0.9998}]
```

### Question Answering

```python
qa = pipeline('question-answering')
context = "Paris is the capital of France."
question = "What is the capital of France?"
result = qa(question=question, context=context)
print(result['answer'])  # Paris
```

## Loading Models

```python
from transformers import AutoModel, AutoTokenizer

model_name = "bert-base-uncased"
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModel.from_pretrained(model_name)

inputs = tokenizer("Hello world", return_tensors="pt")
outputs = model(**inputs)
```

## Fine-tuning

```python
from transformers import Trainer, TrainingArguments

training_args = TrainingArguments(
    output_dir="./results",
    num_train_epochs=3,
    per_device_train_batch_size=16,
    save_steps=10_000,
    save_total_limit=2,
)

trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=train_dataset,
    eval_dataset=eval_dataset,
)

trainer.train()
```

For more, visit https://huggingface.co/docs/transformers