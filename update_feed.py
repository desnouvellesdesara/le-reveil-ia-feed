#!/usr/bin/env python3
"""Mirror the Muse podcast feed, adding the metadata Spotify/Apple require.

The episode <item> elements (GUIDs, enclosure URLs, dates, order) are copied
unchanged; only channel-level metadata is added or corrected.
"""
import sys
import urllib.request
import xml.etree.ElementTree as ET

SOURCE_FEED = "https://muse.ai/podcasts/feed/742242408970339/d69fcc67-1d1e-4e30-9a74-6879ee7d6e35"
BASE_URL = "https://desnouvellesdesara.github.io/le-reveil-ia-feed"
AUTHOR = "Arthur et Camille"
EMAIL = "desnouvellesdesara@gmail.com"
TITLE = "Le Réveil IA"
DESCRIPTION = ("Le Réveil IA, avec Arthur et Camille, votre rendez-vous quotidien "
               "pour une dose chaleureuse de nouvelles sur l'intelligence artificielle.")

ITUNES = "http://www.itunes.com/dtds/podcast-1.0.dtd"
ET.register_namespace("itunes", ITUNES)
ET.register_namespace("atom", "http://www.w3.org/2005/Atom")
ET.register_namespace("content", "http://purl.org/rss/1.0/modules/content/")
ET.register_namespace("dc", "http://purl.org/dc/elements/1.1/")
ET.register_namespace("sy", "http://purl.org/rss/1.0/modules/syndication/")
ET.register_namespace("slash", "http://purl.org/rss/1.0/modules/slash/")
ET.register_namespace("podcast", "https://podcastindex.org/namespace/1.0")


def q(tag):
    return "{%s}%s" % (ITUNES, tag)


def set_text(parent, tag, text):
    el = parent.find(tag)
    if el is None:
        el = ET.SubElement(parent, tag)
    el.text = text
    return el


def main():
    req = urllib.request.Request(SOURCE_FEED, headers={"User-Agent": "LeReveilIA-feed-mirror/1.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = resp.read()
    if len(data) < 500:
        raise SystemExit("Source feed suspiciously small (%d bytes); keeping previous feed." % len(data))

    root = ET.fromstring(data)
    channel = root.find("channel")
    if channel is None:
        raise SystemExit("No <channel> in source feed; keeping previous feed.")
    items = channel.findall("item")
    if not items:
        raise SystemExit("No episodes in source feed; keeping previous feed.")
    for item in items:
        if item.find("enclosure") is None or item.find("guid") is None:
            raise SystemExit("Episode missing enclosure/guid; keeping previous feed.")

    # Channel metadata required by Spotify / Apple Podcasts.
    set_text(channel, "title", TITLE)
    set_text(channel, "link", BASE_URL + "/")
    set_text(channel, "description", DESCRIPTION)
    set_text(channel, "language", "fr-ca")
    set_text(channel, q("author"), AUTHOR)
    set_text(channel, q("summary"), DESCRIPTION)
    set_text(channel, q("explicit"), "false")
    set_text(channel, q("type"), "episodic")

    image = channel.find(q("image"))
    if image is None:
        image = ET.SubElement(channel, q("image"))
    image.set("href", BASE_URL + "/cover.jpg")

    # Classic RSS <image> block too.
    rss_image = channel.find("image")
    if rss_image is None:
        rss_image = ET.SubElement(channel, "image")
    set_text(rss_image, "url", BASE_URL + "/cover.jpg")
    set_text(rss_image, "title", TITLE)
    set_text(rss_image, "link", BASE_URL + "/")

    # Remove any existing categories, then add ours.
    for cat in channel.findall(q("category")):
        channel.remove(cat)
    cat = ET.SubElement(channel, q("category"))
    cat.set("text", "Technology")

    owner = channel.find(q("owner"))
    if owner is None:
        owner = ET.SubElement(channel, q("owner"))
    set_text(owner, q("name"), AUTHOR)
    set_text(owner, q("email"), EMAIL)

    # Per-episode: ensure author/explicit without touching guid/enclosure/date.
    for item in items:
        if item.find(q("author")) is None:
            set_text(item, q("author"), AUTHOR)
        if item.find(q("explicit")) is None:
            set_text(item, q("explicit"), "false")

    tree = ET.ElementTree(root)
    ET.indent(tree, space="  ")
    tree.write("feed.xml", encoding="utf-8", xml_declaration=True)
    print("Wrote feed.xml with %d episodes." % len(items))


if __name__ == "__main__":
    sys.exit(main())
