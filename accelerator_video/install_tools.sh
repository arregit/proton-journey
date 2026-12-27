#!/usr/bin/env bash
# Install ffmpeg (with Homebrew) and a small LaTeX (TinyTeX) with the packages manim uses. macOS only, no sudo.
# usage: ./install_tools.sh [LATEX_DIR, default: ~/Library/TinyTeX]
set -euo pipefail

tex="${1:-$HOME/Library/TinyTeX}"
version=v2026.12.04
url="https://github.com/rstudio/tinytex-releases/releases/download/$version/TinyTeX-1-darwin-$version.tar.xz"
sha=e2e921e6f5af4a49ff326c7082f82657228dda3fe6294187ee0177b88824b268
packages=(
    adjustbox babel-english calligra cbfonts-fd cm-super collectbox currfile doublestroke dvisvgm everysel
    filemod fundus-calligra gincltex hyphen-english jknapltx microtype physics preview ragged2e relsize
    rsfs setspace standalone svn-prov wasy wasysym
)

command -v ffmpeg >/dev/null || brew install ffmpeg

tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
bin="$tex/bin/universal-darwin"
if [ ! -x "$bin/tlmgr" ]; then
    [ ! -e "$tex" ] || { echo "$tex exists but is not a working TinyTeX; move it away first" >&2; exit 1; }
    echo "Downloading TinyTeX $version"
    curl -fL --progress-bar -o "$tmp/tinytex.tar.xz" "$url"
    echo "$sha  $tmp/tinytex.tar.xz" | shasum -a 256 --check --status ||
        { echo "Checksum mismatch, nothing installed" >&2; exit 1; }
    tar -xf "$tmp/tinytex.tar.xz" -C "$tmp"
    mkdir -p "$(dirname "$tex")"
    mv "$tmp/TinyTeX" "$tex"
fi
export PATH="$bin:$PATH"
tlmgr install "${packages[@]}"

echo "Testing"
cd "$tmp"
cat >test.tex <<'TEX'
\documentclass[preview]{standalone}
\usepackage[english]{babel}
\usepackage[utf8]{inputenc}
\usepackage[T1]{fontenc}
\usepackage{amsmath,amssymb,dsfont,setspace,tipa,relsize,textcomp,mathrsfs,calligra,wasysym}
\usepackage{ragged2e,physics,xcolor,microtype,pifont}
\begin{document}
Speed $\vec{F} = q(\vec{E} + \vec{v} \times \vec{B})$, $\mathds{R}$, $\mathscr{L}$, {\calligra r}
\end{document}
TEX
latex -interaction=batchmode -halt-on-error test.tex >/dev/null
dvisvgm test.dvi -n -v 0 -o test.svg
ffmpeg -loglevel error -f lavfi -i testsrc=d=1 -f lavfi -i sine=d=1 -c:v libx264 -c:a aac test.mp4
[ -s test.svg ] && [ -s test.mp4 ]

echo "ffmpeg and LaTeX work. To make LaTeX available in new terminals, add this line to ~/.zshrc:"
echo "export PATH=\"$bin:\$PATH\""
