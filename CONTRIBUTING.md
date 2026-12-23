# Contributing

Thanks for helping improve the playbook.

## What helps most

- **Corrections:** a wrong figure, a broken link or an unclear passage.
- **Better evidence:** newer or more independent sources, especially ones that contradict the playbook.
- **Field experience:** an eval that misled you, and how you found out. Remove anything confidential first.

For a small fix, open a pull request. For a new method or section, open an issue first.

## Making a change

1. Edit the source in `src/`, not the PDF or PPTX directly. The nine methods live in `src/content/methods.json`, which feeds both.
2. Run `npm test` and `npm run build`. The PDF step prints how full each page is and lists any overflow.
3. Look at the pages and slides you changed.
4. Update the README if the fact appears there too.
5. Commit the rebuilt PDF and PPTX with your source change. The GIF is exported from the deck by hand, so say in the pull request if your change makes it out of date.

If you change the example's cases, its recorded verdicts and the numbers on PDF page 18 and slide 18 need updating too. The PDF build stops if the totals no longer match the text.

## Standards for content

- Link every figure to its source, and say who was measured and what was compared.
- Check that a preprint has not been withdrawn.
- Say when a source sells something related to its finding, or is testing its own method.
- Label models, estimates and invented examples as such.
- Keep recommendations separate from research findings.
- Use plain language, and define a term the first time it appears.
