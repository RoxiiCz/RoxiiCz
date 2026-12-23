# Installing the profile repository

1. On GitHub, create a **public** repository named exactly `RoxiiCz` under the account `RoxiiCz`. Keep it empty (no auto-generated README or license).
2. Extract this archive into a working directory. From **inside** the extracted `RoxiiCz` directory, run:

   ```bash
   git init -b main
   git add .
   git commit -m "Create personal GitHub profile"
   git remote add origin https://github.com/RoxiiCz/RoxiiCz.git
   git push -u origin main
   ```

3. Open the **Actions** tab of the repository. The public statistics workflow runs on the initial push, then daily at 05:17 UTC. You can also trigger it manually via **Update public profile statistics → Run workflow**.
4. If the workflow cannot commit changes, check repository-level Actions policies for permission to write contents. No personal access token or custom secrets are needed. Do not grant unrelated permissions.
5. The README appears on [your GitHub profile](https://github.com/RoxiiCz).

The initial statistics card is an honest placeholder until live public data is retrieved.
The workflow includes forks in the public repository count, but excludes forks from stars and language statistics. The profile repo itself is excluded. Language bars show the five most frequent primary languages and are normalized across those displayed; they do not represent total lines of code.

## Customize

- Edit `README.md` to change your biography, technology stack and project links.
- Edit `assets/banner.svg` for colors and typography.
- Run `python3 -m unittest discover -s tests -v` to check the statistics generator.
- Run `python3 scripts/update_stats.py` to update the card using the public GitHub REST API.

The badge images in the introduction use Shields.io; the banner and statistics SVG are stored in the repository itself. No private project names, employer details, personal contact data, or sensitive account information are included.
