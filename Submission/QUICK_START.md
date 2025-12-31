# Quick Start - Final Run

## Step-by-Step Instructions

### 1. Navigate to src directory
```bash
cd Submission/src
```

### 2. Activate virtual environment (if using one)
```bash
source ../venv/bin/activate
```

### 3. Run the system
```bash
python main.py
```

### 4. Wait for completion (~3-5 minutes)
You'll see progress like:
```
============================================================
Butterbot AI Research - Question Answering System
============================================================

[Step 1/5] Initializing components...
[Step 2/5] Checking vector store...
✓ Using existing vector store with 4796 chunks
[Step 3/5] Loading questions...
✓ Loaded 50 questions
[Step 4/5] Processing questions...
[1/50] Q001: What is Butterbot AI Research's company tagline?...
  ✓ Answer generated
...
[Step 5/5] Generating submission...
[Step 6/6] Evaluating answer quality...

📊 Answer Quality Metrics:
  • Average answer length: 125.3 words
  • Average sources per answer: 3.2
  • Answers with reasoning: 15/50
  • Answers without sources: 0
✓ Evaluation results saved to: ../evaluation_results.json
```

### 5. Verify outputs
```bash
# Check files were created
ls -lh ../answers.json ../evaluation_results.json

# View evaluation metrics
cat ../evaluation_results.json | python -m json.tool
```

## Output Files

- **`answers.json`** - Your 50 answers (ready for submission)
- **`evaluation_results.json`** - Quality metrics (BLEU, ROUGE-L, F1)

## That's It! ✅

Your submission is ready in `Submission/answers.json`

