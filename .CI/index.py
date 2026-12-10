import json, markdown, os, sys
import xml.etree.ElementTree as ET
xml = "<xml>" + markdown.markdown(open('README.md', encoding="utf-8").read(), extensions=['markdown.extensions.tables']) + "</xml>"
root = ET.fromstring(xml)
# The page around the releases table; @TABLE@, @VERSIONS@ and @SELECTED@ are
# filled in below.
TEMPLATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "index.template.html")

# Links to the website itself are made relative, so that the page also works
# when served from somewhere else (e.g. a fork's GitHub Pages).
SITE = "https://specification.modelica.org/"

def relative(href):
  return href[len(SITE):] or "./" if href.startswith(SITE) else href

for elem in root.findall('.//table'):
  # The version selector offers every row with an HTML link to the website in
  # the "Link" column; it initially selects the newest release.
  versions = []
  for row in elem.findall('./tbody/tr'):
    cells = row.findall('td')
    links = [a.get('href') for a in cells[1].findall('.//a') if a.text == 'HTML'] if len(cells) > 1 else []
    links = [l for l in links if l.startswith(SITE)]
    if links:
      name = (cells[0].text or '').strip()
      versions.append({
        "name": name,
        "link": relative(links[0]),
        "search": "master" if name.endswith("-dev") else name,
      })
  if not versions:
    sys.exit("No versions found in the releases table of README.md")
  selected = next((i for i, v in enumerate(versions) if not v["name"].endswith("-dev")), 0)
  for a in elem.iter('a'):
    a.set('href', relative(a.get('href', '')))
  with open(TEMPLATE, encoding="utf-8") as f:
    page = f.read()
  page = page.replace("@VERSIONS@", json.dumps(versions)).replace("@SELECTED@", str(selected))
  page = page.replace("@TABLE@", ET.tostring(elem).decode('utf-8'))
  with open("index.html", "w", encoding="utf-8") as f:
    f.write(page)
  sys.exit(0)
sys.exit(1)
