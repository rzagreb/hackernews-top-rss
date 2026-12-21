# Website RSS Framework

This repository has an unofficial RSS feed for [Hacker News](https://news.ycombinator.com/). The official Hacker News feed is https://news.ycombinator.com/rss.

Feed URL: `https://rzagreb.github.io/hackernews-top-rss/feeds/hacker-news.xml`

## Features

- GitHub Actions builds the feed every 2 hours from the top 60 stories of the official Hacker News API.
- The feed holds the 20 stories with the most points, and each story has 100 points or more.
- Each item starts with one line that gives the article domain, the points, the comment count and the submitter.
- If a story has text or a top comment, the item shows each one below that line, and the comment has its author.
