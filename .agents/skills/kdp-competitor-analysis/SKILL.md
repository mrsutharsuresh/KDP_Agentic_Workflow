---
name: kdp-competitor-analysis
description: Analyze a competing book or author on Amazon KDP with live data from KDPTop. Use when the user gives an ASIN, an Amazon book link, a book title or an author name and asks how well it sells, how its sales rank, price or reviews moved, what a Best Sellers Rank means in copies, how an author publishes (pace, hit rate, price range), or wants two to five authors compared. Reads rank, price and review history, sales estimates, list positions and author timelines, then writes what the competitor is doing and what can be learned from it.
---

# KDP competitor analysis

Understand a competing book or author from data: how much it sells, how it got there, and what that says about
the market. The data comes from KDPTop (Amazon.com Books and Kindle Store, updated daily).

## Getting the data

Use whichever is available, in this order:

1. **KDPTop MCP tools** (server `https://kdptop.com/api/mcp`): call `get_book`, `get_book_history`,
   `estimate_sales`, `get_author` and the others directly.
2. **REST API** through `scripts/kdptop.py` in this skill's folder (needs `KDPTOP_API_KEY`):
   `python scripts/kdptop.py GET /books/B0CRQHRDK1 days=90`.

If neither works, say so and tell the user how to connect: a free key (10 calls a day) from
https://kdptop.com/developer, or add the MCP server. Do not make up numbers.

The free plan allows 10 calls a day and 3 days of history; longer history needs a paid plan. The answer's
`history_days` says how far back it could read. Say so when the history is cut short.

| Need | MCP tool | REST |
| --- | --- | --- |
| Find a book | `search_books(query)` | `GET /books/search?q=` |
| A book: lists, sales estimate, market data | `get_book(asin, days)` | `GET /books/{asin}?days=` |
| Rank, price, reviews or rating by day | `get_book_history(asin, metric, days)` | `GET /books/{asin}/history?metric=&days=` |
| Copies at a given rank | `estimate_sales(bsr, store, price)` | `GET /estimate/sales?bsr=&store=&price=` |
| Up to 50 books at once | (REST only) | `POST /books/batch` with `items=[{"asin": "..."}]` |
| Find an author | `find_authors(query)` | `GET /authors?q=` |
| An author: catalogue and numbers | `get_author(key)` | `GET /authors/{key}` |
| An author's releases in order | `get_author_timeline(key)` | `GET /authors/{key}/timeline` |
| Authors side by side | `compare_authors(keys)` | `GET /authors/compare?keys=a,b` |
| Who else is on the book's list | `get_bestseller_list(node_id)` | `GET /lists/{node_id}/best` |

An ASIN is the 10 characters after `/dp/` in an Amazon link. `metric` is one of `rank`, `price`, `reviews`,
`rating`. `store` is `books` (print) or `kindle`.

## A book

1. `get_book` with the ASIN (find it with `search_books` if the user gave a title). Note the lists it is on and
   its position, the price, reviews and the `sales` block.
2. `get_book_history` with `metric="rank"` for the trend. Add `price` when the question is about pricing or a
   promotion, `reviews` when it is about how fast reviews came.
3. If the user only has a rank (from a screenshot or a product page) and the book is not tracked, use
   `estimate_sales` with that rank.
4. Read the trend, do not just report it:
   - a rank that improves right after a price cut points to a promotion;
   - a sawtooth of sharp improvements suggests ad pushes or newsletter features;
   - a steady rank over months is organic demand;
   - reviews rising faster than sales would explain is worth a note, not an accusation.
5. Put it in context with the book's main list: where it stands among its neighbours on price and reviews.

## An author

1. `find_authors` to get the author's `key`, then `get_author`.
2. `get_author_timeline` for the release history: how often they publish, which books reached Best Sellers and
   how many days that took.
3. For a comparison, `compare_authors` with 2 to 5 keys.
4. Describe the pattern: series or standalones, release pace, price band, formats, which categories they hold.

## Answer format

For a book:

```
**<Title>** by <Author> (<format>, $<price>)

| | |
| --- | --- |
| Best Sellers Rank | #<n> in <Books or Kindle Store> (<read or inferred>, <date>) |
| Estimated sales | about <n> a day, <n> a month (range <lo> to <hi>) |
| Estimated monthly revenue | $<n> |
| Reviews | <n> (<rating> stars) |
| Best list position | #<n> in <category> |

**How it moved (<n> days):** <two or three sentences on the trend and what coincided with the changes>

**Why it sells:** <what the data supports: category fit, price against neighbours, series, release timing>

**What to take from it:** <2 to 4 practical points for the user's own book>

Data: KDPTop (kdptop.com), <date>. Sales figures are estimates from sales rank.
```

For authors, lead with a table (books, books that reached Best Sellers, releases in the last 12 months, median
price, typical days to Best Sellers), then the pattern and what to take from it.

## Reading the numbers

- **Sales, revenue and royalties are estimates** from Amazon sales rank. Always say "estimated", and give the
  range when there is one. Kindle Unlimited page reads are not in the unit estimate.
- A rank marked `inferred` was worked out from a list position on a day the book's page was not read; it is
  less certain than a rank that was read.
- One day's rank is noisy. Judge on a week or more.

## Do not

- Do not present estimates as the author's real earnings.
- Do not advise copying a title, a cover, a pen name or a book's text. Learn from positioning, not from content.
- Do not speculate about wrongdoing from numbers alone.
