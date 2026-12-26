# Setting up the repository (for the maintainer)

Steps 1 and 2 are commands; step 3 is done once on github.com, because
files cannot do it.

## 1. Create the repository (private until launch)

From WSL, in `~/projects`, after unzipping the starter zip there:

```sh
cd ~/projects/stats-ideas
python3 scripts/check.py
git init -b main
git add -A
git commit -m "stats-ideas v0.1: discussion and corrections for Chance First"
gh repo create nicholaskarlson/stats-ideas --private --source=. --push \
  --description "Questions, corrections and discussion for NEKpress's free statistics guides: Chance First (Part 1) and Undergraduate Statistics, a Second Course (Part 2)" \
  --homepage "https://nekpress.ca/chance-first/"
gh repo edit nicholaskarlson/stats-ideas --enable-discussions --enable-issues --enable-wiki=false --enable-projects=false
```

## 2. Labels used by the forms

```sh
for l in correction question teaching error; do gh label create "$l" -R nicholaskarlson/stats-ideas 2>/dev/null || true; done
```

## 3. Discussion categories (web only)

On github.com, open the repository, then **Discussions**, then the pencil
icon next to **Categories**. Keep **Announcements** (only maintainers can
start one), **General** and **Q&A** (GitHub's question-and-answer
format, in which an answer can be marked). Add two, as "Open-ended
discussion" format:

| Name | Slug GitHub makes | Description |
| --- | --- | --- |
| Corrections | `corrections` | A number, word, answer or line of R in a guide that is wrong |
| Teaching | `teaching` | For teachers: what worked, and what would help |

The form files in `.github/DISCUSSION_TEMPLATE/` are named for the slugs
`corrections`, `q-a`, `teaching` and `general`. If GitHub makes a
different slug, rename the file to match. Delete **Ideas**, **Polls**
and **Show and tell**, or keep them, as you prefer.

Then pin a first post in **Announcements**:

> **Welcome.** This is the discussion for two free, open guides for
> self-study: *Chance First: Probability and Statistics from High School
> Algebra* (Part 1) and *Undergraduate Statistics, a Second Course*
> (Part 2). Report a mistake under Corrections, ask about an idea under
> Q&A, and share how you taught with a guide under Teaching. Every form
> asks which guide you mean. Please read the house rules
> (CODE_OF_CONDUCT.md) first. Accepted corrections are listed in
> CORRECTIONS.md. The guides and their web editions:
> https://nekpress.ca/chance-first/ and https://nekpress.ca/second-course/

## 4. On launch day (with version 1.0 of both guides)

1. Publish the website pages (`/chance-first/` and `/second-course/`, with
   their web editions at `.../read/`, and a section on `/discuss/`).
2. Make this repository public:
   `gh repo edit nicholaskarlson/stats-ideas --visibility public --accept-visibility-change-consequences`
3. Publish both guides on Zenodo.

Both guides link this repository's Discussions page, so check it opens
in a private browser window after step 2.
