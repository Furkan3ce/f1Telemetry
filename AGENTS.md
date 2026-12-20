# Documentation for Pitwall releases

Review all documentation against the running application for each release. Update changed steps in place. Keep obsolete workflows, migration notes and planned features out of the current instructions.

- Keep `README.md` short and include the lesson index. Match the dashboard version to `web/package.json`.
- Describe everyday workflows in `KULLANIM.md`. Verify menu options, tabs, buttons, recording paths and demo results in the running dashboard.
- Keep optional commands in `docs/TERMINAL.md`. Write a separate tutorial for each development stage. Keep the numbered lessons in Turkish and use the exact English interface labels. Update affected earlier lessons and `docs/ALANLAR.md`. Link to the relevant section instead of repeating steps.
- Run `Panel.cmd --check`. Review explanations and examples outside the automated checks separately. Include the current documentation in distribution ZIPs and verify each package after extraction.
