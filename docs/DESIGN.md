# Builder Cube design system

- Concept: modular construction, interpreted as an editorial developer identity.
- Palette: cream #FAF9F6, cobalt #1D4ED8, ink #18181B, yellow #FACC15.
- Dark banner: navy #141C2B, text #F0F3F7, light cobalt #9EB9FF.
- Typography: Poppins Bold in the artwork; native GitHub typography for selectable content.
- Hero: original cube geometry adapted from the approved preview. The short one-shot assembly is available in both color themes. GIFs finish on the assembled cube; still PNGs are supplied as fallbacks.
- Projects: Circlo and SwitchSync are illustrated using simple conceptual diagrams, not project logos or screenshots. The primary descriptions come from the public repository READMEs. BookEase and Lim Portfolio remain compact text entries. Technologies reflect the featured repositories, not claimed proficiency.
- The banner contains only brand typography and art. The name, introduction, project information and technologies are also native text.
- No generative image tools, dynamic stats, unverified claims, placeholders published as real links, external image services, or Actions dependencies.

# Maintenance and deployment

1. Review the README and assets before publishing. Confirm suggested first-person wording and project selection. Add contact links only when real public destinations are provided.
2. Verify whether the public profile repository `JasperJorquia/JasperJorquia` already exists. If it exists, preserve its other files and review the current README. If it doesn't, create it only after approval.
3. Copy `README.md` and the `assets/` directory to the root of that repository. Keep the image paths relative. The `source/` and `docs/` directories are optional but useful for future editing.
4. Open GitHub's rendered README and verify light and dark appearance, animated hero selection, narrow viewport, link destinations and image paths. GitHub uses its own native typography and table styling, so the actual rendering may differ slightly from the local preview.
5. Update the project list directly in README.md as the portfolio grows. No automation is required.
6. To update the artwork, edit `source/cube-art.svg`, the banner template in `source/build-assets.cjs`, or the standalone logo and project SVGs under `assets/`. Rebuild using Node.js with Sharp, Python with Pillow and the Poppins font installed: `node source/build-assets.cjs`.
7. If GitHub doesn't honor compound picture media queries, use the static images with its documented prefers-color-scheme example or revise the source order after testing.

# Sources

- https://github.com/JasperJorquia/Circlo-Community-Project
- https://github.com/JasperJorquia/Automated-Networking-Project
- https://github.com/JasperJorquia/BookEase---IPT
- https://github.com/JasperJorquia/Lim-portfolio-v0
- https://docs.github.com/en/account-and-profile/how-tos/profile-customization/managing-your-profile-readme
- https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/quickstart-for-writing-on-github
