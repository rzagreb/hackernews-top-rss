# Changelog

## [0.1.1] - 2026-12-20

### Added

- Show the comment count and the author of the top comment in each item.
- Add a `dc:creator` element to each item, so feed readers show the submitter as the author.
- Add a `comments` element to each item, with the URL of the discussion.

### Changed

- Build the feed every 2 hours, not every 5 hours, so new top stories arrive sooner.
- Start each item with one line that gives the article domain, the points, the comment count and the submitter.
- Show the domain without `www.`, and show no domain for a text story such as Ask HN.

### Removed

- **Remove the `hn_points`, `hn_author` and `hn_order` elements** from each item. Read the author from `dc:creator` and the points from the description.

### Fixed

- Escape the story URL, so a quote character in the URL does not break the links of the item.
- Hide a dead top comment, which showed with its text before.
- Write `pubDate` in UTC on each machine, because a build outside UTC gave an incorrect time.
