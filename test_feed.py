"""Tests for the companion's speech feed (fake sources only; nothing on the PC is read)."""
from feed import CHATTER, HARDWARE_EVERY, NEWS_EVERY, URGENT, Feed, hardware_line


class Clock:
    def __init__(self) -> None:
        self.t = 1000.0

    def __call__(self) -> float:
        return self.t


def make(**over):
    state = {"sessions": {}, "jobs": [], "robots": {}, "warnings": [], "news": [],
             "stats": {"gpu": {"temp": 40, "util": 10, "mem_used": 3.0, "mem_total": 16}, "cpu": {"util": 5},
                       "mem": {"used": 20, "total": 125}}}
    state.update(over)
    clock = Clock()
    feed = Feed({k: (lambda k=k: state[k]) for k in state}, now=clock)
    return feed, state, clock


def test_first_poll_only_greets():
    feed, state, _ = make(sessions={"a": {"name": "tb", "status": "busy"}}, robots={"x": {"name": "Jetson", "domain": 61}})
    lines = feed.poll()
    assert len(lines) == 1 and "مولاي" in lines[0].text


def test_claude_finished_is_urgent():
    feed, state, _ = make(sessions={"a": {"name": "my-robot", "status": "busy"}})
    feed.poll()
    state["sessions"] = {"a": {"name": "my-robot", "status": "idle"}}
    lines = feed.poll()
    assert [l.text for l in lines] == ["Claude finished in my-robot."] and lines[0].level == URGENT


def test_new_and_closed_sessions():
    feed, state, _ = make()
    feed.poll()
    state["sessions"] = {"b": {"name": "tb", "status": "idle"}}
    assert "New Claude session: tb" in feed.poll()[0].text
    state["sessions"] = {}
    assert "closed" in feed.poll()[0].text


def test_training_finished_and_started():
    feed, state, _ = make(jobs=[{"id": "g1", "state": "training", "robot": "go2"}])
    feed.poll()
    state["jobs"] = [{"id": "g1", "state": "finished", "robot": "go2"}, {"id": "g2", "state": "training", "name": "x"}]
    texts = [l.text for l in feed.poll()]
    assert "Training finished: go2." in texts and "Training started: x." in texts


def test_robot_arrives_and_leaves():
    feed, state, _ = make()
    feed.poll()
    state["robots"] = {"192.168.55.1:61": {"name": "Jetson (USB)", "domain": 61, "network": "USB"}}
    l = feed.poll()[0]
    assert l.level == URGENT and "Jetson (USB)" in l.text and "61" in l.text
    state["robots"] = {}
    assert "left" in feed.poll()[0].text


def test_warning_repeats_only_after_an_hour():
    feed, state, clock = make(warnings=["Main disk is 97% full"])
    feed.poll()                                   # first poll: greeting only, but the warning is remembered
    assert all(l.kind != "warn" for l in feed.poll())
    clock.t += 3601
    assert any(l.kind == "warn" for l in feed.poll())


def test_news_at_most_every_half_hour():
    feed, state, clock = make(news=[{"title": "old", "first_seen": 10}])
    feed.poll()
    state["news"] = [{"title": "New VLA model", "kind": "Open model", "first_seen": 20}, {"title": "old", "first_seen": 10}]
    clock.t += NEWS_EVERY + 1
    l = feed.poll()[0]
    assert l.text == "Open model: New VLA model"
    state["news"] = [{"title": "Another", "first_seen": 30}] + state["news"]
    clock.t += 60
    assert all(x.kind != "news" for x in feed.poll())


def test_hardware_chatter_when_quiet():
    feed, state, clock = make()
    feed.poll()
    clock.t += HARDWARE_EVERY + 61
    l = feed.poll()[0]
    assert l.level == CHATTER and l.text.startswith("GPU 40°C")


def test_broken_source_does_not_stop_others():
    feed, state, _ = make(sessions={"a": {"name": "tb", "status": "busy"}})
    feed.src["robots"] = lambda: 1 / 0
    feed.poll()
    state["sessions"] = {"a": {"name": "tb", "status": "idle"}}
    assert feed.poll()[0].text == "Claude finished in tb."


def test_hardware_line_empty():
    assert hardware_line({}) == "All quiet."


def test_summary_lists_everything():
    feed, state, _ = make(sessions={"a": {"name": "tb", "status": "busy"}, "b": {"name": "x", "status": "idle"}},
                          robots={"k": {"name": "Jetson (USB)", "domain": 61}},
                          jobs=[{"id": "g", "state": "training"}], news=[{"title": "Big new model", "first_seen": 1}])
    feed.poll()
    s = feed.summary()
    assert "GPU 40°C" in s and "1 working, 1 waiting" in s and "1 running" in s and "Jetson (USB) (d61)" in s
    assert "News: Big new model" in s


def test_news_prefers_great_fit_and_adds_why():
    feed, state, clock = make(news=[{"title": "old", "first_seen": 10}])
    feed.poll()
    state["news"] = [{"title": "Meh", "first_seen": 20}, {"title": "ROS agent", "kind": "New project", "first_seen": 21,
                     "fit": "high", "why": "Writes ROS 2 nodes for you."}]
    clock.t += NEWS_EVERY + 1
    l = [x for x in feed.poll() if x.kind == "news"][0]
    assert l.text.startswith("New project: ROS agent") and "For you: Writes ROS 2 nodes for you." in l.text
