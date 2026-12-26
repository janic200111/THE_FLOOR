import json

import pytest

from game import Game, GameError, Rules


# ---------- dołączanie ----------
def test_polish_names_and_unique_colors(d):
    a, b = d.join("  Paweł   Żółć ", "Ola")
    assert a.name == "Paweł Żółć"
    assert a.color != b.color


@pytest.mark.parametrize("name", ["", "   "])
def test_empty_name_rejected(game, name):
    with pytest.raises(GameError):
        game.join(name)


def test_name_taken_only_while_owner_is_online(d, clock):
    a, = d.join("Ala")
    a.points = 70
    old_token = a.token
    with pytest.raises(GameError, match="zajęty"):
        d.g.join("ALA")
    clock.t += 9
    back = d.g.join("ala")
    assert back is a and back.points == 70
    assert d.g.by_token(old_token) is None and d.g.by_token(back.token) is a


def test_name_is_free_right_after_leaving(d):
    a, b = d.join("Ala", "Ola")
    assert d.g.returning() == []
    d.g.heartbeat(a, away=True)
    assert d.g.online(a.pid) and d.g.returning() == ["Ala"]
    d.g.heartbeat(a)                       # wrócił na tę samą stronę
    with pytest.raises(GameError, match="zajęty"):
        d.g.join("Ala")
    d.g.heartbeat(a, away=True)
    assert d.g.join("Ala") is a and d.g.returning() == []


def test_player_limit(slides, clock):
    g = Game(slides, rules=Rules(max_players=2), clock=clock)
    g.join("A"), g.join("B")
    with pytest.raises(GameError, match="pełna"):
        g.join("C")


# ---------- start ----------
def test_start_needs_two_online_players(d, clock):
    d.join("A")
    with pytest.raises(GameError):
        d.g.start()
    clock.t += 9                # A traci połączenie
    d.join("B")
    with pytest.raises(GameError):
        d.g.start()


def test_rival_of_chooser_starts_and_countdown_is_free(d):
    d.join("A", "B")
    d.g.start()
    chooser, rival = d.g.seats
    d.g.choose("Koty", by=d.g.players[chooser])
    d.wait(2)
    assert d.g.phase == "COUNTDOWN"
    d.wait(1)
    assert d.g.phase == "PLAY" and d.g.duel.turn == rival
    assert set(d.g.duel.time_left.values()) == {60}


def test_only_chooser_or_host_picks_free_category(d):
    d.join("A", "B")
    d.g.start()
    with pytest.raises(GameError, match="inny gracz"):
        d.g.choose("Koty", by=d.g.players[d.g.seats[1]])
    with pytest.raises(GameError, match="niedostępna"):
        d.g.choose("../sekret")
    d.g.choose("Koty")
    assert "stary.jfif" not in d.g.duel.files


def test_only_four_random_categories_are_offered(d, slides):
    for i in range(8):
        (slides / f"K{i}").mkdir()
        (slides / f"K{i}" / "0.jpg").write_bytes(b"x")
    (slides / "Pusta").mkdir()
    d.join("A", "B")
    d.g.start()
    offer = d.g.offered()
    chooser = d.g.players[d.g.seats[0]]
    assert len(offer) == 4 and "Pusta" not in offer
    assert d.g.player_view(chooser)["categories"] == offer
    assert [b["category"] for b in d.g.host_view()["board"] if b["offered"]] == offer
    again = Game(slides, d.g.save_file, d.g.rules, d.clock)
    assert again.offered() == offer      # restart nie losuje od nowa
    outside = next(c for c in d.g.free_categories() if c not in offer)
    with pytest.raises(GameError, match="niedostępna"):
        d.g.choose(outside)
    d.g.choose(offer[0])
    d.wait(3)
    d.lose_turn_player()
    d.g.next_duel()
    assert len(d.g.offered()) == 4 and offer[0] not in d.g.offered()


# ---------- pojedynek ----------
def test_only_active_player_clock_runs(d):
    d.join("A", "B")
    d.begin()
    active, idle = d.turn, d.other
    d.wait(10)
    assert d.g.duel.time_left[active.pid] == pytest.approx(50)
    assert d.g.duel.time_left[idle.pid] == 60


def test_clock_stops_while_host_judges(d):
    d.join("A", "B")
    d.begin()
    p = d.turn
    d.g.answer(p)
    d.wait(20)
    d.g.judge(False)
    assert d.g.duel.time_left[p.pid] == 60
    assert d.turn is p and d.g.duel.index == 0      # próbuje dalej na tym samym slajdzie


def test_correct_answer_gives_points_and_passes_turn(d):
    d.join("A", "B")
    d.begin()
    p, rival = d.turn, d.other
    d.good(after=4)
    assert (p.points, p.correct, d.g.duel.index) == (10, 1, 1)
    assert d.turn is rival


def test_fast_bonus(d):
    d.join("A", "B")
    d.begin()
    assert d.good(after=2).points == 15


def test_combo_and_boost_reward(slides, clock):
    from conftest import Driver
    g = Game(slides, rules=Rules(boost_every=3), clock=clock)
    d = Driver(g, clock)
    d.join("A", "B")
    d.begin()
    p = d.turn
    for _ in range(5):
        d.good()
    assert p.points == 10 + 10 + 15     # trzecia z rzędu ma premię
    assert p.boosts == 2


def test_wrong_answer_and_pass_break_combo(d):
    d.join("A", "B")
    d.begin()
    p = d.good()
    d.good()
    d.g.answer(p)
    d.g.judge(False)
    assert d.g.duel.combo[p.pid] == 0


def test_pass_costs_time_and_changes_slide(d):
    d.join("A", "B")
    d.begin()
    p = d.turn
    d.g.pass_slide(p)
    assert d.g.duel.time_left[p.pid] == 55
    assert d.g.duel.index == 1 and d.turn is p


def test_pass_can_lose_duel(d):
    d.join("A", "B")
    d.begin()
    p = d.turn
    d.wait(56)
    d.g.pass_slide(p)
    assert d.g.phase == "DUEL_OVER" and d.g.result["loser"] == p.pid


def test_boost_is_limited(d):
    d.join("A", "B")
    d.begin()
    p = d.turn
    d.g.boost(p)
    assert d.g.duel.time_left[p.pid] == 65
    with pytest.raises(GameError, match="dogrywek"):
        d.g.boost(p)


def test_moves_out_of_turn_are_rejected(d):
    d.join("A", "B")
    d.begin()
    for move in (d.g.answer, d.g.pass_slide, d.g.boost):
        with pytest.raises(GameError):
            move(d.other)
    d.g.answer(d.turn)
    with pytest.raises(GameError):
        d.g.pass_slide(d.turn)      # host już ocenia


def test_out_of_slides_player_with_more_time_wins(d):
    d.join("A", "B")
    d.begin("Ptaki")                # tylko 2 slajdy
    slow = d.good(after=10)
    d.good(after=1)
    assert d.g.phase == "DUEL_OVER" and d.g.result["loser"] == slow.pid


# ---------- zwycięzca gra dalej ----------
def test_winner_takes_tile_stays_and_chooses_next(d):
    d.join("A", "B", "C")
    d.begin("Koty")
    winner, loser = d.lose_turn_player()
    assert d.g.tiles["Koty"]["pid"] == winner.pid
    assert winner.points == 50 + 60 and winner.wins == 1
    assert d.g.queue[-1] == loser.pid

    d.g.next_duel()
    assert d.g.seats[0] == winner.pid
    assert d.g.seats[1] not in (winner.pid, loser.pid)      # teraz kolej trzeciego
    assert "Koty" not in d.g.free_categories()
    with pytest.raises(GameError):
        d.g.choose("Koty")


def test_streak_and_dethrone_bonuses(d):
    d.join("A", "B")
    d.begin("Koty")
    champ, _ = d.lose_turn_player()
    d.begin("Sery")
    d.lose_turn_player()
    assert champ.streak == 2
    assert ["2. wygrana z rzędu", 25] in [list(g) for g in d.g.result["gains"]]

    d.begin("Ptaki")
    rival = d.turn
    d.good(after=1)
    d.lose_turn_player()            # teraz czas traci mistrz
    assert d.g.result["winner"] == rival.pid
    assert ["Detronizacja", 50] in [list(g) for g in d.g.result["gains"]]
    assert champ.streak == 0 and champ.best_streak == 2


def test_tournament_ends_when_floor_is_full(d):
    d.join("A", "B")
    for cat in ("Koty", "Sery", "Ptaki"):
        d.begin(cat)
        d.lose_turn_player()
    d.g.next_duel()
    assert d.g.phase == "FINISHED"
    assert d.g.awards()[0]["title"] == "Najdłuższa seria wygranych"


def test_late_joiner_enters_queue(d):
    d.join("A", "B")
    d.begin()
    c, = d.join("C")
    assert d.g.queue == [c.pid]


def test_ranking_order(d):
    a, b, c = d.join("A", "B", "C")
    a.points, b.points, c.points = 10, 30, 10
    c.wins = 1
    assert [p.name for p in d.g.ranking()] == ["B", "C", "A"]


# ---------- połączenia ----------
def test_pause_only_when_active_player_is_offline(d):
    d.join("A", "B")
    d.begin()
    active, idle = d.turn, d.other
    d.wait(12, offline=[idle.pid])
    assert not d.g.paused
    d.wait(8.5, offline=[active.pid])
    assert d.g.paused
    left = d.g.duel.time_left[active.pid]
    d.wait(100, offline=[active.pid])
    assert d.g.duel.time_left[active.pid] == left
    d.g.heartbeat(active)
    d.wait(1)
    assert d.g.duel.time_left[active.pid] == pytest.approx(left - 1)


def test_walkover_in_play_gives_tile_without_bonuses(d):
    d.join("A", "B")
    d.begin()
    gone, stays = d.turn, d.other
    with pytest.raises(GameError):
        d.g.walkover()
    d.wait(9, offline=[gone.pid])
    d.g.walkover()
    assert stays.points == 50 and d.g.tiles["Koty"]["pid"] == stays.pid


def test_walkover_before_play_keeps_category_free(d):
    d.join("A", "B", "C")
    d.g.start()
    chooser, rival = d.g.seats
    d.wait(9, offline=[chooser])
    d.g.walkover()
    assert not d.g.tiles and d.g.champion == rival
    d.g.next_duel()
    assert d.g.seats[0] == rival and chooser not in d.g.seats


def test_walkover_when_both_gone(d, clock):
    d.join("A", "B")
    d.begin()
    clock.t += 9
    d.g.walkover()
    assert d.g.champion is None and not d.g.tiles
    with pytest.raises(GameError, match="Czekamy"):
        d.g.next_duel()
    d.wait(1)
    d.g.next_duel()
    assert d.g.phase == "CATEGORY_SELECT"


def test_remove_player(d):
    a, b, c = d.join("A", "B", "C")
    d.g.start()
    waiting = next(p for p in (a, b, c) if p.pid not in d.g.seats)
    d.g.remove(waiting.pid)
    assert waiting.pid not in d.g.queue
    with pytest.raises(GameError, match="pojedynku"):
        d.g.remove(d.g.seats[0])


# ---------- reset i zapis ----------
def test_reset_keeps_players_but_clears_score(d):
    a, _ = d.join("A", "B")
    d.begin()
    d.lose_turn_player()
    d.g.reset()
    assert d.g.phase == "LOBBY" and not d.g.tiles
    assert [p.points for p in d.g.players.values()] == [0, 0]
    assert d.g.by_token(a.token).name == "A"


def test_restart_restores_tournament(d, slides, clock, tmp_path):
    d.join("Żaneta", "B")
    d.begin("Koty")
    winner, _ = d.lose_turn_player()
    d.begin("Sery")                 # przerwane w połowie
    g = Game(slides, tmp_path / "session.json", clock=clock)
    assert g.phase == "PLAY" and g.seats[0] == winner.pid and g.duel.category == "Sery"
    assert g.by_token(winner.token).points == winner.points
    assert "Koty" not in g.free_categories()


def test_restart_resumes_same_moment(d, slides, clock, tmp_path):
    d.join("A", "B")
    d.begin("Koty")
    d.good()
    d.wait(5)
    d.g.pass_slide(d.turn)
    d.g.answer(d.turn)
    old = d.g
    clock.t += 300                  # serwer był wyłączony
    g = Game(slides, tmp_path / "session.json", clock=clock)
    assert g.phase == "PLAY" and g.duel == old.duel and g.duel.pending and g.logs == old.logs
    g.judge(False)
    left = dict(g.duel.time_left)
    clock.t += 20
    g.tick()
    assert g.paused and g.duel.time_left == left       # telefon jeszcze nie wrócił
    active = g.players[g.duel.turn]
    g.heartbeat(active)
    clock.t += 1
    g.tick()
    assert g.duel.time_left[active.pid] == pytest.approx(left[active.pid] - 1)


def test_clock_is_saved_during_duel(d, slides, clock, tmp_path):
    d.join("A", "B")
    d.begin("Koty")
    d.wait(10)
    g = Game(slides, tmp_path / "session.json", clock=clock)
    assert g.duel.time_left[g.duel.turn] == pytest.approx(50, abs=1.1)


@pytest.mark.parametrize("break_it", ["old_save", "slide_gone"])
def test_restart_without_duel_data_goes_back_to_choosing(d, slides, clock, tmp_path, break_it):
    d.join("A", "B")
    d.begin("Koty")
    f = tmp_path / "session.json"
    if break_it == "old_save":
        data = json.loads(f.read_text(encoding="utf-8"))
        del data["duel"], data["logs"]
        f.write_text(json.dumps(data), encoding="utf-8")
    else:
        (slides / "Koty" / d.g.duel.files[2]).unlink()
    g = Game(slides, f, clock=clock)
    assert g.phase == "CATEGORY_SELECT" and set(g.duel.time_left.values()) == {60}
    g.choose("Sery")


def test_broken_save_starts_fresh(slides, clock, tmp_path):
    f = tmp_path / "s.json"
    for bad in ("{", "[]", json.dumps({"players": []})):
        f.write_text(bad)
        assert Game(slides, f, clock=clock).phase == "LOBBY"
