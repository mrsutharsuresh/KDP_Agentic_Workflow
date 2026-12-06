---
name: kdp-niche-research
description: Research an Amazon KDP book niche with live market data from KDPTop and decide whether it is worth publishing in. Use when the user asks which book niche or category to write in, whether a niche (for example cozy mystery, coloring books for seniors, word search) is too competitive, wants low-competition KDP categories, wants to see what sells in a category, or wants keywords for a book idea. Reads Best Sellers lists, review and price medians, opportunity scores, breakout new releases and keyword demand, then writes a short verdict with the numbers behind it.
---

# KDP niche research

Decide whether a book niche on Amazon is worth entering, from data rather than opinion. The data comes from
KDPTop (Amazon.com Books and Kindle Store, updated daily).

## Getting the data

Use whichever is available, in this order:

1. **KDPTop MCP tools** (server `https://kdptop.com/api/mcp`). If tools named `search_categories`,
   `get_decision_card`, `find_opportunities` are available, call them directly.
2. **REST API** through `scripts/kdptop.py` in this skill's folder (needs `KDPTOP_API_KEY` in the environment):
   `python scripts/kdptop.py GET /categories/search q="cozy mystery"`.

If neither works, say so and tell the user how to connect: a free key (10 calls a day) from
https://kdptop.com/developer, or add the MCP server. Do not make up numbers.

The free plan allows 10 calls a day. Plan the calls before making them; one niche takes 4 to 6.

| Step | MCP tool | REST |
| --- | --- | --- |
| Find the category | `search_categories(query)` | `GET /categories/search?q=` |
| The verdict | `get_decision_card(node_id)` or `(direction)` | `GET /decision-card?node_id=` |
| What is on the list | `get_bestseller_list(node_id, list_type="best", limit=20)` | `GET /lists/{node_id}/best?limit=20` |
| Neighbouring categories with room | `find_opportunities(query, max_median_reviews)` | `GET /opportunities?q=&max_median_reviews=` |
| New books that broke in | `get_breakouts(root_id, days=30)` | `GET /breakouts?root_id=&days=30` |
| What readers search | `find_keywords(query)` | `GET /keywords?q=` |
| Writing directions | `list_directions()` | `GET /directions` |

## Workflow

1. **Pin down the niche.** Turn the user's idea into one or two Amazon categories with `search_categories`. If
   several match (the same name often exists under Books and under Kindle Store), pick by the format the user
   plans to publish; ask only if it changes the answer. Keep the `node_id`.
2. **Read the decision card.** `get_decision_card` gives a 30-day verdict (enter, compete, watch or avoid) with
   its reasons. This is the backbone of the answer.
3. **Look at the list itself.** Top 20 of Best Sellers: who is there (big publishers or independent authors),
   prices, review counts, how many are recent. A list where the top 20 all have thousands of reviews is closed
   to a new book whatever the score says.
4. **Check that new books get in.** `get_breakouts` for the category's root: books released in the last 30 days
   that already reached a Best Sellers list. None in a month is a warning.
5. **Look sideways.** `find_opportunities` with the niche word and a review cap (start with
   `max_median_reviews=300`) often finds a narrower sub-category that is easier than the one the user named.
6. **Check demand in search.** `find_keywords` for the niche phrase: monthly searches and whether they are growing.
7. **Write the verdict** in the format below.

Skip steps the question does not need. "What sells in X" needs steps 1 and 3 only.

## Reading the numbers

- **Opportunity score (0 to 100):** higher is easier to enter. It rewards a low review barrier, more books with
  few reviews, a list that turns over, new releases getting in, and room on price. It is a judgement, not a measurement.
- **Median reviews:** half the books on the list have fewer reviews than this. Under about 300 a new book can
  compete on the list; over 2,000 it rarely can without an audience.
- **New release share:** the share of the top 100 that was also on New Releases recently. Higher means readers
  buy new books here.
- **Sales, revenue and royalties are estimates** worked out from Amazon sales rank. Give them as estimates, with
  the range when the data has one (`monthly_units_lo` to `monthly_units_hi`), never as reported sales.
- A field marked `inferred` or a rank from a list position is less certain than one read off the book's page.

## Answer format

```
**Verdict: <Enter | Compete | Watch | Avoid>**, <one sentence why>

| | |
| --- | --- |
| Category | <path> (<Books or Kindle Store>) |
| Opportunity score | <n> / 100 |
| Median reviews | <n> |
| Median price | $<n> |
| New releases in the top 100 | <n>% |
| Broke in during the last 30 days | <n> books |

**What sells:** <3 to 5 books from the list: title, price, reviews, estimated copies a month>

**An easier way in:** <a narrower category or angle, if step 5 found one; otherwise leave this out>

**Keywords to build around:** <3 to 7 phrases with monthly searches>

**Risks:** <what could make this wrong: a holiday peak, one author holding the list, estimates on thin data>

Data: KDPTop (kdptop.com), <date of the data>. Sales figures are estimates.
```

Keep it to what the data supports. If the card says avoid, say avoid; do not soften it. Link the category's
public page when the data has a `url`.

## Do not

- Do not present estimates as Amazon's own sales figures.
- Do not recommend copying a book, a title, a cover or an author's name.
- Do not call more than the question needs: the user's daily allowance is theirs.
