# The AI evals playbook

[![License: MIT](https://img.shields.io/github/license/seyhunak/ai-evals-playbook?color=0B5563)](LICENSE)
[![GitHub stars](https://img.shields.io/github/stars/seyhunak/ai-evals-playbook?logo=github&color=0B5563)](https://github.com/seyhunak/ai-evals-playbook/stargazers)
[![GitHub forks](https://img.shields.io/github/forks/seyhunak/ai-evals-playbook?color=0B5563&logo=github)](https://github.com/seyhunak/ai-evals-playbook/forks)
[![Open issues](https://img.shields.io/github/issues/seyhunak/ai-evals-playbook?logo=github&color=0B5563)](https://github.com/seyhunak/ai-evals-playbook/issues)
[![Last commit](https://img.shields.io/github/last-commit/seyhunak/ai-evals-playbook?logo=github&color=0B5563)](https://github.com/seyhunak/ai-evals-playbook/commits/main)
[![PRs welcome](https://img.shields.io/badge/PRs-welcome-0B5563)](CONTRIBUTING.md)

[![Built with Claude Code](https://img.shields.io/badge/Built_with-Claude_Code-D97757?logo=claude&logoColor=white)](https://claude.com/claude-code)
[![Co-authored by Claude Opus 5.6](https://img.shields.io/badge/Co--authored_by-Claude_Opus_5.6-D97757?logo=anthropic&logoColor=white)](https://github.com/seyhunak/ai-evals-playbook/commits/main)

Nine ways to test an AI system, and when to trust each one. Each method gets a diagram, pseudocode, published evidence and the ways it can mislead you. It comes as a 21-page PDF, a 20-slide deck you can edit and present, an 80-second GIF of the slides and a small example you can run.

**[Read the playbook (PDF)](AI-evals-playbook.pdf)** · **[Download the slide deck (PPTX)](https://github.com/seyhunak/ai-evals-playbook/raw/main/AI-evals-playbook.pptx)** · **[Open the animated version (GIF)](AI-evals-playbook.gif)**

![Animated preview of all 20 slides, from choosing a method through the nine methods, how evals mislead, combining them and a worked example](AI-evals-playbook.gif)

## The idea

An eval is a test for an AI system: give it an input, look at what comes out, and decide whether that was good enough. The hard part is the deciding, and every way of deciding has a blind spot.

1. **Read failures before you build tests.** Look at 50 real outputs and name what goes wrong. Test for that.
2. **Use the simplest check that works.** Code first, then a model, then a person.
3. **Test the test.** Answer keys contain mistakes and model judges have habits. Check both against people.
4. **Ask whether the difference could be chance.** With 100 questions, a few points mean very little.
5. **Never rely on one method.** Pair it with one that fails differently.

## The nine methods

| | Answers | Trust it when | Main weakness |
|---|---|---|---|
| **1. Code checks** | Is it right? | The rules cover what matters | Blind to anything without a rule |
| **2. Golden datasets** | Is it right? | Someone has checked the answers | Goes stale, and contains errors |
| **3. Human review** | Is it good? | Two people agree with each other | Slow, costly, and people disagree |
| **4. LLM as judge** | Is it good? | It matches people on a sample | Confident when it is wrong |
| **5. Pairwise comparison** | Is it good? | Both orders give the same winner | Order and length sway the result |
| **6. RAG evals** | Which part failed? | You know which passages are right | Cannot see errors in your documents |
| **7. Agent evals** | Which part failed? | You check the result, over several runs | Costly, and graders break easily |
| **8. Red teaming** | Does it hold up? | Attackers can adapt their attempts | Cannot prove that a system is safe |
| **9. Production evals** | Does it hold up? | Users are split at random | Slow, and users meet the mistakes |

## Try the example

An invented shop has two versions of a help assistant, and both answer the same 20 questions. The example grades them with a code check and a model judge, checks both graders against labels, and then asks whether version B is really better.

```bash
git clone https://github.com/seyhunak/ai-evals-playbook
cd ai-evals-playbook
python3 src/example/evals.py
```

It runs offline and needs only Python 3.9 or later. Shortened output:

```text
1. Can you trust the graders?
   Code check  agrees 82%, kappa 0.49, wrongly passed 6, wrongly failed 1
   Judge       agrees 98%, kappa 0.94, wrongly passed 0, wrongly failed 1

2. Is version B better than version A?
   Reference A: 13/20 = 65%, 95% interval 43% to 82%
   Reference B: 16/20 = 80%, 95% interval 58% to 92%
   Reference B fixed 6 and broke 3, p = 0.51: could be chance
```

B scores 15 points higher, and that is still not proof.

To use your own judge, pass any command that reads a prompt and prints `{"pass": true}` or `{"pass": false}`:

```bash
python3 src/example/evals.py --judge "your-command"
```

The shop, answers and labels are invented, with typical mistakes planted on purpose, so the scores say nothing about real assistants or about how good this judge is elsewhere. The recorded verdicts are real: Claude Haiku 5.5 graded all 40 answers in one shuffled batch, without seeing the labels. The live mode asks one question at a time. It has been tested with stand-in commands, not with a live model.

## What's inside

| Topic | PDF page | Slide |
|---|---|---|
| Five rules | 2 | – |
| Find your method | 3 | 2–3 |
| Before you test anything | 4 | 4 |
| The nine methods | 5–13 | 5–13 |
| Side-by-side comparison | 14 | 14 |
| When evals mislead you | 15 | 15 |
| Combining them | 16 | 17 |
| Is the difference real? | 17 | 16 |
| A worked example | 18 | 18 |
| Build order | 19 | – |
| Printable checklist | 20 | – |
| Sources | 21 | 20 |

The deck has speaker notes on every slide. Its charts, tables and diagrams are native objects, and its colors come from the theme, so you can rebrand it in PowerPoint.

## Sources

| Source | Used for |
|---|---|
| [Liu and others, 2023](https://arxiv.org/abs/2305.01210) | Code checks |
| [Northcutt and others, 2021](https://arxiv.org/abs/2103.14749), OpenAI, [February](https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/) and [July 2026](https://openai.com/index/separating-signal-from-noise-coding-evaluations/) | Errors in golden datasets |
| [Karpinska and others, 2021](https://arxiv.org/abs/2109.06835) | Human review |
| [Krumdick and others, 2026](https://arxiv.org/abs/2503.05061), [Zheng and others, 2023](https://arxiv.org/abs/2306.05685) | LLM as judge |
| [Wang and others, 2023](https://arxiv.org/abs/2305.17926), [Dubois and others, 2024](https://arxiv.org/abs/2404.04475) | Pairwise comparison |
| [Es and others, 2023](https://arxiv.org/abs/2309.15217) | RAG evals. Authors testing their own tool |
| [Yao and others, 2024](https://arxiv.org/abs/2406.12045), [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) | Agent evals |
| [Nasr and others, 2025](https://arxiv.org/abs/2510.09023) | Red teaming |
| [Kohavi and others, 2022](https://doi.org/10.1145/3534678.3539160), [OpenAI, 2025](https://openai.com/index/expanding-on-sycophancy/) | Production evals |
| [Miller, 2024](https://arxiv.org/abs/2411.00640) | Sample sizes |
| [Zhang and others, 2024](https://arxiv.org/abs/2405.00332) | Leaked tests |

Several are preprints, and many tested models that have since been replaced. Read them as evidence of what can go wrong, not as a forecast for your system. They use different tests, so do not compare numbers across pages. OpenAI and Anthropic sell AI models.

The grouping, ratings, starting values and build order are this playbook's recommendations, not findings from these sources. The pseudocode is illustrative and has not been run. The example has been run and tested.

### Not affiliated

This is an independent project. It is not affiliated with, sponsored by or endorsed by any organization or project named here, including Anthropic and OpenAI. Names and trademarks belong to their owners.

## Build it yourself

You need Node.js 18 or later and Python 3.9 or later. The PDF build downloads fonts from Google Fonts, so it needs a network connection.

```bash
npm install
npx playwright install chromium
npm test
npm run build
```

`npm run build` makes the PDF and the deck. To make one, use `npm run pdf` or `npm run deck`.

The GIF is made separately from the finished deck. It needs [Poppler](https://poppler.freedesktop.org/) and [ffmpeg](https://ffmpeg.org/). Export the deck to PDF from Keynote, PowerPoint or another app, then run:

```bash
npm run gif -- slides.pdf
```

On a Mac, `npm run gif` without a file tries to export through Keynote for you.

Edit the sources, not the finished files:

```text
src/content/methods.json   The nine methods, shared by the PDF and the deck
src/playbook/build.py      The other PDF pages, diagrams and styles
src/deck/build.js          The other slides, charts and speaker notes
src/deck/gif.js            GIF export from the finished deck
src/example/               The worked example, its data and its tests
```

## Contributing

Corrections, better evidence and lessons from real systems are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md).

See also the companion playbooks on [RAG architectures](https://github.com/seyhunak/rag-architectures-playbook), [agent security](https://github.com/seyhunak/agent-security-playbook), [MCP implementation](https://github.com/seyhunak/mcp-implementation-playbook) and [AI-native software delivery](https://github.com/seyhunak/ai-native-sdlc-playbook).

## License

[MIT](LICENSE). You can use, adapt and share the playbook and its source, including commercially, if you keep the copyright notice. Cited figures belong to their publishers.
