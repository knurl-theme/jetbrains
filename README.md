# Knurl for JetBrains IDEs

Mid-century modernism for the working desk. A theme for [IntelliJ IDEA](https://www.jetbrains.com/idea/), PyCharm, WebStorm, GoLand, RustRover and the other JetBrains IDEs, in light and dark.

<a href="https://knurl-theme.github.io">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/screenshots/poster-dark.webp">
    <img src="docs/screenshots/poster-light.webp" alt="IntelliJ IDEA in Knurl Poster">
  </picture>
</a>

## Install

Knurl comes from its own plugin repository, so your IDE keeps it up to date.

1. In **Settings → Plugins**, open the ⚙ menu and choose **Manage Plugin Repositories**.
2. Add `https://github.com/knurl-theme/jetbrains/releases/latest/download/updatePlugins.xml`.
3. Search **Marketplace** for Knurl Theme and install it.

Then choose a theme in **Settings → Appearance & Behavior → Appearance**. Each one sets the editor colors too. To follow your system, turn on **Sync with OS** and pick one Knurl theme for light and one for dark.

Knurl needs a 2025.3 IDE or later, with the Islands interface.

## Themes

Poster, Brass, Enamel and Patina, each in light and dark. Each theme's main color is used for keywords, links, selection and focus. The other code colors are the same in all four.

## Develop

Edit the files in `src` and run `python3 build.py`. `python3 build.py package` also builds `knurl.jar`. The colors come from the [Knurl palette](https://github.com/knurl-theme/palette), so change them there. GitHub rebuilds the themes from the palette, raises the version and publishes the release.

## License

[MIT](LICENSE)
