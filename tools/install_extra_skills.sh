#!/bin/bash
# Installs the extra Claude skills shown in the HafizAfaq skills catalog
# (the WhatsApp screenshots): ~276 skills from 23 public repos, plus gstack,
# the chrome-devtools MCP server and the agent-browser CLI.
# Run by the environment setup script. Idempotent: skips names already present.
# SK = skills dir, FB = where the source repos are cloned.
set -u
SK="${SK:-/root/.claude/skills}"
FB="${FB:-$PWD/repos/fb}"
NODE_REG="--registry=https://registry.npmjs.org/"
export NODE_USE_ENV_PROXY=1 npm_config_registry=https://registry.npmjs.org/
mkdir -p "$SK" "$FB"

# repo | glob of skill dirs under the clone (space-separated globs allowed)
MAP='
ChromeDevTools/chrome-devtools-mcp|skills/*/
GoogleChrome/modern-web-guidance|skills/*/
Jakeschincariol/instagram-agent-skill|skills/*/
JuliusBrussee/caveman|skills/*/
addyosmani/agent-skills|skills/*/
anthropics/skills|skills/*/
cloudflare/security-audit-skill|skills/*/
coreyhaines31/marketingskills|skills/*/
elementalsouls/Claude-BugHunter|skills/*/
firecrawl/cli|skills/*/
google-labs-code/stitch-skills|plugins/*/skills/*/
kajisho5/ffmpeg-skill|skills/*/
kepano/obsidian-skills|plugins/obsidian/skills/*/
meta/astryx|plugins/astryx/skills/*/
mvanhorn/last30days-skill|skills/*/
obra/superpowers|skills/*/
tt-a1i/archify|archify/ archify-pr/
vercel-labs/agent-browser|skills/*/
zhouxiaoka/autoclip|skills/*/
backnotprop/plannotator|apps/skills/*/ apps/skills/extra/*/
HKUDS/CLI-Anything|cli-hub-meta-skill/
'

copy_skill() {  # $1 = a dir that should contain SKILL.md
  local d="$1" n f="$1/SKILL.md"
  [ -f "$f" ] || return 0
  n=$(sed -n 's/^name: *//p' "$f" | head -1 | tr -d "\"' ")
  [ -n "$n" ] || n=$(basename "$d")
  [ -e "$SK/$n" ] && return 0
  cp -r "$d" "$SK/$n" && echo "  + $n"
}

echo "$MAP" | while IFS='|' read -r repo globs; do
  [ -n "$repo" ] || continue
  d="$FB/${repo//\//_}"
  [ -d "$d/.git" ] || GIT_LFS_SKIP_SMUDGE=1 git clone -q --depth 1 \
    "https://github.com/$repo" "$d" || { echo "clone $repo failed"; continue; }
  for g in $globs; do for sd in $d/$g; do [ -d "$sd" ] && copy_skill "${sd%/}"; done; done
done

# humanizer: the whole repo is one skill
hd="$FB/humanizer"
[ -d "$hd/.git" ] || GIT_LFS_SKIP_SMUDGE=1 git clone -q --depth 1 \
  https://github.com/blader/humanizer "$hd" || echo "clone humanizer failed"
[ -e "$SK/humanizer" ] || { cp -r "$hd" "$SK/humanizer"; rm -rf "$SK/humanizer/.git"; }

# gstack installs itself with its own setup (links 11 skills)
if [ ! -e "$SK/gstack" ]; then
  GIT_LFS_SKIP_SMUDGE=1 git clone -q --single-branch --depth 1 \
    https://github.com/garrytan/gstack "$SK/gstack" \
    && ( cd "$SK/gstack" && PATH="$HOME/.bun/bin:$PATH" ./setup --no-browser --yes -q ) \
    || echo "gstack failed"
fi

# chrome-devtools MCP server + agent-browser CLI (use the preinstalled Chromium)
CB=$(ls -d /opt/pw-browsers/chromium*/chrome-linux*/chrome 2>/dev/null | head -1)
claude mcp get chrome-devtools >/dev/null 2>&1 || claude mcp add -s user chrome-devtools \
  -- npx -y chrome-devtools-mcp@latest --headless --isolated ${CB:+--executablePath "$CB"} || true
command -v agent-browser >/dev/null 2>&1 || npm install -g agent-browser $NODE_REG || echo "agent-browser failed"
exit 0
