"""Exercise WikiForum against an isolated MediaWiki install over HTTP."""

import argparse
import os
import secrets
from urllib.parse import parse_qs, urljoin, urlparse

import requests
from bs4 import BeautifulSoup


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wiki_url", help="URL containing index.php and api.php")
    parser.add_argument("username")
    args = parser.parse_args()
    wiki = args.wiki_url.rstrip("/") + "/"
    api = urljoin(wiki, "api.php")
    forum = urljoin(wiki, "index.php?title=Special:WikiForum")
    session = requests.Session()
    fmt = {"format": "json", "formatversion": 2}
    token = session.get(
        api, params={**fmt, "action": "query", "meta": "tokens", "type": "login"},
        timeout=20,
    ).json()["query"]["tokens"]["logintoken"]
    result = session.post(
        api,
        data={
            **fmt, "action": "clientlogin", "username": args.username,
            "password": os.environ["WIKIFORUM_TEST_PASSWORD"],
            "logintoken": token, "loginreturnurl": wiki,
        },
        timeout=20,
    ).json()
    assert result.get("clientlogin", {}).get("status") == "PASS", result

    def content_of(response):
        response.raise_for_status()
        content = BeautifulSoup(response.text, "html.parser").select_one("#mw-content-text")
        assert content is not None, response.url
        return content

    def follow(content, label):
        for anchor in content.select("a[href]"):
            if anchor.get_text(" ", strip=True).casefold() == label.casefold():
                return content_of(session.get(urljoin(wiki, anchor["href"]), timeout=20))
        raise AssertionError(f"Missing {label!r}: {content.get_text(' ', strip=True)}")

    def submit(content, **values):
        form = content.select_one("form:has(input[name=wfaction]), form#writereply")
        assert form is not None, content.get_text(" ", strip=True)
        fields = {
            field["name"]: field.get("value", "")
            for field in form.select("input[type=hidden][name]")
        }
        for select in form.select("select[name]"):
            option = select.select_one("option[selected]") or select.select_one("option")
            if option is not None:
                fields[select["name"]] = option.get("value", option.get_text())
        return content_of(session.post(
            urljoin(wiki, form["action"]), data={**fields, **values}, timeout=20,
        ))

    suffix = secrets.token_hex(4)
    category, board, thread = [f"{name} {suffix}" for name in ("Category", "Board", "Thread")]
    opening = f"Opening post {suffix}"
    reply = f"Reply text {suffix}"

    content = content_of(session.get(forum, timeout=20))
    content = submit(follow(content, "Add category"), name=category)
    category_id = next(
        parse_qs(urlparse(a["href"]).query)["category"][0]
        for a in content.select("a[href*='category=']")
        if a.get_text(" ", strip=True) == category
    )
    content = content_of(session.get(forum + "&wfaction=addforum&category=" + category_id, timeout=20))
    content = submit(content, name=board, text="Smoke-test board")
    content = follow(content, board)
    content = submit(follow(content, "New topic"), name=thread, text=opening)
    if opening not in content.get_text(" ", strip=True):
        content = follow(content, thread)
    assert opening in content.get_text(" ", strip=True)

    content = submit(content, text=reply)
    assert reply in content.get_text(" ", strip=True), content.get_text(" ", strip=True)

    content = content_of(session.get(forum, timeout=20))
    content = follow(follow(content, board), thread)
    for expected in (opening, reply):
        assert expected in content.get_text(" ", strip=True)
    print("PASS: category, board, thread, reply, and readback after reopening the thread")


if __name__ == "__main__":
    main()
