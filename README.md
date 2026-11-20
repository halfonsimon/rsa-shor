# rsa-shor

> v0: will be rewritten as the project takes shape.

Hackathon 01 (Simon & Yossi): an encrypted chat between **A** and **B**, with **Eve** listening in the middle (`A ⇄ Eve ⇄ B`). We add security layer by layer, Eve tries to break each one, and in the end she breaks our RSA with Shor's algorithm.

Learning project: never use this crypto for real data.

- Rough direction: [`docs/plan.md`](docs/plan.md)
- Notes: [`docs/notes.md`](docs/notes.md)
- Visual walkthrough of `chat/chat.py` (sockets, threads, bytes, step by step, EN/FR): [How chat.py works](https://claude.ai/artifact/5uythyx5SwEQXqDa91v8Tf)
- Visual walkthrough of Eve (MITM relay + why XOR blinds her, step by step, EN/FR): [How Eve works](https://claude.ai/artifact/4w2VfkdDceyufsxhmoLxvr)
- Visual walkthrough of Shor's quantum core (how it finds the period r, needles + QFT matrix, interactive, EN/FR): [How the quantum part finds r](https://claude.ai/artifact/Vo1kGYAKtQczTU1TNX4fgR)

## Run it

```bash
python chat/rsa.py                    # B, once: creates the RSA keys, give chat/public.txt to A
python chat/chat.py server            # B
python eve/relay.py <B-ip>            # Eve (optional), in the middle
python chat/chat.py client <ip>       # A: B's ip, or Eve's ip to go through her
```

A picks a random XOR key, encrypts it with B's public key (RSA) and sends it as one line `KEY c1,...,c16`. Then every message is XOR-encrypted. Eve only sees numbers, then hex.

## How we work

```mermaid
flowchart LR
    A[Pull main] --> B[New branch]
    B --> C[Build]
    C --> D[Pull request]
    D --> E[Explain it<br/>to the other]
    E --> F{Both<br/>understand?}
    F -- yes --> G[Merge]
    F -- no --> C
```

### 1. Setup (once)

```bash
git clone https://github.com/halfonsimon/rsa-shor.git
cd rsa-shor
python3 -m venv .venv
source .venv/bin/activate
code .
```

### 2. Start a task

```bash
git checkout main && git pull
git checkout -b feat/<task>        # e.g. feat/channel, feat/eve-proxy, feat/xor
```

### 3. Save and share

```bash
git add -A
git commit -m "Short description of the change"
git push -u origin feat/<task>
```

Then open the PR on GitHub: **what** you did, **why**, and the decisions you made.

### 4. Review the other's work

```bash
git fetch
git checkout feat/<task>            # run and read it locally
```

Comment on the PR, ask questions, then merge once you both understand every line.

### 5. After a merge

```bash
git checkout main && git pull
git branch -d feat/<task>
```

### Rules

| Rule | Why |
| --- | --- |
| One branch per task | Work in parallel, keep `main` clean |
| Small PRs with what & why | A written trace of our decisions |
| Explain every line before merging | AI can write code, we must own it |
| Separate folders: `chat/` (A & B), `eve/` (Eve) | No merge conflicts |
