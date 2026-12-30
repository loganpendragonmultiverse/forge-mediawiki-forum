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
    board_link = next(a["href"] for a in content.select("a[href]") if a.get_text(strip=True) == board)
    content = content_of(session.get(urljoin(wiki, board_link), params={"page": 9999}, timeout=20))
    content = follow(content, thread)
    for expected in (opening, reply):
        assert expected in content.get_text(" ", strip=True)

    for number in range(2, 12):
        content = submit(content, text=f"{reply} number {number}")
    assert f"{reply} number 11" in content.get_text(" ", strip=True)
    page_one = content.select_one("a.mw-wikiforum-page[href*='page=1']")
    assert page_one is not None
    content = content_of(session.get(urljoin(wiki, page_one["href"]), timeout=20))
    page_two = content.select_one("a.mw-wikiforum-page[href*='page=2']")
    assert page_two is not None, content.get_text(" ", strip=True)
    page_two_url = urljoin(wiki, page_two["href"])
    content = content_of(session.get(page_two_url, timeout=20))
    assert content.select_one('[aria-current="page"]').get_text(strip=True) == "02"
    permalink = content.select_one(".mw-wikiforum-reply-permalink")
    assert permalink is not None
    reply_url = urljoin(wiki, permalink["href"])
    fragment = urlparse(reply_url).fragment
    assert fragment.startswith("reply_")
    anonymous_reply = content_of(requests.get(reply_url, timeout=20))
    assert f"{reply} number 11" in anonymous_reply.find(id=fragment).get_text(" ", strip=True)
    assert len(anonymous_reply.select(".mw-wikiforum-reply-permalink")) == 1
    overflow_page = content_of(session.get(page_two_url.replace("page=2", "page=9999"), timeout=20))
    assert overflow_page.find(id=fragment) is not None
    edit = overflow_page.select_one("a[href*='wfaction=editthread']")
    assert edit is not None
    edited = submit(content_of(session.get(urljoin(wiki, edit["href"]), timeout=20)), name=thread, text="X")
    assert edited.select_one(".mw-wikiforum-thread-main p").get_text(strip=True) == "X"
    def activity(view, operation, reason=''):
        form = view.select_one(f'form.wf-activity-{operation}')
        assert form is not None, (operation, view.get_text(' ', strip=True)[:600])
        fields = {i['name']: i.get('value', '') for i in form.select('input[type=hidden]')}
        return content_of(session.post(urljoin(wiki, form['action']), data={**fields, 'reason': reason}, timeout=20))

    desk = activity(overflow_page, 'watch')
    assert desk.select_one('.wf-readiness')
    assert '11 unread' in desk.select_one('.wf-watch').get_text(' ',strip=True)
    target = desk.select_one('.wf-watch a')['href']
    assert reply in content_of(session.get(urljoin(wiki,target), timeout=20)).get_text()
    desk = activity(desk, 'read')
    assert '0 unread' in desk.select_one('.wf-watch').get_text(' ',strip=True)
    desk = activity(overflow_page.find(id=fragment), 'report', 'Review this reply')
    assert reply in desk.select_one('.wf-ticket').get_text()
    desk = activity(desk, 'resolve', 'Checked in context')
    desk = activity(desk, 'return', 'Needs another look')
    assert 'Checked in context' in desk.get_text() and 'Needs another look' in desk.get_text()
    assert desk.select_one('.wf-activity-resolve')
    assert not activity(desk, 'unwatch').select_one('.wf-watch')
    public = content_of(requests.get(forum + '&activity=desk',timeout=20))
    assert 'Needs another look' not in public.get_text() and not public.select_one('.wf-readiness')
    print('PASS: readiness, watch digest, unread cursor, private reports and reversible decisions')
    print("PASS: disposable install, posting, persisted content, pagination, reply permalinks, and topic editing")


if __name__ == "__main__":
    main()
