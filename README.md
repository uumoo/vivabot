# VivaBot

Upload your lecture notes and practise for the viva. VivaBot asks one question at a time, marks your answer and shows the page it came from.

![A marked answer, with the words you said highlighted in the notes](app.png)

## What it does

- **Makes questions from your own notes:** PDF, PowerPoint, TXT or Markdown.
- **Shows its evidence.** After each answer you see the sentence from your notes and its page number. What you said is marked in yellow, and what you left out is underlined in red.
- **Works like a real viva:** it can read the question aloud, and you can speak your answer in browsers that support it.
- **Tells you what to revise.** The report lists the pages to read again, and you can download it.
- **Needs no API key.** You can connect an AI model for better questions and marking.

## Run it

```bash
pip install -r requirements.txt
python vivabot.py
```

Open http://localhost:8000 and choose **Try sample notes**.

## How it works

1. **Read:** take the text from each page, and drop repeated headers and page numbers.
2. **Ask:** find sentences such as "X is a ...", "X is used to ..." or "... because ...", and turn them into questions spread over the pages.
3. **Mark:** compare the key words of that sentence with your answer. Different word endings, small spelling mistakes and some common synonyms are accepted.
4. **Show:** give the mark, the sentence and the page. If you disagree with a mark, you can change it.

| Share of key words said | Result |
|---|---|
| 60% or more | Good answer |
| 20% to 59% | Partly there |
| Under 20% | Not yet |

## How fair is the marking?

`check_marking.py` compares the no-AI marking with 36 made-up test answers to 12 questions, each with an expected mark: one right answer in other words, one half answer and one wrong answer for each.

| Expected | Good | Partly | Not yet |
|---|---|---|---|
| Right | 11 | 1 | 0 |
| Half right | 0 | 11 | 1 |
| Wrong | 0 | 0 | 12 |

It gives the expected mark for 34 of 36. **This is a small test on the sample notes, and the 20% limit was chosen using these same answers,** so expect it to do worse on your own notes.

## Design

The page is laid out like a university exam script: a printed question, your answer in blue pen on ruled lines, and the marks in red. The handwriting font is Kalam.

## Use an AI model (optional)

Any service with an OpenAI-style chat API should work, including one running on your own computer. Set three values before you start. In PowerShell:

```powershell
$env:VIVABOT_API_KEY = "your key"
$env:VIVABOT_BASE_URL = "the service's address, usually ending in /v1"
$env:VIVABOT_MODEL = "the model name"
python vivabot.py
```

An AI question is kept only if the sentence it quotes is really on that page. If the AI fails, VivaBot carries on without it. Never put your key in a file you upload to GitHub.

## Limits

- **Without AI, it matches words and does not understand meaning.** A list of the right words scores well, and "dilation then erosion" scores the same as "erosion then dilation".
- It is for practice, not for grading students.
- It needs full sentences. Slides with only a few words give few questions.
- Scanned pages are pictures, so they need text recognition first.
- Question making is written for English notes.

## Privacy

With AI off, your notes stay in the memory of the computer running VivaBot and are not saved. With AI on, note text and answers go to the service you chose. If you use **Speak my answer**, your browser may send your voice to its own speech service.

## Tests

```bash
pip install pytest httpx
python -m pytest
```

## Licence

The code is MIT. The Kalam font has its own licence, the SIL Open Font License, in `FONT-LICENSE.txt`. Built by [Uma Datta](https://github.com/uumoo).
