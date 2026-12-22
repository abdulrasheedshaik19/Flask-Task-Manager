import re
import uuid

import pytest
from playwright.sync_api import Page, expect


def unique(prefix="task"):
    return f"{prefix}-{uuid.uuid4().hex[:8]}"


def add_task(page: Page, base_url, title, desc="a description", status=None, priority=None, due=None):
    page.goto(f"{base_url}/add")
    page.get_by_test_id("task-title-input").fill(title)
    page.get_by_test_id("task-desc-input").fill(desc)
    if status:
        page.get_by_test_id("task-status-select").select_option(status)
    if priority:
        page.get_by_test_id("task-priority-select").select_option(priority)
    if due:
        page.get_by_test_id("task-due-date-input").fill(due)
    page.get_by_test_id("add-task-submit").click()


def search(page: Page, base_url, q="", status=""):
    page.goto(f"{base_url}/")
    page.get_by_test_id("task-search-input").fill(q)
    page.get_by_test_id("status-filter-select").select_option(status)
    page.get_by_test_id("search-submit").click()


def card_for(page: Page, title):
    return page.locator("[data-testid^='task-card-']").filter(has_text=title)


def open_card(page: Page, base_url, title):
    """Search for the task by its unique title so it is on page 1 regardless of DB size."""
    search(page, base_url, q=title)
    return card_for(page, title)


# --- EPMCDMETST-82436: hardening and bug fixes -------------------------------


def test_add_task_shows_flash_and_lists_it(page: Page, base_url):
    title = unique()
    add_task(page, base_url, title)
    expect(page.locator(".alert")).to_contain_text("Task added to the database")
    expect(open_card(page, base_url, title)).to_have_count(1)


def test_duplicate_title_shows_friendly_message_not_500(page: Page, base_url):
    title = unique("dup")
    add_task(page, base_url, title)
    add_task(page, base_url, title)
    expect(page.locator(".alert")).to_contain_text("Title already exists. Please choose another.")
    expect(page.get_by_test_id("task-title-input")).to_have_value(title)


def test_edit_to_existing_title_shows_friendly_message(page: Page, base_url):
    first, second = unique("first"), unique("second")
    add_task(page, base_url, first)
    add_task(page, base_url, second)
    open_card(page, base_url, second).locator("[data-testid^='edit-task-']").click()
    page.get_by_test_id("task-title-input").fill(first)
    page.get_by_test_id("edit-task-submit").click()
    expect(page.locator(".alert")).to_contain_text("Title already exists. Please choose another.")


def test_delete_get_only_confirms_and_post_deletes(page: Page, base_url):
    title = unique("del")
    add_task(page, base_url, title)
    open_card(page, base_url, title).locator("[data-testid^='delete-task-']").click()

    expect(page).to_have_url(re.compile(r"/delete/\d+$"))
    expect(page.get_by_test_id("delete-task-title")).to_have_text(title)

    # Visiting the confirm page (GET) must not delete anything.
    expect(open_card(page, base_url, title)).to_have_count(1)

    open_card(page, base_url, title).locator("[data-testid^='delete-task-']").click()
    page.get_by_test_id("delete-task-confirm").click()
    expect(page.locator(".alert")).to_contain_text("Task has been deleted")
    expect(open_card(page, base_url, title)).to_have_count(0)


def test_delete_cancel_keeps_task(page: Page, base_url):
    title = unique("keep")
    add_task(page, base_url, title)
    open_card(page, base_url, title).locator("[data-testid^='delete-task-']").click()
    page.get_by_test_id("delete-task-cancel").click()
    expect(open_card(page, base_url, title)).to_have_count(1)


def test_delete_unknown_task_redirects_with_message(page: Page, base_url):
    page.goto(f"{base_url}/delete/999999")
    expect(page.locator(".alert")).to_contain_text("Task not found")


# --- EPMCDMETST-82437: status, priority, due date ------------------------------


def test_new_task_defaults(page: Page, base_url):
    title = unique("defaults")
    add_task(page, base_url, title)
    card = open_card(page, base_url, title)
    expect(card.locator("[data-testid^='task-status-']")).to_have_text("todo")
    expect(card.locator("[data-testid^='task-priority-']")).to_have_text("medium")
    expect(card.locator("[data-testid^='task-due-date-']")).to_have_text("-")


def test_add_task_persists_status_priority_due_date(page: Page, base_url):
    title = unique("fields")
    add_task(page, base_url, title, status="in_progress", priority="high", due="2030-01-15")
    card = open_card(page, base_url, title)
    expect(card.locator("[data-testid^='task-status-']")).to_have_text("in_progress")
    expect(card.locator("[data-testid^='task-priority-']")).to_have_text("high")
    expect(card.locator("[data-testid^='task-due-date-']")).to_have_text("2030-01-15")


def test_edit_task_updates_fields_and_prefills_form(page: Page, base_url):
    title = unique("edit")
    add_task(page, base_url, title, status="todo", priority="low", due="2030-02-01")
    open_card(page, base_url, title).locator("[data-testid^='edit-task-']").click()

    expect(page.get_by_test_id("task-title-input")).to_have_value(title)
    expect(page.get_by_test_id("task-status-select")).to_have_value("todo")
    expect(page.get_by_test_id("task-priority-select")).to_have_value("low")
    expect(page.get_by_test_id("task-due-date-input")).to_have_value("2030-02-01")

    page.get_by_test_id("task-status-select").select_option("done")
    page.get_by_test_id("task-priority-select").select_option("high")
    page.get_by_test_id("task-due-date-input").fill("2030-03-09")
    page.get_by_test_id("edit-task-submit").click()

    expect(page.locator(".alert")).to_contain_text("Task has been edited")
    card = open_card(page, base_url, title)
    expect(card.locator("[data-testid^='task-status-']")).to_have_text("done")
    expect(card.locator("[data-testid^='task-priority-']")).to_have_text("high")
    expect(card.locator("[data-testid^='task-due-date-']")).to_have_text("2030-03-09")


def test_title_over_100_chars_is_rejected(page: Page, base_url):
    page.goto(f"{base_url}/add")
    title_input = page.get_by_test_id("task-title-input")
    expect(title_input).to_have_attribute("maxlength", "100")
    title_input.evaluate("el => el.removeAttribute('maxlength')")
    title_input.fill("x" * 101)
    page.get_by_test_id("task-desc-input").fill("desc")
    page.get_by_test_id("add-task-submit").click()
    expect(page.locator("small.text-danger")).to_be_visible()
    expect(page).to_have_url(re.compile(r"/add$"))


# --- EPMCDMETST-82438: search, filter, pagination -------------------------------


def test_search_matches_title_and_description(page: Page, base_url):
    token = unique("needle")
    by_title = f"{token}-title"
    by_desc = unique("hay")
    other = unique("other")
    add_task(page, base_url, by_title, desc="plain")
    add_task(page, base_url, by_desc, desc=f"contains {token} inside")
    add_task(page, base_url, other, desc="nothing relevant")

    search(page, base_url, q=token)
    expect(card_for(page, by_title)).to_have_count(1)
    expect(card_for(page, by_desc)).to_have_count(1)
    expect(card_for(page, other)).to_have_count(0)


def test_status_filter(page: Page, base_url):
    token = unique("flt")
    todo, done = f"{token}-todo", f"{token}-done"
    add_task(page, base_url, todo, status="todo")
    add_task(page, base_url, done, status="done")

    search(page, base_url, q=token, status="done")
    expect(card_for(page, done)).to_have_count(1)
    expect(card_for(page, todo)).to_have_count(0)
    expect(page.get_by_test_id("status-filter-select")).to_have_value("done")
    expect(page.get_by_test_id("task-search-input")).to_have_value(token)


def test_empty_state_when_nothing_matches(page: Page, base_url):
    search(page, base_url, q=unique("nomatch"))
    expect(page.get_by_test_id("empty-state")).to_be_visible()
    expect(page.locator("[data-testid^='task-card-']")).to_have_count(0)


@pytest.fixture()
def seven_tasks(page: Page, base_url):
    token = unique("pg")
    for i in range(7):
        add_task(page, base_url, f"{token}-{i}", status="in_progress")
    return token


def test_pagination_splits_results_and_navigates(page: Page, base_url, seven_tasks):
    search(page, base_url, q=seven_tasks)
    expect(page.locator("[data-testid^='task-card-']")).to_have_count(5)
    expect(page.get_by_test_id("pagination-page-2")).to_be_visible()

    page.get_by_test_id("pagination-next").click()
    expect(page.locator("[data-testid^='task-card-']")).to_have_count(2)

    page.get_by_test_id("pagination-prev").click()
    expect(page.locator("[data-testid^='task-card-']")).to_have_count(5)


def test_pagination_preserves_query_params(page: Page, base_url, seven_tasks):
    search(page, base_url, q=seven_tasks, status="in_progress")
    page.get_by_test_id("pagination-page-2").click()

    expect(page).to_have_url(re.compile(r"page=2"))
    expect(page).to_have_url(re.compile(rf"q={seven_tasks}"))
    expect(page).to_have_url(re.compile(r"status=in_progress"))
    expect(page.get_by_test_id("task-search-input")).to_have_value(seven_tasks)
    expect(page.get_by_test_id("status-filter-select")).to_have_value("in_progress")


def test_no_pagination_controls_for_single_page(page: Page, base_url):
    title = unique("single")
    add_task(page, base_url, title)
    search(page, base_url, q=title)
    expect(card_for(page, title)).to_have_count(1)
    expect(page.get_by_test_id("pagination-next")).to_have_count(0)
